"""Run one real CUDA optimizer step each for LoRA and Astra, then reload and generate."""

import argparse
import gc
import hashlib
import json
import math
import os
import platform
import random
import subprocess
import sys
import time
import traceback
from contextlib import contextmanager
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import torch
from peft import LoraConfig, PeftModel, TaskType, get_peft_model, get_peft_model_state_dict
from peft.tuners.lora import AstraConfig, preprocess_astra
from safetensors.torch import load_file
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed


TARGETS = ("q_proj", "v_proj")
GENERATION = {"max_new_tokens": 96, "do_sample": False, "use_cache": True}
MIB = 1024**2


@dataclass
class Example:
    record: dict
    prompt: str
    prompt_ids: list[int]
    input_ids: list[int]
    labels: list[int]

    def stats(self):
        return {"record_id": self.record["record_id"], "question_id": self.record["question_id"],
                "task_type": self.record["task_type"], "language": self.record["language"],
                "prompt_tokens": len(self.prompt_ids), "sequence_tokens": len(self.input_ids),
                "supervised_tokens": sum(token != -100 for token in self.labels)}

    def batch(self, *, prompt_only=False, supervised=False):
        ids = self.prompt_ids if prompt_only else self.input_ids
        input_ids = torch.tensor([ids], dtype=torch.long, device="cuda")
        result = {"input_ids": input_ids, "attention_mask": torch.ones_like(input_ids)}
        if supervised:
            result["labels"] = torch.tensor([self.labels], dtype=torch.long, device="cuda")
        return result


def encode_prompt(tokenizer, row):
    prompt = json.dumps({"question": row["input"], "evidence": row["evidence"]},
                        ensure_ascii=False, indent=2)
    prompt_ids = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}], add_generation_prompt=True,
        tokenize=True, return_dict=True)["input_ids"]
    return prompt, prompt_ids


def encode_example(tokenizer, row):
    prompt, prompt_ids = encode_prompt(tokenizer, row)
    answer = json.dumps(row["output"], ensure_ascii=False, separators=(",", ":"))
    user = [{"role": "user", "content": prompt}]
    full_ids = tokenizer.apply_chat_template(
        user + [{"role": "assistant", "content": answer}],
        add_generation_prompt=False, tokenize=True, return_dict=True)["input_ids"]
    prefix = len(prompt_ids)
    if full_ids[:prefix] != prompt_ids:
        raise ValueError(f"Chat template does not yield an assistant boundary for {row['record_id']}")
    # Mask the complete prompt and the chat template's stop/separator tokens.
    end = full_ids.index(tokenizer.eos_token_id, prefix)
    if end <= prefix or tokenizer.decode(full_ids[prefix:end], clean_up_tokenization_spaces=False) != answer:
        raise ValueError(f"Supervised tokens do not decode to the reference answer for {row['record_id']}")
    labels = [-100] * prefix + full_ids[prefix:end] + [-100] * (len(full_ids) - end)
    return Example(row, prompt, prompt_ids, full_ids, labels)


def choose_examples(tokenizer, train_file, seed, max_length, calibration_count):
    data = train_file.read_bytes()
    rows = [json.loads(line) for line in data.decode("utf-8").splitlines() if line.strip()]
    random.Random(seed).shuffle(rows)
    chosen = []
    for row in rows:
        example = encode_example(tokenizer, row)
        if len(example.input_ids) <= max_length:
            chosen.append(example)
        if len(chosen) == calibration_count + 1:
            return chosen[0], chosen[1:], hashlib.sha256(data).hexdigest(), len(rows)
    raise ValueError(f"Need one training and {calibration_count} calibration examples fitting {max_length} tokens")


@contextmanager
def phase(result, name):
    result["stage"] = name
    print(f"{result['method']}: {name}", flush=True)
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    start = time.perf_counter()
    try:
        yield
        torch.cuda.synchronize()
    finally:
        result["stages"][name] = {
            "seconds": round(time.perf_counter() - start, 4),
            "peak_allocated_mib": round(torch.cuda.max_memory_allocated() / MIB, 3),
            "peak_reserved_mib": round(torch.cuda.max_memory_reserved() / MIB, 3),
        }


