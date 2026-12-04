"""Prepare and use a source-matched Astra model for the desktop workspace."""

import hashlib
import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from data_pipeline.release_layout import artifact_path, batch_id
from data_pipeline.run_output import OUTPUT_ROOT, create_run_directory, publish_question, windows_output_path
from model_runtime.astra_adapter_manager import (
    digest, matching_adapter, matching_batches, model_available, train_adapter, verify_training_batch,
)
from model_runtime.local_model_client import ROOT, local_model_paths
from qa_generation.automatic_question_generation import gather
from qa_generation.question_answer import answer_miss
from source_analysis.source_evidence import SourceEvidence

from .desktop_workspace import (
    Project, WorkspaceError, checkout, display_path, git_process_options, question_bank, read_json, write_json,
)


MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
MODEL_NAME = MODEL_ID.split("/")[1]
MODEL_FILES = {"config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json",
               "special_tokens_map.json", "added_tokens.json", "merges.txt", "vocab.json",
               "model.safetensors", "model.safetensors.index.json", "chat_template.jinja"}
TRAINING_PHASES = {
    "prepare": "Preparing the verified training split...",
    "train": "Calibrating and fine-tuning Astra...",
    "reload": "Reloading and verifying the exported adapter...",
}


@dataclass(frozen=True)
class Setup:
    project: Project
    bank: Path
    dataset: dict
    model: Path
    python: Path
    installed: Path | None
    fingerprint: str | None
    adapter: Path | None = None
    legacy_report: Path | None = None

    @property
    def needs_download(self):
        return self.installed is None

    @property
    def ready(self):
        return self.adapter is not None or self.legacy_report is not None


def model_files(path):
    return sorted(item for item in path.iterdir() if item.is_file()
                  and (item.name in MODEL_FILES or item.suffix == ".safetensors"))


def model_fingerprint(path):
    inventory = [(item.name, digest(item)) for item in model_files(path)]
    return hashlib.sha256(json.dumps(inventory).encode("utf-8")).hexdigest()


def training_identity(dataset):
    return {"source": dataset["source"], "batch": dataset["batch"],
            "hashes": {name: item["sha256"] for name, item in dataset["paths_and_sha256"].items()}}


def project_adapter(plan):
    adapters = windows_output_path(plan.project.directory / "adapters")
    for receipt in sorted(adapters.glob("*/desktop-provenance.json"), reverse=True):
        try:
            expected = read_json(receipt)
            if expected["model_fingerprint"] == plan.fingerprint and expected["dataset"] == training_identity(plan.dataset):
                return matching_adapter(receipt.parent / "astra-training/run-report.json", plan.model, plan.dataset)
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return None


def legacy_adapter(plan, original_model):
    if not model_available(original_model):
        return None
    for batch in matching_batches(OUTPUT_ROOT, plan.project.source):
        report = batch / "finetuning/run-report.json"
        if not report.is_file() or batch_id(batch) != plan.dataset["batch"]:
            continue
        try:
            dataset = verify_training_batch(batch, plan.project.source)
            if training_identity(dataset) != training_identity(plan.dataset):
                continue
            matching_adapter(report, original_model, dataset)
            if plan.installed != original_model and model_fingerprint(original_model) != plan.fingerprint:
                return None
            return report
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return None


def inspect_setup(workspace, project, progress):
    progress("Checking model and adapter compatibility...")
    bank = question_bank(project)
    if bank is None:
        raise WorkspaceError("Generate a question bank for this project first.")
    try:
        dataset = verify_training_batch(bank, project.source)
    except (OSError, ValueError, KeyError) as error:
        raise WorkspaceError("This project's training split could not be verified.") from error
    original, python = local_model_paths()
    model = (workspace.directory / "models" / MODEL_NAME).resolve()
    installed = model if model_available(model) else original if model_available(original) else None
    fingerprint = model_fingerprint(installed) if installed else None
    plan = Setup(project, bank, dataset, model, python, installed, fingerprint)
    if installed is None:
        return plan
    adapter = project_adapter(plan) if installed == model else None
    legacy = legacy_adapter(plan, original) if adapter is None else None
    return Setup(project, bank, dataset, model, python, installed, fingerprint, adapter, legacy)


def download_model(python, target):
    download = (
        "import sys; from huggingface_hub import snapshot_download;"
        "snapshot_download(repo_id=sys.argv[1], local_dir=sys.argv[2], allow_patterns=sys.argv[3:], token=False)"
    )
    options = git_process_options()
    options["env"].update(HF_HUB_OFFLINE="0", TRANSFORMERS_OFFLINE="0", HF_HUB_DISABLE_IMPLICIT_TOKEN="1")
    log_path = target.parent.parent / f"{target.parent.name}-download.log"
    try:
        with log_path.open("w", encoding="utf-8") as log:
            subprocess.run([str(python), "-B", "-c", download, MODEL_ID, str(target),
                            *sorted(MODEL_FILES), "*.safetensors"], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                           check=True, **options)
    except subprocess.CalledProcessError as error:
        raise ValueError(f"Base model download failed; see {log_path}") from error


