"""Extend only the Hindi design answers, preserving the original decoding setup."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import traceback
from collections import Counter
from pathlib import Path

# Resolve the shared training modules relative to this script.
_finetuning_dir = str(Path(__file__).resolve().parents[1])
if _finetuning_dir not in sys.path:
    sys.path.insert(0, _finetuning_dir)

from evaluation import (decode_continuation, generate_continuations, make_generation_config,
                        trim_continuation)
from smoke_test import (MIB, AutoTokenizer, attach_saved_adapter, check_reloaded_weights,
                        digest, encode_prompt, free_cuda, load_base, phase, read_json, torch, write_json)
from transformers import LogitsProcessor


OLD_LIMIT, PREFIX_LIMIT, NEW_LIMIT = 768, 1536, 2304


class StopUnusedRows(LogitsProcessor):
    """Retain original batch positions and padding while ending unused rows at step one."""

    def __init__(self, unused, prompt_width, eos):
        self.unused = unused
        self.prompt_width = prompt_width
        self.eos = eos

    def __call__(self, input_ids, scores):
        if input_ids.shape[1] == self.prompt_width:
            scores[self.unused] = -torch.inf
            scores[self.unused, self.eos] = 0
        return scores


def read_rows(path):
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def version(tokenizer, tokens, eos_ids, limit):
    tokens, stopped_on_eos = trim_continuation(tokens[:limit], eos_ids)
    return {
        "text": decode_continuation(tokenizer, tokens), "generated_tokens": len(tokens),
        "stopped_on_eos": stopped_on_eos, "hit_token_limit": len(tokens) == limit,
        "end_reason": "eos" if stopped_on_eos else ("token_limit" if len(tokens) == limit else "other"),
    }


def generate_batch(model, tokenizer, config, eos_ids, pad, rows, prompts, targets, baseline):
    ids = [prompts[row["record_id"]] for row in rows]
    width = max(map(len, ids))
    unused = [i for i, row in enumerate(rows) if row["record_id"] not in targets]
    options = {"logits_processor": [StopUnusedRows(unused, width, min(eos_ids))]} if unused else {}
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    continuations = generate_continuations(model, ids, pad, config, **options)
    torch.cuda.synchronize()
    elapsed = round(time.perf_counter() - started, 4)
    metrics = {
        "batch_size": len(rows), "target_count": len(rows) - len(unused), "padded_prompt_tokens": width,
        "elapsed_seconds": elapsed, "elapsed_scope": "wall seconds to deliver the inference batch",
        "peak_allocated_mib": round(torch.cuda.max_memory_allocated() / MIB, 3),
        "peak_reserved_mib": round(torch.cuda.max_memory_reserved() / MIB, 3),
    }
    results = []
    for lane, (row, tokens) in enumerate(zip(rows, continuations, strict=True)):
        rid = row["record_id"]
        if rid not in targets:
            continue
        tokens, _ = trim_continuation(tokens, eos_ids)
        previous = baseline[rid]
        old = {
            "text": previous["generated_answer"], "generated_tokens": previous["generated_tokens"],
            "hit_token_limit": previous["hit_token_limit"], "stopped_on_eos": previous["stopped_on_eos"],
            "end_reason": "eos" if previous["stopped_on_eos"] else "token_limit",
        }
        compared = version(tokenizer, tokens, eos_ids, OLD_LIMIT)
        exact = compared["text"] == old["text"]
        common_chars = len(os.path.commonprefix([compared["text"], old["text"]]))
        results.append({
            "record_id": rid, "question_id": row["question_id"], "workflow_id": row["workflow_id"],
            "language": row["language"], "task_type": row["task_type"], "prompt_tokens": len(ids[lane]),
            "prompt_sha256": previous["prompt_sha256"], "lane": lane, "batch": metrics,
            "generated_token_ids": tokens,
            "versions": {
                str(OLD_LIMIT): old,
                str(PREFIX_LIMIT): version(tokenizer, tokens, eos_ids, PREFIX_LIMIT),
                str(NEW_LIMIT): version(tokenizer, tokens, eos_ids, NEW_LIMIT),
            },
            "baseline_comparison": {
                "decoded_text_equal": exact, "generated_count_equal": compared["generated_tokens"] == old["generated_tokens"],
                "eos_equal": compared["stopped_on_eos"] == old["stopped_on_eos"],
                "common_prefix_characters": common_chars, "new_decoded_prefix": compared,
            },
        })
    return results


def save_rows(path, rows, recorded):
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
            recorded[row["record_id"]] = row
            complete = row["versions"][str(NEW_LIMIT)]
            print(f"{len(recorded)}/10 {row['record_id']} {complete['generated_tokens']} "
                  f"{complete['end_reason']}, prefix_equal={row['baseline_comparison']['decoded_text_equal']}", flush=True)


def run(run_dir):
    base_dir = run_dir / "finetuning"
    output_dir = base_dir / "astra-length-diagnostic"
    output_dir.mkdir(parents=True, exist_ok=True)
    status_path, rows_path = output_dir / "generation-run.json", output_dir / "length-diagnostic.jsonl"
    previous_status = read_json(status_path) if status_path.is_file() else {}
    execution = subprocess.list2cmdline([sys.executable, *sys.orig_argv[1:]])
    report = {
        "method": "astra", "status": "running", "stage": "verify_inputs", "stages": {},
        "command": execution, "attempts": previous_status.get("attempts", []),
        "batch_adjustments": previous_status.get("batch_adjustments", []),
        "results_path": str(rows_path),
    }
    started = time.perf_counter()
    try:
        prior_path, test_path = base_dir / "run-report.json", run_dir / "dataset" / "test.jsonl"
        answers_path, rubric_path = base_dir / "astra-test-answers.jsonl", base_dir / "scoring-rubric.json"
        adapter = base_dir / "astra-converted-adapter"
        prior = read_json(prior_path)
        decode = prior["evaluation"]["astra"]["decode"]
        parameters = dict(prior["config"]["generation"])
        if (parameters["max_new_tokens"] != OLD_LIMIT or prior["evaluation"]["astra"]["status"] != "succeeded"
                or any(decode[key] != value for key, value in parameters.items()) or decode["padding_side"] != "left"):
            raise ValueError("Unexpected baseline decoding setup")
        parameters["max_new_tokens"] = NEW_LIMIT
        report.update(baseline_decode=decode, diagnostic_generation=parameters)
        inputs = [prior_path, test_path, answers_path, rubric_path, adapter / "adapter_config.json",
                  adapter / "adapter_model.safetensors"]
        report["source_sha256"] = {str(path): digest(path) for path in inputs}
        if (report["source_sha256"][str(test_path)] != prior["dataset"]["paths_and_sha256"]["test.jsonl"]["sha256"]
                or report["source_sha256"][str(inputs[-1])] != prior["training"]["astra"]["adapter_sha256"]):
            raise ValueError("The test file or adapter differs from the original evaluation")
        if previous_status and previous_status.get("source_sha256") != report["source_sha256"] and rows_path.is_file():
            raise ValueError("Existing diagnostic answers belong to different input files")

        rows = read_rows(test_path)
        baseline_rows = read_rows(answers_path)
        if [row["record_id"] for row in rows] != [row["record_id"] for row in baseline_rows]:
            raise ValueError("The test and baseline rows must have identical record order")
        baseline = {row["record_id"]: row for row in baseline_rows}
        selected = [row["record_id"] for row in rows
                    if row["language"] == "hi" and row["task_type"] == "architecture_design"]
        if len(selected) != 10 or len(set(selected)) != 10:
            raise ValueError("Expected 10 Hindi design records")
        report["target_record_ids"] = selected
        recorded = {row["record_id"]: row for row in read_rows(rows_path)}
        if set(recorded) - set(selected) or len(recorded) != len(read_rows(rows_path)):
            raise ValueError("Unexpected or duplicate records in a resumed diagnostic")
        pending = set(selected) - recorded.keys()
        model_dir = Path(prior["model_dir"])
        report["adapter_path"] = str(adapter)
        report["base_checkpoint"] = str(model_dir)
        batch_size = decode["batch_size"]
        report["batch_policy"] = (
            "Reuse the original test batches, original left padding and row positions. "
            "Non-target rows emit EOS at the first step. No non-target continuation is scored or written."
        )
        report["stage"] = "verify_prompts"
        tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, trust_remote_code=False)
        prompts = {}
        for row in rows:
            rid = row["record_id"]
            prompt, prompt_ids = encode_prompt(tokenizer, row)
            if (baseline[rid]["prompt_sha256"] != hashlib.sha256(prompt.encode("utf-8")).hexdigest()
                    or baseline[rid]["prompt_tokens"] != len(prompt_ids)):
                raise ValueError(f"The baseline prompt did not match {rid}")
            prompts[rid] = prompt_ids
        write_json(status_path, report)
        if pending:
            if not torch.cuda.is_available():
                raise RuntimeError("CUDA is required")
            report["gpu"] = torch.cuda.get_device_name(0)
            with phase(report, "load_and_verify_adapter"):
                model = attach_saved_adapter(load_base(model_dir), adapter)
                report["verified_adapter_tensors"] = check_reloaded_weights(model, adapter)
            config, eos_ids, pad = make_generation_config(model, tokenizer, parameters)
            if sorted(eos_ids) != decode["eos_token_ids"] or pad != decode["pad_token_id"]:
                raise ValueError("The tokenizer/model EOS or padding values changed")
            report["stage"] = "generate"
            for start in range(0, len(rows), batch_size):
                group = rows[start:start + batch_size]
                active = pending & {row["record_id"] for row in group}
                if not active:
                    continue
                generated = []
                if not report["batch_adjustments"]:
                    print(f"Generate original batch {start // batch_size + 1}, {len(active)} target rows", flush=True)
                    try:
                        generated = generate_batch(model, tokenizer, config, eos_ids, pad, group, prompts, active, baseline)
                    except torch.OutOfMemoryError as error:
                        report["batch_adjustments"].append({
                            "original_batch_start": start, "from": batch_size, "to": 1, "error": str(error),
                        })
                        write_json(status_path, report)
                if report["batch_adjustments"]:
                    free_cuda()
                    for row in group:
                        rid = row["record_id"]
                        if rid in active:
                            generated = generate_batch(model, tokenizer, config, eos_ids, pad, [row], prompts,
                                                       {rid}, baseline)
                            save_rows(rows_path, generated, recorded)
                else:
                    save_rows(rows_path, generated, recorded)
                report["completed_records"] = len(recorded)
                write_json(status_path, report)
        assert set(recorded) == set(selected)
        for path, expected in report["source_sha256"].items():
            if digest(Path(path)) != expected:
                raise RuntimeError(f"An input changed during generation: {path}")
        report["baseline_inputs_unchanged"] = True
        report["completed_records"] = len(recorded)
        report["end_reasons_by_version"] = {
            str(limit): dict(Counter(row["versions"][str(limit)]["end_reason"] for row in recorded.values()))
            for limit in (OLD_LIMIT, PREFIX_LIMIT, NEW_LIMIT)
        }
        report["baseline_prefix_mismatch_ids"] = [rid for rid in selected
                                                  if not recorded[rid]["baseline_comparison"]["decoded_text_equal"]]
        report["baseline_comparison_basis"] = "exact decoded text with skip_special_tokens=True and strip(); original IDs were not saved"
        report.update(status="succeeded", stage="complete")
    except Exception as error:
        report.update(status="failed", error={"type": type(error).__name__, "message": str(error),
                                              "traceback": traceback.format_exc()})
        print(report["error"]["traceback"], file=sys.stderr, flush=True)
    finally:
        report["wall_seconds"] = round(time.perf_counter() - started, 4)
        report["attempts"].append({key: report[key] for key in ("command", "status", "stage", "wall_seconds", "error")
                                   if key in report})
        write_json(status_path, report)
    return 0 if report["status"] == "succeeded" else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    raise SystemExit(run(parser.parse_args().run_dir.resolve()))