def free_cuda():
    gc.collect()
    torch.cuda.empty_cache()


def load_base(model_dir):
    return AutoModelForCausalLM.from_pretrained(
        model_dir, local_files_only=True, use_safetensors=True, trust_remote_code=False,
        dtype=torch.bfloat16, device_map={"": "cuda:0"}, attn_implementation="sdpa")


def adapter_config(method):
    return LoraConfig(task_type=TaskType.CAUSAL_LM, r=4, lora_alpha=8, lora_dropout=0.0,
                      target_modules=list(TARGETS),
                      init_lora_weights="astra" if method == "astra" else True,
                      astra_config=AstraConfig() if method == "astra" else None)


def calibrate_astra(base, config, examples):
    @torch.no_grad()
    def calibrate():
        base.eval()
        for item in examples:
            # Keep all target activations, without full-sequence vocabulary logits.
            base(**item.batch(), use_cache=False, logits_to_keep=1)

    preprocess_astra(base, config, run_model=calibrate)


def save_initial_astra(model, config, initial):
    # Load these tensors during conversion without subtracting initialization again.
    config.init_lora_weights = True
    try:
        model.save_pretrained(initial, safe_serialization=True)
    finally:
        config.init_lora_weights = "astra"
    return digest(initial / "adapter_model.safetensors")


def export_adapter(model, adapter, initial=None):
    options = {"path_initial_model_for_weight_conversion": str(initial)} if initial else {}
    model.save_pretrained(adapter, safe_serialization=True, **options)
    saved_config = read_json(adapter / "adapter_config.json")
    if saved_config["peft_type"] != "LORA" or saved_config["init_lora_weights"] is not True:
        raise RuntimeError("Expected an ordinary LoRA export for the original checkpoint")
    return saved_config["r"]


def attach_saved_adapter(base, adapter):
    model = PeftModel.from_pretrained(base, adapter, is_trainable=False,
                                      local_files_only=True, strict_adapter_check="error")
    model.eval()
    return model


def one_update(model, example, result, learning_rate):
    model.train()
    model.config.use_cache = False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    trainable = {name: param for name, param in model.named_parameters() if param.requires_grad}
    if not trainable or any(".lora_" not in name for name in trainable):
        raise RuntimeError("Expected only LoRA tensors to be trainable")
    initial = {name: param.detach().cpu().clone() for name, param in trainable.items()}
    optimizer = torch.optim.AdamW(trainable.values(), lr=learning_rate, weight_decay=0.0, foreach=False)
    optimizer.zero_grad(set_to_none=True)
    batch = example.batch(supervised=True)
    with phase(result, "forward"):
        output = model(**batch, use_cache=False)
        loss = output.loss
        loss_value = loss.item()
        if not math.isfinite(loss_value):
            raise RuntimeError(f"Non-finite training loss: {loss_value}")
        result["loss"] = loss_value
        del output
    with phase(result, "backward"):
        loss.backward()
    with phase(result, "optimizer_step"):
        optimizer.step()
        deltas = {}
        for name, param in trainable.items():
            delta = (param.detach().cpu().float() - initial[name].float()).abs().max().item()
            if not math.isfinite(delta):
                raise RuntimeError(f"Non-finite update in adapter tensor {name}")
            if delta > 0:
                deltas[name] = delta
        result["update"] = {"optimizer_steps": 1, "changed_tensors": len(deltas),
                            "trainable_tensors": len(trainable),
                            "trainable_parameters": sum(param.numel() for param in trainable.values()),
                            "parameter_dtypes": sorted({str(param.dtype) for param in trainable.values()}),
                            "max_abs_delta": max(deltas.values(), default=0.0)}
        if not deltas:
            raise RuntimeError("Optimizer step did not change any trainable adapter tensor")


