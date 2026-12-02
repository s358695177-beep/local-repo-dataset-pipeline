"""Audit the actual design SFT targets and test an acceptance-first prompt on Astra."""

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

_finetuning_dir = str(Path(__file__).resolve().parents[1])
if _finetuning_dir not in sys.path:
    sys.path.insert(0, _finetuning_dir)

if __package__:
    from .diagnose_astra_length import StopUnusedRows, read_rows, version
else:
    from diagnose_astra_length import StopUnusedRows, read_rows, version

from evaluation import generate_continuations, make_generation_config
from smoke_test import (AutoTokenizer, MIB, attach_saved_adapter, check_reloaded_weights,
                        digest, encode_example, encode_prompt, free_cuda, load_base, phase,
                        read_json, torch, write_json)


LIMIT = 1536
LANGUAGES = ("zh-CN", "en", "hi")
INSTRUCTION = (
    "मौजूदा आउटपुट फ़ील्ड और उत्तर की भाषा बनाए रखते हुए, पहले चलाकर जाँची जा सकने वाली "
    "स्वीकृति शर्तें लिखें। हर शर्त में इनपुट या उसे सक्रिय करने वाली स्थिति और अपेक्षित "
    "रूप से दिखाई देने वाला परिणाम साफ़ बताएं। उसके बाद स्रोत में मौजूदा व्यवहार, बदलाव "
    "कहाँ करना है और डिज़ाइन के लाभ व समझौते समझाएं।"
)


def write_record(file, row):
    file.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")


def has_test_pair(value):
    return isinstance(value, dict) and all(
        isinstance(value.get(key), str) and value[key].strip() for key in ("scenario", "expected"))


def audit_supervision(tokenizer, train_path, prior, order_path, out):
    if digest(train_path) != prior["dataset"]["paths_and_sha256"]["train.jsonl"]["sha256"]:
        raise ValueError("Training file differs from the formal run")
    if digest(order_path) != prior["training_order"]["sha256"]:
        raise ValueError("Training order differs from the formal run")
    order = read_json(order_path)
    designs = [row for row in read_rows(train_path) if row["task_type"] == "architecture_design"]
    summaries = {lang: Counter() for lang in LANGUAGES}
    path = out / "supervision-audit.jsonl"
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        for row in designs:
            rid = row["record_id"]
            example = encode_example(tokenizer, row)
            stats = example.stats()
            if stats != order["per_record"][rid] or any(rid not in epoch for epoch in order["epochs"]):
                raise ValueError(f"The re-encoded sample does not match the formal run: {rid}")
            # Formal answer_loss_sum uses labels[1:] aligned to hidden states [:-1].
            supervised_ids = [label for label in example.labels[1:] if label != -100]
            text = tokenizer.decode(supervised_ids, clean_up_tokenization_spaces=False)
            decoded = json.loads(text)
            original = row["output"].get("acceptance_checks")
            retained = decoded.get("acceptance_checks")
            pairs = sum(has_test_pair(item) for item in original) if isinstance(original, list) else 0
            complete = bool(pairs) and original == retained
            counters = summaries[row["language"]]
            counters.update({
                "design_records": 1, "records_with_explicit_test_pairs": int(bool(pairs)),
                "records_with_all_original_acceptance_retained": int(complete),
                "whole_assistant_target_equal": int(decoded == row["output"]),
                "explicit_scenario_expected_pairs": pairs,
                "retained_explicit_pairs": pairs if complete else 0,
                "supervised_tokens_per_epoch": len(supervised_ids),
            })
            if len(supervised_ids) != stats["supervised_tokens"]:
                raise ValueError(f"Causal shift changed the effective supervision count: {rid}")
            write_record(stream, {
                "record_id": rid, "question_id": row["question_id"], "workflow_id": row["workflow_id"],
                "language": row["language"], "source": row["source"], "prompt_tokens": stats["prompt_tokens"],
                "sequence_tokens": stats["sequence_tokens"], "supervised_tokens_per_epoch": len(supervised_ids),
                "epoch_count": len(order["epochs"]), "assistant_target": text,
                "original_acceptance_checks": original, "supervised_acceptance_checks": retained,
                "explicit_scenario_expected_pairs": pairs, "acceptance_preserved_exactly": complete,
                "whole_assistant_target_equal": decoded == row["output"],
                "masked_prompt_and_separators": len(example.labels) - len(supervised_ids),
            })
    temporary.replace(path)
    summary = {
        "train_sha256": digest(train_path), "training_order_sha256": digest(order_path),
        "formal_epochs": len(order["epochs"]), "field": "output.acceptance_checks[].scenario / .expected",
        "mechanical_rule": "At least one non-empty scenario/expected pair; the whole acceptance list is compared after decoding effective labels.",
        "by_language": summaries,
        "total": sum(summaries.values(), Counter()),
        "audit_path": str(path),
    }
    write_json(out / "supervision-audit.json", summary)
    print(f"Audited {len(designs)} design targets", flush=True)
    return summary


