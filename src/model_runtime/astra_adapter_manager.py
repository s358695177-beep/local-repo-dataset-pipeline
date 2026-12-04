"""Resolve and verify an Astra adapter, training one from a matched split when needed."""

import hashlib
import json
import os
import subprocess
from pathlib import Path

from data_pipeline.release_layout import batch_id
from data_pipeline.split_dataset import read_run, summarize

from .local_model_client import ROOT, check_adapter_files, local_model_paths


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def matching_batches(data_root, source):
    batches = []
    for path in data_root.glob("*/generation-report.json"):
        try:
            report = read_json(path)
            if (report["status"] == "generated" and report.get("mode") not in {"question_file", "requirement_file"}
                    and report["repository"] == source["repo_url"] and report["commit"] == source["commit_sha"]):
                batches.append(((path.parent / "finetuning/run-report.json").is_file(),
                                report["totals"]["record_count"],
                                (path.parent / "delivery-verification.json").is_file(), path.parent))
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return [path for _, _, _, path in sorted(batches, reverse=True)]


def verify_training_batch(batch, source):
    from data_pipeline.dataset_validation import validate_record

    dataset = batch / "dataset"
    train = dataset / "train.jsonl"
    manifest_path = dataset / "split-manifest.json"
    missing = [path.name for path in (train, manifest_path) if not path.is_file()]
    if missing:
        raise ValueError(f"{batch.name}: missing " + ", ".join(missing))
    rows, lines, _, actual_source, input_hashes = read_run(batch)
    manifest = read_json(manifest_path)
    historical_batch = batch_id(batch)
    if (actual_source != source or manifest["source"] != source or manifest["source_batch"] != historical_batch
            or manifest["input_sha256"] != input_hashes):
        raise ValueError(f"{batch.name}: source batch or upstream JSONL hashes differ")
    with train.open("rb") as stream:
        training = []
        for line in stream:
            row = json.loads(line)
            validate_record(row)
            if lines.get(row["record_id"]) != line:
                raise ValueError(f"{batch.name}: training row differs from published corpus: {row['record_id']}")
            training.append(row)
    if (not training or len({row["record_id"] for row in training}) != len(training)
            or summarize(training, len({row["question_id"] for row in rows})) != manifest["splits"]["train"]):
        raise ValueError(f"{batch.name}: training split differs from its manifest")
    return {"batch": historical_batch, "source": source,
            "batch_directory": str(batch.resolve()),
            "paths_and_sha256": {path.name: {"path": str(path.resolve()), "sha256": digest(path)}
                                 for path in (train, manifest_path)}}


def matching_adapter(path, model, dataset):
    report = read_json(path)
    astra = report["training"]["astra"]
    actual = report["dataset"]
    if (report["status"] != "succeeded" or astra["status"] != "succeeded"
            or Path(report["model_dir"]).resolve() != model
            or actual["source"] != dataset["source"] or actual["batch"] != dataset["batch"]):
        raise ValueError("model, source or training batch mismatch")
    # The bundled report is immutable. Allow its former dataset and adapter paths
    # only when the verified batch has moved and the report lives inside that batch.
    directory = Path(dataset["batch_directory"]) if "batch_directory" in dataset else None
    relocated = (directory is not None and directory.name != dataset["batch"]
                 and path.resolve() == directory / "finetuning/run-report.json")
    for name, entry in dataset["paths_and_sha256"].items():
        saved = actual["paths_and_sha256"][name]
        saved_path = Path(saved["path"])
        path_matches = saved_path.resolve() == Path(entry["path"]).resolve()
        if relocated:
            path_matches |= saved_path.parts[-3:] == (dataset["batch"], "dataset", name)
        if saved["sha256"] != entry["sha256"] or not path_matches:
            raise ValueError(f"{name} path or hash mismatch")
    adapter = path.parent / "astra-converted-adapter"
    saved_adapter = Path(astra["adapter_path"])
    path_matches = saved_adapter.resolve() == adapter.resolve()
    if relocated:
        path_matches |= saved_adapter.parts[-3:] == (dataset["batch"], "finetuning", adapter.name)
    if not path_matches or not check_adapter_files(adapter):
        raise ValueError("converted Astra adapter files missing or path mismatch")
    config = read_json(adapter / "adapter_config.json")
    if (config["peft_type"] != "LORA" or config["init_lora_weights"] is not True
            or config["r"] != astra["exported_rank"]
            or Path(config["base_model_name_or_path"]).resolve() != model
            or digest(adapter / "adapter_model.safetensors") != astra["adapter_sha256"]):
        raise ValueError("converted Astra configuration or weights do not match the report")
    return adapter.resolve()