def check_reloaded_weights(model, adapter):
    saved = load_file(adapter / "adapter_model.safetensors")
    loaded = get_peft_model_state_dict(model)
    if not saved or saved.keys() != loaded.keys():
        raise RuntimeError("Reloaded adapter tensor names differ from the exported weights")
    for key, tensor in saved.items():
        if not torch.equal(loaded[key].detach().cpu().to(tensor.dtype), tensor):
            raise RuntimeError(f"Reloaded adapter tensor differs from export: {key}")
    return len(saved)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8", newline="\n")
    temp.replace(path)


def run_method(args, method, tokenizer, example, calibration, result):
    base = model = None
    started = time.perf_counter()
    result.update(method=method, stages={}, status="running")
    adapter = args.output_dir / ("lora-adapter" if method == "lora" else "astra-converted-adapter")
    initial = args.output_dir / "astra-initial-adapter"
    try:
        set_seed(args.seed)
        with phase(result, "load_base_for_training"):
            base = load_base(args.model_dir)
        config = adapter_config(method)
        if method == "astra":
            result["calibration"] = {"examples": [item.stats() for item in calibration],
                                     "covariance_dtype": "float32"}
            with phase(result, "astra_calibration"):
                calibrate_astra(base, config, calibration)
        with phase(result, "inject_adapter"):
            model = get_peft_model(base, config)
            base = None
        if method == "astra":
            with phase(result, "save_initial_astra"):
                result["initial_adapter_path"] = str(initial)
                result["initial_adapter_sha256"] = save_initial_astra(model, config, initial)
        one_update(model, example, result, args.learning_rate)
        with phase(result, "save_adapter"):
            result["exported_rank"] = export_adapter(model, adapter, initial if method == "astra" else None)
            if method == "astra":
                if digest(initial / "adapter_model.safetensors") != result["initial_adapter_sha256"]:
                    raise RuntimeError("The pre-update Astra weights changed during export")
                result["path_initial_model_for_weight_conversion"] = str(initial)
            result["adapter_path"] = str(adapter)
        with phase(result, "release_trained_model"):
            model = None
            free_cuda()
            result["allocated_after_training_release_mib"] = round(torch.cuda.memory_allocated() / MIB, 3)
        with phase(result, "reload_original_and_adapter"):
            base = load_base(args.model_dir)
            model = attach_saved_adapter(base, adapter)
            base = None
            result["reload"] = {"checkpoint": str(args.model_dir), "verified_adapter_tensors": check_reloaded_weights(model, adapter),
                                "active_adapters": list(model.active_adapters)}
        with phase(result, "generate"):
            batch = example.batch(prompt_only=True)
            with torch.inference_mode():
                tokens = model.generate(**batch, **GENERATION)[0, len(example.prompt_ids):].tolist()
            del batch
            answer = tokenizer.decode(tokens, skip_special_tokens=True).strip()
            if not answer:
                raise RuntimeError("Reloaded model generated no answer text")
            sample_file = args.output_dir / f"{method}-generation.json"
            write_json(sample_file, {"record_id": example.record["record_id"], "user_prompt": json.loads(example.prompt),
                                     "generation_parameters": GENERATION, "generated_answer": answer,
                                     "generated_tokens": len(tokens)})
            result["generation"] = {"path": str(sample_file), "generated_tokens": len(tokens), "answer": answer}
        result.update(status="succeeded", stage="complete")
    except Exception as error:
        result.update(status="failed", error={"type": type(error).__name__, "message": str(error),
                                              "traceback": traceback.format_exc()})
        print(result["error"]["traceback"], file=sys.stderr, flush=True)
    finally:
        base = model = None
        free_cuda()
        result["total_seconds"] = round(time.perf_counter() - started, 4)
        result["peak_allocated_mib"] = max((stage["peak_allocated_mib"] for stage in result["stages"].values()), default=0)
        result["peak_reserved_mib"] = max((stage["peak_reserved_mib"] for stage in result["stages"].values()), default=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", required=True, type=Path)
    parser.add_argument("--train-file", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--seed", type=int, default=20261202)
    parser.add_argument("--max-seq-length", type=int, default=1024)
    parser.add_argument("--calibration-samples", type=int, default=8)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    args = parser.parse_args()
    for key in ("model_dir", "train_file", "output_dir"):
        setattr(args, key, getattr(args, key).resolve())
    if args.output_dir.is_relative_to(args.model_dir):
        parser.error("Choose an output directory outside the base checkpoint")
    if min(args.max_seq_length, args.calibration_samples) < 1 or not (0 < args.learning_rate < float("inf")):
        parser.error("Sequence length, calibration size and learning rate must be positive and finite")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    path = args.output_dir / "smoke-report.json"
    started = time.perf_counter()
    report = {
        "command": subprocess.list2cmdline([sys.executable, *sys.orig_argv[1:]]),
        "status": "running", "stage": "cuda_preflight",
        "model_dir": str(args.model_dir), "train_file": str(args.train_file),
        "versions": {"python": platform.python_version(), "torch_cuda_runtime": torch.version.cuda,
                     **{name: version(name) for name in ("torch", "transformers", "peft", "accelerate", "safetensors", "tokenizers")}},
        "cuda_available": torch.cuda.is_available(),
        "config": {"seed": args.seed, "batch_size": 1, "max_seq_length": args.max_seq_length, "rank": 4,
                   "lora_alpha": 8, "target_modules": TARGETS, "model_dtype": "bfloat16",
                   "optimizer": "AdamW", "learning_rate": args.learning_rate, "weight_decay": 0.0,
                   "gradient_checkpointing": "non-reentrant", "generation_parameters": GENERATION,
                   "label_mask": "Only the assistant reference content is supervised. Prompt and template separator tokens use -100."},
        "memory_metrics": "PyTorch CUDA max_memory_allocated and max_memory_reserved in MiB, reset per stage. Peaks include resident tensors.",
        "methods": {},
    }
    if path.is_file():
        previous = json.loads(path.read_text(encoding="utf-8"))
        if "environment_setup" in previous:
            report["environment_setup"] = previous["environment_setup"]
        if previous.get("status") != "succeeded" and previous.get("stage") != "dependency_installation":
            history = previous.pop("previous_attempts", [])
            report["previous_attempts"] = history + [previous]
    try:
        if not report["cuda_available"]:
            raise RuntimeError("torch.cuda.is_available() is False")
        if report["versions"]["peft"] != "0.22.0":
            raise RuntimeError(f"Expected PEFT 0.22.0, found {report['versions']['peft']}")
        if not torch.cuda.is_bf16_supported():
            raise RuntimeError("CUDA device does not support bfloat16")
        torch.cuda.set_device(0)
        properties = torch.cuda.get_device_properties(0)
        report["gpu"] = {"name": properties.name, "memory_mib": properties.total_memory / MIB,
                         "compute_capability": list(torch.cuda.get_device_capability(0))}
        report["stage"] = "prepare_chat_examples"
        preparation = time.perf_counter()
        tokenizer = AutoTokenizer.from_pretrained(args.model_dir, local_files_only=True, trust_remote_code=False)
        example, calibration, train_hash, row_count = choose_examples(
            tokenizer, args.train_file, args.seed, args.max_seq_length, args.calibration_samples)
        report.update(training_example=example.stats(), train_sha256=train_hash, train_records=row_count,
                      preparation_seconds=round(time.perf_counter() - preparation, 4))
        for method in ("lora", "astra"):
            report["stage"] = method
            result = report["methods"][method] = {}
            run_method(args, method, tokenizer, example, calibration, result)
            write_json(path, report)
        report["status"] = ("succeeded" if all(method["status"] == "succeeded" for method in report["methods"].values())
                            else "failed")
        report["stage"] = "complete"
    except Exception as error:
        report.update(status="failed", error={"type": type(error).__name__, "message": str(error),
                                              "traceback": traceback.format_exc()})
        print(report["error"]["traceback"], file=sys.stderr)
    finally:
        report["total_seconds"] = round(time.perf_counter() - started, 4)
        write_json(path, report)
    print(f"Smoke report: {path}", flush=True)
    return 0 if report["status"] == "succeeded" else 1


if __name__ == "__main__":
    raise SystemExit(main())