def run_batch(model, tokenizer, cfg, eos, pad, group, inputs, details, active, baseline):
    ids = [inputs[row["record_id"]] for row in group]
    width = max(map(len, ids))
    unused = [i for i, row in enumerate(group) if row["record_id"] not in active]
    options = {"logits_processor": [StopUnusedRows(unused, width, min(eos))]} if unused else {}
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    continuations = generate_continuations(model, ids, pad, cfg, **options)
    torch.cuda.synchronize()
    batch = {
        "size": len(group), "padded_prompt_tokens": width, "target_count": len(group) - len(unused),
        "wall_seconds": round(time.perf_counter() - started, 4),
        "peak_allocated_mib": round(torch.cuda.max_memory_allocated() / MIB, 3),
        "peak_reserved_mib": round(torch.cuda.max_memory_reserved() / MIB, 3),
    }
    for lane, (row, ids) in enumerate(zip(group, continuations, strict=True)):
        rid = row["record_id"]
        if rid in active:
            generated = version(tokenizer, ids, eos, LIMIT)
            yield {
                "record_id": rid, "question_id": row["question_id"], "workflow_id": row["workflow_id"],
                "language": row["language"], "task_type": row["task_type"], "lane": lane,
                "prompt": details[rid], "batch": batch, "baseline_1536_prefix": baseline[rid],
                "acceptance_first_1536": generated, "generated_token_ids": ids[:generated["generated_tokens"]],
            }


