"""Train two Qwen2.5 adapters locally and evaluate them against the original checkpoint."""

import argparse
import json
import math
import platform
import random
import statistics
import subprocess
import sys
import time
import traceback
from collections import Counter
from importlib.metadata import version
from pathlib import Path

from smoke_test import (
    MIB, TARGETS, AutoTokenizer, adapter_config, attach_saved_adapter, calibrate_astra,
    check_reloaded_weights, digest, encode_example, export_adapter, free_cuda, get_peft_model,
    load_base, phase, read_json, save_initial_astra, set_seed, torch, write_json,
)
from torch.nn import functional as F
from torch.utils.checkpoint import checkpoint


EPOCHS = 2
ACCUMULATION = 8
RANK = 4
LEARNING_RATE = 2e-4
GENERATION = {"max_new_tokens": 768, "do_sample": False, "num_beams": 1, "use_cache": True}
METHODS = ("base", "lora", "astra")


def read_records(directory, split, manifest):
    path = directory / f"{split}.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    info = manifest["splits"][split]
    actual_groups = {row["group_id"] for row in rows}
    languages = Counter(row["language"] for row in rows)
    if (len(rows) != info["records"] or len({row["record_id"] for row in rows}) != len(rows)
            or actual_groups != set(info["group_ids"]) or languages != info["by_language"]
            or any(row["source"] != manifest["source"] for row in rows)):
        raise ValueError(f"{path} does not match the split manifest")
    return rows


def length_stats(examples):
    lengths = [len(example.input_ids) for example in examples]
    return {"records": len(lengths), "min": min(lengths), "median": statistics.median(lengths),
            "max": max(lengths), "over_1024": sum(length > 1024 for length in lengths)}


def prepare(tokenizer, args, report):
    manifest_path = args.dataset_dir / "split-manifest.json"
    manifest = read_json(manifest_path)
    train_rows, test_rows = (read_records(args.dataset_dir, side, manifest) for side in ("train", "test"))
    for key in ("record_id", "question_id", "group_id"):
        if {row[key] for row in train_rows} & {row[key] for row in test_rows}:
            raise ValueError(f"Train/test overlap in {key}")
    if len(train_rows) % ACCUMULATION:
        raise ValueError("Training records must divide evenly into accumulation groups")
    report["dataset"] = {
        "batch": manifest["source_batch"], "source": manifest["source"],
        "paths_and_sha256": {name: {"path": str(args.dataset_dir / name),
                                   "sha256": digest(args.dataset_dir / name)}
                             for name in ("train.jsonl", "test.jsonl", "split-manifest.json")},
        "records_by_language": {"train": dict(Counter(row["language"] for row in train_rows)),
                                "test": dict(Counter(row["language"] for row in test_rows))},
    }
    training = [encode_example(tokenizer, row) for row in train_rows]
    examples = {item.record["record_id"]: item for item in training}
    sample_stats = {key: item.stats() for key, item in examples.items()}
    test = [encode_example(tokenizer, row) for row in test_rows]
    lengths = length_stats(training)
    max_record = max(training, key=lambda item: len(item.input_ids))
    report["tokenization"] = {
        "train_length": lengths,
        "train_length_by_language": {
            lang: length_stats([item for item in training if item.record["language"] == lang])
            for lang in ("zh-CN", "en", "hi")
        },
        "test_max_prompt_tokens": max(len(item.prompt_ids) for item in test),
        "sequence_limit": lengths["max"], "longest_record": max_record.stats(),
        "truncation_rule": "none; complete prompt, evidence and reference answer retained",
        "affected_record_ids": [],
        "supervised_tokens_per_train_epoch_by_language": {
            lang: sum(item["supervised_tokens"] for item in sample_stats.values() if item["language"] == lang)
            for lang in ("zh-CN", "en", "hi")
        },
    }
    if any(item["supervised_tokens"] < 1 for item in sample_stats.values()):
        raise ValueError("Found a training record without supervised tokens")
    smoke = read_json(args.smoke_report)
    if smoke["status"] != "succeeded" or smoke["train_sha256"] != report["dataset"]["paths_and_sha256"]["train.jsonl"]["sha256"]:
        raise ValueError("The successful smoke report must use the same training file")
    calibration_stats = smoke["methods"]["astra"]["calibration"]["examples"]
    calibration_ids = [item["record_id"] for item in calibration_stats]
    if (len(set(calibration_ids)) != 8
            or any(sample_stats.get(item["record_id"]) != item for item in calibration_stats)):
        raise ValueError("Astra calibration samples must match the successful smoke run")
    report["calibration_source"] = {"smoke_report": str(args.smoke_report),
                                    "sha256": digest(args.smoke_report), "record_ids": calibration_ids}
    orders = []
    rng = random.Random(args.seed)
    for _ in range(EPOCHS):
        order = list(examples)
        rng.shuffle(order)
        orders.append(order)
    order_file = args.output_dir / "training-order.json"
    write_json(order_file, {"seed": args.seed, "epochs": orders, "per_record": sample_stats})
    report["training_order"] = {"path": str(order_file), "sha256": digest(order_file)}
    return [[examples[key] for key in order] for order in orders], [examples[key] for key in calibration_ids], test