def model_available(model):
    if not all((model / name).is_file() for name in ("config.json", "tokenizer_config.json", "tokenizer.json")):
        return False
    if (model / "model.safetensors").is_file():
        return True
    try:
        shards = set(read_json(model / "model.safetensors.index.json")["weight_map"].values())
    except (OSError, ValueError, KeyError, TypeError):
        return False
    return bool(shards) and all((model / name).is_file() for name in shards)


def train_adapter(model, python, batch, dataset, report, *, progress=None):
    output = Path(report["output"]) / "astra-training"
    output.mkdir()
    command = [str(python), "-B", "-u", str(ROOT / "finetuning/train_question_astra.py"),
               "--model-dir", str(model), "--dataset-dir", str(batch / "dataset"), "--output-dir", str(output),
               "--train-sha256", dataset["paths_and_sha256"]["train.jsonl"]["sha256"],
               "--manifest-sha256", dataset["paths_and_sha256"]["split-manifest.json"]["sha256"]]
    report["adapter_training"] = {"command": command, "report": str(output / "run-report.json")}
    env = os.environ | {"HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "PYTHONIOENCODING": "utf-8"}
    with (output / "training.log").open("w", encoding="utf-8") as stream:
        if progress is None:
            code = subprocess.run(command, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT).returncode
        else:
            with subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  encoding="utf-8", errors="replace",
                                  creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)) as process:
                for line in process.stdout:
                    stream.write(line)
                    stream.flush()
                    if line.startswith("Astra phase: "):
                        progress(line.removeprefix("Astra phase: ").strip())
                code = process.wait()
    if code:
        raise ValueError(f"Astra training or reload failed (exit {code}); see {output / 'training.log'}")
    return output / "run-report.json"


def resolve_adapter(batches, data_root, source, report):
    model, python = local_model_paths()
    report["base_model"] = {"target": "Qwen/Qwen2.5-1.5B-Instruct", "path": str(model)}
    if not model_available(model):
        report["question_route"] = "missing_model"
        raise ValueError(f"Download Qwen/Qwen2.5-1.5B-Instruct as safetensors to {model}; rerun the command in the report")
    if not python.is_file():
        report["question_route"] = "missing_model_environment"
        raise ValueError(f"Local model Python missing: {python}; set REQUIREMENT_PYTHON to the training interpreter")
    report["question_phase"] = "adapter_selection"
    usable, rejected = [], []
    for batch in batches:
        try:
            usable.append((batch, verify_training_batch(batch, source)))
        except (OSError, ValueError, KeyError) as error:
            rejected.append({"batch": str(batch), "reason": str(error)})
    report["rejected_training_batches"] = rejected
    saved = sorted(Path(report["output"]).parent.glob("*/astra-training/run-report.json"), reverse=True)
    for batch, dataset in usable:
        for path in [batch / "finetuning/run-report.json", *saved]:
            if not path.is_file():
                continue
            try:
                adapter = matching_adapter(path, model, dataset)
            except (OSError, ValueError, KeyError, TypeError) as error:
                report.setdefault("rejected_adapters", []).append({"report": str(path), "reason": str(error)})
                continue
            report.update(question_route="existing_adapter_generation",
                          adapter={"path": str(adapter), "report": str(path), "training": dataset})
            return adapter
    if not usable:
        report["question_route"] = "missing_training_data"
        details = " | ".join(item["reason"] for item in rejected) or f"no generated batch for this source in {data_root}"
        raise ValueError("Matching dataset/train.jsonl and split-manifest.json required: " + details)
    batch, dataset = usable[0]
    report.update(question_route="adapter_training_failed", question_phase="adapter_training")
    path = train_adapter(model, python, batch, dataset, report)
    adapter = matching_adapter(path, model, dataset)
    report.update(question_route="trained_adapter_generation",
                  adapter={"path": str(adapter), "report": str(path), "training": dataset})
    return adapter