def install_model(plan, progress):
    if model_available(plan.model):
        return plan.model
    progress("Importing the installed base model..." if plan.installed else "Downloading the base model...")
    plan.model.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="model-", dir=plan.model.parent) as temporary:
        target = Path(temporary) / MODEL_NAME
        target.mkdir()
        if plan.installed:
            for original in model_files(plan.installed):
                destination = target / original.name
                try:
                    os.link(original, destination)
                except OSError:
                    shutil.copy2(original, destination)
        else:
            download_model(plan.python, target)
        if not model_available(target):
            raise ValueError("The shared model files are incomplete")
        if not model_available(plan.model):
            if plan.model.exists():
                plan.model.rename(Path(temporary).with_name(Path(temporary).name + "-incomplete"))
            try:
                target.rename(plan.model)
            except OSError:
                if not model_available(plan.model):
                    raise
    return plan.model


def import_adapter(plan, run):
    saved = read_json(plan.legacy_report)
    original = plan.legacy_report.parent / "astra-converted-adapter"
    report_dir = run / "astra-training"
    adapter = report_dir / "astra-converted-adapter"
    adapter.mkdir(parents=True)
    config = read_json(original / "adapter_config.json")
    config["base_model_name_or_path"] = str(plan.model)
    write_json(adapter / "adapter_config.json", config)
    shutil.copy2(original / "adapter_model.safetensors", adapter)
    saved.update(model_dir=str(plan.model), dataset=plan.dataset, imported_from=str(plan.legacy_report))
    saved["training"]["astra"]["adapter_path"] = str(adapter)
    report = report_dir / "run-report.json"
    write_json(report, saved)
    return report


def prepare_adapter(plan, progress, *, consent=False):
    """The ready route cannot download weights or launch training."""
    if not plan.python.is_file():
        raise WorkspaceError("Set up the local training Python environment before using Astra.")
    if not plan.ready and not consent:
        raise WorkspaceError("Download or training needs your approval.")
    run = create_run_directory(windows_output_path(plan.project.directory / "adapters")) if not plan.adapter else None
    try:
        model = install_model(plan, progress)
        fingerprint = model_fingerprint(model)
        if plan.fingerprint is not None and plan.fingerprint != fingerprint:
            raise ValueError("The base model changed after preflight")
        if plan.adapter:
            report_path = plan.adapter.parent / "run-report.json"
            return matching_adapter(report_path, model, plan.dataset)
        if plan.legacy_report:
            progress("Importing the matching Astra adapter...")
            report_path = import_adapter(plan, run)
        else:
            progress("Preparing the verified training split...")
            report_path = train_adapter(model, plan.python, plan.bank, plan.dataset, {"output": str(run)},
                                        progress=lambda step: progress(TRAINING_PHASES[step]))
        adapter = matching_adapter(report_path, model, plan.dataset)
        write_json(run / "desktop-provenance.json", {
            "dataset": training_identity(plan.dataset), "model_fingerprint": fingerprint,
            "origin": "imported" if plan.legacy_report else "trained", "report": str(report_path),
        })
        return adapter
    except Exception as error:
        directory = run or plan.adapter.parent
        write_json(directory / "desktop-model-error.json", {"type": type(error).__name__, "message": str(error)})
        raise WorkspaceError("Astra setup failed. You can retry. See {path}.", path=display_path(directory)) from error


def ask_with_adapter(plan, adapter, question, language, progress, *, trained=False):
    run = create_run_directory(windows_output_path(plan.project.directory / "answers" / plan.project.commit))
    report = {"mode": "desktop_question", "output": str(run), "commit": plan.project.commit,
              "repository": plan.project.repository, "adapter": str(adapter), "training_batch": plan.dataset["batch"],
              "question_route": "trained_adapter_generation" if trained else "existing_adapter_generation",
              "verification": {}}
    write_json(run / "question-input.json", {"question": question, "language": language})
    try:
        project = plan.project
        adapter_root = Path(display_path((project.directory / "adapters").resolve()))
        adapter_path = Path(display_path(adapter.resolve()))
        if not adapter_path.is_relative_to(adapter_root):
            raise ValueError("The selected adapter is outside this project")
        _, git, commit, repository = checkout(project.repo, project.commit)
        graph = read_json(artifact_path(plan.bank, "flow-discovery/flow-discovery.json"))
        if ({"repo_url": repository, "commit_sha": commit} != project.source
                or graph["repository"] != repository or graph["commit"] != commit):
            raise ValueError("Source checkout or call graph does not match the project")
        source = SourceEvidence(git, repository, artifact_path(plan.bank, "source-scan/source-index.jsonl"),
                                commit=commit)
        progress("Finding source evidence for the question...")
        topics, _ = gather(graph, source)
        progress("Loading Astra and generating an answer...")
        row = answer_miss(graph, source, topics, {"question": question, "language": language}, report, adapter,
                          model_paths=(plan.model, plan.python))
        backend = report["model_backend"]
        if (Path(display_path(backend["adapter_path"])) != Path(display_path(adapter))
                or backend.get("adapter_reload", 0) <= 0):
            raise ValueError("The inference backend did not verify the selected adapter")
        for excerpt in row["evidence"]:
            source.verify_excerpt(excerpt)
        publish_question(run, row, report)
        return row, run
    except Exception as error:
        report.update(status="failed", error={"type": type(error).__name__, "message": str(error)})
        write_json(run / "generation-report.json", report)
        raise WorkspaceError("Astra could not answer this question. You can retry. See {path}.",
                             path=display_path(run)) from error