def answer_loss_sum(model, batch, chunk_size):
    # Causal LM targets at position t are predicted from the hidden state at t-1.
    # The injected adapters are in the decoder. Project only answer positions and
    # recompute small logits chunks in backward instead of retaining full vocab logits.
    base = model.get_base_model()
    labels = batch["labels"][0, 1:]
    valid = labels != -100
    hidden = base.model(input_ids=batch["input_ids"], attention_mask=batch["attention_mask"],
                        use_cache=False).last_hidden_state[0, :-1][valid]

    def project_and_score(states, targets):
        return F.cross_entropy(base.get_output_embeddings()(states).float(), targets, reduction="sum")

    return sum(checkpoint(project_and_score, states, targets, use_reentrant=False,
                          preserve_rng_state=False)
               for states, targets in zip(hidden.split(chunk_size), labels[valid].split(chunk_size), strict=True))


def train_epochs(model, orders, args, result, report, report_file):
    model.train()
    model.config.use_cache = False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    params = {name: value for name, value in model.named_parameters() if value.requires_grad}
    if not params or any(".lora_" not in name for name in params):
        raise RuntimeError("Only adapter parameters should be trainable")
    initial = {name: value.detach().cpu().clone() for name, value in params.items()}
    optimizer = torch.optim.AdamW(params.values(), lr=LEARNING_RATE, weight_decay=0.0, foreach=False)
    result.update(optimizer_steps=0, examples_processed=0, epochs=[],
                  trainable_parameters=sum(value.numel() for value in params.values()),
                  trainable_tensors=len(params), parameter_dtypes=sorted({str(value.dtype) for value in params.values()}))
    tokens_used, records_used = Counter(), Counter()
    initial_check = True
    has_short_example = any(len(example.input_ids) <= 768 for example in orders[0])
    for epoch, examples in enumerate(orders, 1):
        example_tokens = [item.stats()["supervised_tokens"] for item in examples]
        consumed = Counter()
        epoch_loss, total_tokens = 0.0, 0
        with phase(result, f"train_epoch_{epoch}"):
            for start in range(0, len(examples), ACCUMULATION):
                batch_tokens = example_tokens[start:start + ACCUMULATION]
                group_tokens = sum(batch_tokens)
                losses = []
                optimizer.zero_grad(set_to_none=True)
                for example, num_tokens in zip(examples[start:start + ACCUMULATION], batch_tokens, strict=True):
                    batch = example.batch(supervised=True)
                    if initial_check and not has_short_example:
                        # Keep some prompt tokens and the beginning of the answer in the
                        # memory-bounded native loss probe. Train on the original batch.
                        labels = batch["labels"][0]
                        first = int((labels != -100).nonzero()[0].item())
                        offset = max(0, min(first - 64, len(example.input_ids) - 768))
                        probe = {key: value[:, offset:offset + 768] for key, value in batch.items()}
                        targets = int((probe["labels"][0, 1:] != -100).sum().item())
                        with torch.no_grad():
                            native = model(**probe, use_cache=False).loss.item()
                            compact = answer_loss_sum(model, probe, args.loss_chunk_size).item() / targets
                        if not math.isclose(native, compact, rel_tol=2e-3, abs_tol=3e-3):
                            raise RuntimeError(f"Chunked loss differs from native masked loss: {compact} vs {native}")
                        result["masked_loss_check"] = {"record_id": example.record["record_id"],
                                                       "native": native, "chunked": compact,
                                                       "probe_offset": offset, "probe_length": 768,
                                                       "supervised_tokens": targets}
                        initial_check = False
                    summed_loss = answer_loss_sum(model, batch, args.loss_chunk_size)
                    if initial_check and len(example.input_ids) <= 768:
                        with torch.no_grad():
                            native = model(**batch, use_cache=False).loss.item()
                        compact = summed_loss.detach().item() / num_tokens
                        if not math.isclose(native, compact, rel_tol=2e-3, abs_tol=3e-3):
                            raise RuntimeError(f"Chunked loss differs from native masked loss: {compact} vs {native}")
                        result["masked_loss_check"] = {"record_id": example.record["record_id"],
                                                       "native": native, "chunked": compact}
                        initial_check = False
                    (summed_loss / group_tokens).backward()
                    losses.append(summed_loss.detach())
                    del batch, summed_loss
                    lang = example.record["language"]
                    consumed[lang] += num_tokens
                    tokens_used[lang] += num_tokens
                    records_used[lang] += 1
                    result["examples_processed"] += 1
                group_loss = torch.stack(losses).sum().item()
                if not math.isfinite(group_loss):
                    raise RuntimeError(f"Non-finite loss in epoch {epoch}, record offset {start}")
                optimizer.step()
                result["optimizer_steps"] += 1
                total_tokens += group_tokens
                epoch_loss += group_loss
                if result["optimizer_steps"] % 12 == 0:
                    result["progress"] = {"epoch": epoch, "completed_in_epoch": min(start + ACCUMULATION, len(examples)),
                                          "epoch_running_loss": epoch_loss / total_tokens}
                    print(f"{result['method']}: step {result['optimizer_steps']}, "
                          f"{epoch_loss / total_tokens:.4f} loss in epoch {epoch}", flush=True)
                    write_json(report_file, report)
        result["epochs"].append({"epoch": epoch, "examples": len(examples),
                                 "supervised_tokens_by_language": dict(consumed),
                                 "mean_token_loss": epoch_loss / total_tokens})
        write_json(report_file, report)
    differences = [(value.detach().cpu() - initial[name]).abs().max().item() for name, value in params.items()]
    if not all(math.isfinite(delta) for delta in differences) or max(differences) <= 0:
        raise RuntimeError("Training did not produce a finite, nonzero adapter change")
    expected_steps = sum((len(epoch) + ACCUMULATION - 1) // ACCUMULATION for epoch in orders)
    if result["optimizer_steps"] != expected_steps or initial_check:
        raise RuntimeError("Expected optimizer update count and masked loss check were not reached")
    result.update(records_processed_by_language=dict(records_used), supervised_tokens_by_language=dict(tokens_used),
                  changed_tensors=sum(delta > 0 for delta in differences), max_abs_delta=max(differences))


def train_method(method, args, orders, calibration, report, report_file):
    result = report["training"][method] = {"method": method, "status": "running", "stages": {}, "training_rank": RANK}
    started = time.perf_counter()
    base = model = None
    try:
        set_seed(args.seed)
        with phase(result, "load_base"):
            base = load_base(args.model_dir)
        config = adapter_config(method)
        initial = args.output_dir / "astra-initial-adapter" if method == "astra" else None
        if initial:
            with phase(result, "astra_calibration"):
                result["calibration"] = {"examples": [item.stats() for item in calibration],
                                         "covariance_dtype": "float32"}
                calibrate_astra(base, config, calibration)
        with phase(result, "inject_adapter"):
            model = get_peft_model(base, config)
            base = None
        if initial:
            with phase(result, "save_initial_astra"):
                result["initial_adapter_path"] = str(initial)
                result["initial_adapter_sha256"] = save_initial_astra(model, config, initial)
        train_epochs(model, orders, args, result, report, report_file)
        adapter = args.output_dir / ("lora-adapter" if method == "lora" else "astra-converted-adapter")
        with phase(result, "export_adapter"):
            result["exported_rank"] = export_adapter(model, adapter, initial)
            if initial and digest(initial / "adapter_model.safetensors") != result["initial_adapter_sha256"]:
                raise RuntimeError("Astra's initial weights changed during export")
            result["adapter_path"] = str(adapter)
            result["adapter_sha256"] = digest(adapter / "adapter_model.safetensors")
        result.update(stage="complete", status="succeeded")
    except Exception as error:
        log_failure(result, error)
    finally:
        base = model = None
        finish(result, started)
        write_json(report_file, report)


def log_failure(result, error):
    result.update(status="failed", error={"type": type(error).__name__, "message": str(error),
                                          "traceback": traceback.format_exc()})
    print(result["error"]["traceback"], file=sys.stderr, flush=True)


def finish(result, started):
    free_cuda()
    result["total_seconds"] = round(time.perf_counter() - started, 4)
    for metric in ("peak_allocated_mib", "peak_reserved_mib"):
        result[metric] = max((stage[metric] for stage in result["stages"].values()), default=0.0)
    result["allocated_after_release_mib"] = round(torch.cuda.memory_allocated() / MIB, 3)


def evaluate_method(method, args, tokenizer, examples, report, report_file, *, generation_parameters=None):
    from evaluation import generate_test_answers, summarize

    result = report["evaluation"][method] = {"method": method, "status": "running", "stages": {}}
    started = time.perf_counter()
    base = model = None
    try:
        with phase(result, "load_original"):
            base = load_base(args.model_dir)
            base.eval()
        if method == "base":
            model, base = base, None
        else:
            with phase(result, "attach_and_verify_adapter"):
                training = report["training"][method]
                adapter = Path(training["adapter_path"])
                if digest(adapter / "adapter_model.safetensors") != training["adapter_sha256"]:
                    raise RuntimeError("Exported adapter checksum changed")
                model = attach_saved_adapter(base, adapter)
                base = None
                result["verified_adapter_tensors"] = check_reloaded_weights(model, adapter)
                result["adapter_path"] = str(adapter)
        path = args.output_dir / f"{method}-test-answers.jsonl"
        result["answers_path"] = str(path)
        with phase(result, "generate_and_check"):
            rows = generate_test_answers(model, tokenizer, examples, generation_parameters or GENERATION,
                                         args.eval_batch_size, path, result)
        result["counts_and_automatic_scores"] = summarize(rows)
        result.update(stage="complete", status="succeeded")
    except Exception as error:
        log_failure(result, error)
    finally:
        base = model = None
        finish(result, started)
        write_json(report_file, report)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--model-dir", required=True, type=Path)
    cli.add_argument("--dataset-dir", required=True, type=Path)
    cli.add_argument("--smoke-report", required=True, type=Path)
    cli.add_argument("--output-dir", required=True, type=Path)
    cli.add_argument("--seed", type=int, default=20261202)
    cli.add_argument("--loss-chunk-size", type=int, default=256)
    cli.add_argument("--eval-batch-size", type=int, default=8)
    args = cli.parse_args()
    for key in ("model_dir", "dataset_dir", "smoke_report", "output_dir"):
        setattr(args, key, getattr(args, key).resolve())
    if args.output_dir.is_relative_to(args.model_dir) or args.output_dir.is_relative_to(args.dataset_dir):
        cli.error("Write training artifacts outside the input directories")
    if min(args.loss_chunk_size, args.eval_batch_size) < 1:
        cli.error("Loss chunk and evaluation batch sizes must be positive")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    report_file = args.output_dir / "run-report.json"
    started = time.perf_counter()
    report = {
        "status": "running", "stage": "cuda_preflight",
        "command": subprocess.list2cmdline([sys.executable, *sys.orig_argv[1:]]),
        "model_dir": str(args.model_dir), "training": {}, "evaluation": {},
        "versions": {"python": platform.python_version(), "cuda_runtime": torch.version.cuda,
                     **{key: version(key) for key in ("torch", "transformers", "peft", "accelerate", "safetensors", "tokenizers")}},
        "config": {"seed": args.seed, "epochs": EPOCHS, "batch_size": 1, "gradient_accumulation": ACCUMULATION,
                   "training_rank": RANK, "target_modules": TARGETS, "lora_alpha": 8, "lora_dropout": 0.0,
                   "base_dtype": "bfloat16", "optimizer": "AdamW", "learning_rate": LEARNING_RATE, "weight_decay": 0.0,
                   "gradient_checkpointing": "non-reentrant", "vocabulary_loss_chunk": args.loss_chunk_size,
                   "loss": "causally shifted answer content only; token-weighted across each accumulation group",
                   "eval_batch_size": args.eval_batch_size, "generation": GENERATION,
                   "eval_prompt": "identical Qwen chat template with question and source evidence only"},
        "memory_metrics": "PyTorch CUDA allocated and reserved peaks in MiB, reset per stage and including resident weights",
    }
    try:
        if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
            raise RuntimeError("A CUDA device with BF16 support is required")
        torch.cuda.set_device(0)
        device = torch.cuda.get_device_properties(0)
        report["gpu"] = {"name": device.name, "total_mib": device.total_memory / MIB,
                         "free_before_model_mib": round(torch.cuda.mem_get_info()[0] / MIB, 3)}
        report["stage"] = "prepare_dataset"
        prep = time.perf_counter()
        tokenizer = AutoTokenizer.from_pretrained(args.model_dir, local_files_only=True, trust_remote_code=False)
        orders, calibration, test = prepare(tokenizer, args, report)
        report["preparation_seconds"] = round(time.perf_counter() - prep, 4)
        report["expected_training_steps_per_method"] = sum(len(epoch) for epoch in orders) // ACCUMULATION
        report["stage"] = "training"
        write_json(report_file, report)
        for method in METHODS[1:]:
            train_method(method, args, orders, calibration, report, report_file)
        report["stage"] = "evaluation"
        for method in METHODS:
            if method == "base" or report["training"][method]["status"] == "succeeded":
                evaluate_method(method, args, tokenizer, test, report, report_file)
        report["stage"] = "assemble_review"
        from evaluation import write_review

        report["scoring"] = write_review(args.output_dir, test, report["evaluation"])
        for name, entry in report["dataset"]["paths_and_sha256"].items():
            if digest(Path(entry["path"])) != entry["sha256"]:
                raise RuntimeError(f"Input changed during execution: {name}")
        report["inputs_unchanged"] = True
        report["status"] = ("succeeded" if len(report["evaluation"]) == 3 and all(
            item["status"] == "succeeded" for item in report["evaluation"].values()) else "failed")
        report["stage"] = "complete"
    except Exception as error:
        log_failure(report, error)
    finally:
        report["total_seconds"] = round(time.perf_counter() - started, 4)
        write_json(report_file, report)
    print(f"Run report: {report_file}", flush=True)
    return 0 if report["status"] == "succeeded" else 1


if __name__ == "__main__":
    raise SystemExit(main())