def run(run_dir):
    base = run_dir / "finetuning"
    source = base / "astra-length-diagnostic"
    out = base / "astra-design-diagnostic"
    out.mkdir(parents=True, exist_ok=True)
    outpath, status_path = out / "prompt-diagnostic.jsonl", out / "generation-run.json"
    previous = read_json(status_path) if status_path.is_file() else {}
    report = {
        "method": "astra", "status": "running", "stage": "verify_inputs",
        "stages": previous.get("stages", {}), "batch_adjustments": previous.get("batch_adjustments", []),
        "command": subprocess.list2cmdline([sys.executable, *sys.orig_argv[1:]]),
        "instruction_suffix": "\n\n" + INSTRUCTION,
        "scope": "Diagnostic on the same 10 previously reviewed Hindi design test records.",
    }
    started = time.perf_counter()
    try:
        prior_path, order_path = base / "run-report.json", base / "training-order.json"
        train_path, test_path = run_dir / "dataset/train.jsonl", run_dir / "dataset/test.jsonl"
        adapter = base / "astra-converted-adapter"
        config_path, weights_path = adapter / "adapter_config.json", adapter / "adapter_model.safetensors"
        original_answers = base / "astra-test-answers.jsonl"
        length_run, length_rows, length_scores = (source / name for name in
            ("generation-run.json", "length-diagnostic.jsonl", "design-scores.jsonl"))
        inputs = [prior_path, order_path, train_path, test_path, config_path, weights_path,
                  original_answers, length_run, length_rows, length_scores, base / "scoring-rubric.json"]
        report["source_sha256"] = {str(path): digest(path) for path in inputs}
        if outpath.is_file() and (previous.get("source_sha256") != report["source_sha256"]
                                 or previous.get("instruction_suffix") != report["instruction_suffix"]):
            raise ValueError("Existing results use different inputs or instruction")
        prior, length = read_json(prior_path), read_json(length_run)
        parameters = dict(prior["config"]["generation"])
        decode = prior["evaluation"]["astra"]["decode"]
        if (length["status"] != "succeeded" or length["baseline_decode"] != decode
                or any(parameters[key] != decode[key] for key in parameters)
                or decode["padding_side"] != "left"
                or any(digest(Path(path)) != value for path, value in length["source_sha256"].items())):
            raise ValueError("Length diagnostic inputs or generation setup changed")
        parameters["max_new_tokens"] = LIMIT
        report.update(generation=parameters, baseline_decode=decode, target_record_ids=length["target_record_ids"],
                      base_checkpoint=prior["model_dir"], adapter_path=str(adapter))
        baseline = {row["record_id"]: row["versions"][str(LIMIT)] for row in read_rows(length_rows)}
        rows = read_rows(test_path)
        targets = [row["record_id"] for row in rows
                   if row["language"] == "hi" and row["task_type"] == "architecture_design"]
        if len(targets) != 10 or targets != length["target_record_ids"] or set(targets) != set(baseline):
            raise ValueError("Expected the same 10 Hindi design records as the length diagnostic")
        original = {row["record_id"]: row for row in read_rows(original_answers)}
        report["stage"] = "audit_supervision"
        write_json(status_path, report)
        tokenizer = AutoTokenizer.from_pretrained(prior["model_dir"], local_files_only=True, trust_remote_code=False)
        report["supervision_audit"] = audit_supervision(tokenizer, train_path, prior, order_path, out)
        report["stage"] = "verify_prompts"
        prompts, details = {}, {}
        for row in rows:
            rid = row["record_id"]
            prompt, prompts[rid] = encode_prompt(tokenizer, row)
            before = hashlib.sha256(prompt.encode()).hexdigest()
            if before != original[rid]["prompt_sha256"] or len(prompts[rid]) != original[rid]["prompt_tokens"]:
                raise ValueError(f"Original prompt differs for {rid}")
            if rid in baseline:
                changed = {**row, "input": row["input"] + report["instruction_suffix"]}
                edited, ids = encode_prompt(tokenizer, changed)
                prompts[rid] = ids
                details[rid] = {
                    "original_prompt_sha256": before, "prompt_sha256": hashlib.sha256(edited.encode()).hexdigest(),
                    "original_prompt_tokens": original[rid]["prompt_tokens"], "prompt_tokens": len(ids),
                    "user_content": json.loads(edited),
                }
        saved = read_rows(outpath)
        completed = {row["record_id"] for row in saved}
        if len(completed) != len(saved) or not completed <= set(targets):
            raise ValueError("Unexpected or duplicate diagnostic rows")
        report["completed_records"] = len(completed)
        if completed != set(targets):
            if not torch.cuda.is_available():
                raise RuntimeError("CUDA is required")
            report["gpu"] = torch.cuda.get_device_name(0)
            with phase(report, "load_and_verify_adapter"):
                model = attach_saved_adapter(load_base(prior["model_dir"]), adapter)
                report["verified_adapter_tensors"] = check_reloaded_weights(model, adapter)
            cfg, eos, pad = make_generation_config(model, tokenizer, parameters)
            if sorted(eos) != decode["eos_token_ids"] or pad != decode["pad_token_id"]:
                raise ValueError("EOS or padding differs from the original evaluation")
            report["stage"] = "generate"
            write_json(status_path, report)
            batch_size = decode["batch_size"]
            with outpath.open("a", encoding="utf-8", newline="\n") as stream:
                for offset in range(0, len(rows), batch_size):
                    group = rows[offset:offset + batch_size]
                    active = ({row["record_id"] for row in group} & set(targets)) - completed
                    if not active:
                        continue
                    print(f"Diagnostic batch {offset // batch_size + 1}, {len(active)} target rows", flush=True)
                    if not report["batch_adjustments"]:
                        try:
                            generated = list(run_batch(model, tokenizer, cfg, eos, pad, group, prompts,
                                                       details, active, baseline))
                        except torch.OutOfMemoryError as error:
                            report["batch_adjustments"].append({"batch_start": offset, "new_batch_size": 1,
                                                                "error": str(error)})
                            write_json(status_path, report)
                    if report["batch_adjustments"]:
                        free_cuda()
                        generated = (item for row in group if row["record_id"] in active
                                     for item in run_batch(model, tokenizer, cfg, eos, pad, [row],
                                                           prompts, details, active, baseline))
                    for result in generated:
                        write_record(stream, result)
                        stream.flush()
                        os.fsync(stream.fileno())
                        completed.add(result["record_id"])
                        answer = result["acceptance_first_1536"]
                        print(f"{len(completed)}/10 {result['record_id']} "
                              f"{answer['generated_tokens']} {answer['end_reason']}", flush=True)
                    report["completed_records"] = len(completed)
                    write_json(status_path, report)
        else:
            report.update({key: previous[key] for key in ("gpu", "verified_adapter_tensors") if key in previous})
        if completed != set(targets) or any(digest(Path(path)) != value
                                            for path, value in report["source_sha256"].items()):
            raise RuntimeError("Incomplete output or changed input")
        report["baseline_inputs_unchanged"] = True
        report["new_end_reasons"] = Counter(row["acceptance_first_1536"]["end_reason"] for row in read_rows(outpath))
        report.update(status="succeeded", stage="complete")
    except Exception as error:
        report.update(status="failed", error={"type": type(error).__name__, "message": str(error),
                                              "traceback": traceback.format_exc()})
        print(report["error"]["traceback"], file=sys.stderr, flush=True)
    finally:
        report["wall_seconds"] = round(time.perf_counter() - started, 4)
        write_json(status_path, report)
    return 0 if report["status"] == "succeeded" else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    raise SystemExit(run(parser.parse_args().run_dir.resolve()))
