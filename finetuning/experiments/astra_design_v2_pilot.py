"""Lock a group split and run a paired one-epoch Astra design supervision pilot."""

import argparse
import json
import math
import random
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

_finetuning_dir = str(Path(__file__).resolve().parents[1])
if _finetuning_dir not in sys.path:
    sys.path.insert(0, _finetuning_dir)

if __package__:
    from .diagnose_astra_length import read_rows
else:
    from diagnose_astra_length import read_rows

from smoke_test import AutoTokenizer, digest, encode_example, read_json, torch, write_json
from train_and_evaluate import ACCUMULATION, LEARNING_RATE, evaluate_method, length_stats, train_method


LANGS = {"zh-CN", "en", "hi"}
SEED = 20261202
HELD_OUT = 8


def write_rows(path, rows):
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
    temporary.replace(path)


def prepare(out, train, historical, paths):
    manifest = out / "validation-manifest.json"
    if manifest.exists():
        raise ValueError("Validation manifest already exists")
    designs = defaultdict(lambda: defaultdict(list))
    for row in train:
        if row["task_type"] == "architecture_design":
            designs[row["group_id"]][row["question_id"]].append(row)
    if any(len(q) != 1 or any(len(r) != 3 or {x["language"] for x in r} != LANGS for r in q.values())
           for q in designs.values()):
        raise ValueError("Expected one complete trilingual design question per eligible group")
    groups = random.Random(SEED).sample(sorted(designs), HELD_OUT)
    held = [r for r in train if r["group_id"] in groups]
    validation = [r for r in held if r["task_type"] == "architecture_design"]
    remaining = [r for r in train if r["group_id"] not in groups]
    if set(groups) & {r["group_id"] for r in historical}:
        raise ValueError("Pilot validation overlaps the historical test groups")
    validation_path = out / "validation.jsonl"
    write_rows(validation_path, validation)
    order = sorted(r["record_id"] for r in remaining)
    random.Random(SEED).shuffle(order)
    lookup = {r["record_id"]: r for r in train}
    calibration = [rid for rid in order if lookup[rid]["task_type"] == "business_qa"][:8]
    write_json(manifest, {
        "seed": SEED, "sampling": "sample 8 of the sorted design group IDs; include every language for those designs",
        "source_sha256": {str(p): digest(p) for p in paths},
        "validation_file_sha256": digest(validation_path), "group_ids": groups,
        "question_ids": [next(iter(designs[g])) for g in groups],
        "validation_record_ids": [r["record_id"] for r in validation],
        "excluded_record_ids": [r["record_id"] for r in held],
        "excluded_by_task": Counter(r["task_type"] for r in held),
        "training_order": order, "calibration_record_ids": calibration,
        "calibration_policy": "first 8 business records in the shared seeded training order, including original answers",
    })
    (out / "validation-manifest.sha256").write_text(digest(manifest) + "\n", encoding="ascii")
    write_rows(out / "control-train.jsonl", remaining)
    print(f"Locked {len(groups)} groups, {len(validation)} evaluation rows, {len(remaining)} training rows.")


def take_partition(out, train):
    path = out / "validation-manifest.json"
    expected = (out / "validation-manifest.sha256").read_text(encoding="ascii").strip()
    if digest(path) != expected:
        raise ValueError("Locked manifest changed")
    manifest = read_json(path)
    if any(digest(Path(p)) != h for p, h in manifest["source_sha256"].items()):
        raise ValueError("Original inputs changed")
    if digest(out / "validation.jsonl") != manifest["validation_file_sha256"]:
        raise ValueError("Validation records changed")
    train_by_id = {row["record_id"]: row for row in train}
    order = manifest["training_order"]
    groups = set(manifest["group_ids"])
    assert len(order) == len(set(order)) and set(order) == {r["record_id"] for r in train if r["group_id"] not in groups}
    assert set(manifest["calibration_record_ids"]) <= set(order)
    assert set(order).isdisjoint(manifest["excluded_record_ids"])
    return manifest, train_by_id


def rewrite(out, manifest, repo):
    remaining = read_rows(out / "control-train.jsonl")
    if {r["record_id"] for r in remaining} != set(manifest["training_order"]):
        raise ValueError("Control inputs do not match the locked training partition")
    proposals = read_rows(out / "reference-rewrite-spec.jsonl")
    groups = defaultdict(list)
    for row in remaining:
        if row["task_type"] == "architecture_design":
            groups[row["question_id"]].append(row)
    if [r["remaining_design_number"] for r in proposals] != list(range(1, len(groups) + 1)):
        raise ValueError("Every remaining design question needs a reviewed rewrite")
    files = {}
    checked = 0
    output_by_record = {}
    changes = []
    stable_symbols = re.compile(r"\b(?:[245]\d\d|[A-Z]{2,}(?:_[A-Z]+)+|(?:scheduleState|lookupMeta|includeLookupMeta|includeScheduleState|includeCount|includeQueryScope|X-Query-Scope|returnedCount|FOUND|CANCELLED))\b")
    repo = repo.resolve()
    for (qid, translations), proposal in zip(groups.items(), proposals, strict=True):
        if {row["language"] for row in translations} != LANGS or set(proposal["variants"]) != LANGS:
            raise ValueError(f"Missing translation of {qid}")
        symbols = set()
        for row in translations:
            for evidence in row["evidence"]:
                path = evidence["file_path"]
                commit = row["source"]["commit_sha"]
                key = (commit, path)
                if key not in files:
                    payload = subprocess.check_output([
                        "git", "-c", f"safe.directory={repo.as_posix()}", "-C", str(repo), "show", f"{commit}:{path}",
                    ])
                    files[key] = payload.decode("utf-8").splitlines()
                start, end = evidence["start_line"], evidence["end_line"]
                if "\n".join(files[key][start - 1:end]) + "\n" != evidence["code"]:
                    raise ValueError(f"Evidence mismatch at {commit}:{path}:{start}")
                checked += 1
            value = proposal["variants"][row["language"]]
            new = json.loads(json.dumps(row["output"]))
            new["acceptance_checks"] = [{key: value[key] for key in ("scenario", "expected")}]
            if "proposal_addition" in value:
                new["proposed_changes"][0]["statement"] += " " + value["proposal_addition"]
                for step in new["design_trace"]:
                    step["decision"] += " " + value["proposal_addition"]
            symbols.add(tuple(sorted(set(stable_symbols.findall(value["scenario"] + " " + value["expected"])))))
            rid = row["record_id"]
            output_by_record[rid] = new
            changes.append({
                "record_id": rid, "question_id": qid, "workflow_id": row["workflow_id"],
                "language": row["language"], "evidence": row["evidence"],
                "before_output": row["output"], "after_output": new, "reason_zh": proposal["reason_zh"],
            })
        if len(symbols) != 1:
            raise ValueError(f"Technical acceptance markers differ across languages: {qid}: {symbols}")
    improved = [{**row, "output": output_by_record[row["record_id"]]}
                if row["record_id"] in output_by_record else row for row in remaining]
    write_rows(out / "improved-train.jsonl", improved)
    write_rows(out / "reference-rewrites.jsonl", changes)
    write_json(out / "rewrite-report.json", {
        "questions": len(groups), "records": len(changes), "source_excerpt_checks": checked,
        "java_files": len(files), "changed_record_ids": list(output_by_record),
        "spec_sha256": digest(out / "reference-rewrite-spec.jsonl"),
        "improved_train_sha256": digest(out / "improved-train.jsonl"),
        "symbol_check": "Literal response codes, optional query flags and named fields checked across languages.",
    })


def run_arm(args, out, prior, manifest, original):
    args.output_dir = out / args.arm
    args.output_dir.mkdir(exist_ok=True)
    args.model_dir = Path(prior["model_dir"])
    args.seed = manifest["seed"]
    args.loss_chunk_size = prior["config"]["vocabulary_loss_chunk"]
    args.eval_batch_size = prior["evaluation"]["astra"]["decode"]["batch_size"]
    cfg = prior["config"]
    if cfg["learning_rate"] != LEARNING_RATE or cfg["gradient_accumulation"] != ACCUMULATION:
        raise ValueError("Formal optimizer settings differ")
    path = out / f"{args.arm}-train.jsonl"
    by_id = {r["record_id"]: r for r in read_rows(path)}
    order = manifest["training_order"]
    if set(by_id) != set(order):
        raise ValueError("Training file and locked input order differ")
    for rid, row in by_id.items():
        before = original[rid]
        if row["task_type"] == "architecture_design" and args.arm == "improved":
            if {**row, "output": before["output"]} != before or set(row["output"]) != set(before["output"]):
                raise ValueError(f"An improved answer changed fields outside output: {rid}")
        elif row != before:
            raise ValueError(f"A shared record changed: {rid}")
    tokenizer = AutoTokenizer.from_pretrained(args.model_dir, local_files_only=True, trust_remote_code=False)
    examples = {rid: encode_example(tokenizer, by_id[rid]) for rid in order}
    calibration = [examples[rid] for rid in manifest["calibration_record_ids"]]
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required")
    torch.cuda.set_device(0)
    report_file = args.output_dir / "run-report.json"
    report = read_json(report_file) if report_file.exists() else {
        "arm": args.arm, "training": {}, "evaluation": {},
        "train_sha256": digest(path), "validation_manifest_sha256": digest(out / "validation-manifest.json"),
        "configs": {**cfg, "epochs": 1, "generation": {**cfg["generation"], "max_new_tokens": 1536}},
        "sequence_lengths": length_stats(list(examples.values())), "truncated_record_ids": [],
        "expected_steps": math.ceil(len(order) / ACCUMULATION),
    }
    if (report["train_sha256"] != digest(path)
            or report["validation_manifest_sha256"] != digest(out / "validation-manifest.json")):
        raise ValueError("Pilot training inputs changed after the run")
    report[f"{args.stage}_command"] = subprocess.list2cmdline([sys.executable, *sys.orig_argv[1:]])
    if args.stage == "train":
        if report["training"].get("astra", {}).get("status") == "succeeded":
            raise ValueError("This arm has already trained successfully")
        train_method("astra", args, [[examples[rid] for rid in order]], calibration, report, report_file)
        return 0 if report["training"]["astra"]["status"] == "succeeded" else 1
    if report["training"]["astra"]["status"] != "succeeded":
        raise ValueError("Train this arm before evaluating it")
    validation = [encode_example(tokenizer, row) for row in read_rows(out / "validation.jsonl")]
    evaluate_method("astra", args, tokenizer, validation, report, report_file,
                    generation_parameters=report["configs"]["generation"])
    return 0 if report["evaluation"]["astra"]["status"] == "succeeded" else 1


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run-dir", type=Path, required=True)
    cli.add_argument("--stage", required=True, choices=("prepare", "rewrite", "train", "evaluate"))
    cli.add_argument("--arm", choices=("control", "improved"))
    cli.add_argument("--source-repo", type=Path)
    args = cli.parse_args()
    b = args.run_dir.resolve()
    base = b / "finetuning"
    out = base / "astra-design-v2-pilot"
    out.mkdir(exist_ok=True)
    train_path, historical = b / "dataset/train.jsonl", b / "dataset/test.jsonl"
    source = base / "astra-design-diagnostic"
    prior_path = base / "run-report.json"
    prior = read_json(prior_path)
    if digest(train_path) != prior["dataset"]["paths_and_sha256"]["train.jsonl"]["sha256"]:
        raise ValueError("Unexpected training dataset")
    train = read_rows(train_path)
    if args.stage == "prepare":
        prepare(out, train, read_rows(historical), [train_path, historical, prior_path, source / "report.md",
                                                   source / "supervision-audit.jsonl"])
        return 0
    manifest, original = take_partition(out, train)
    if args.stage == "rewrite":
        if args.source_repo is None:
            cli.error("--source-repo is required to verify the fixed Git evidence during rewrite")
        rewrite(out, manifest, args.source_repo)
        return 0
    if not args.arm:
        cli.error("--arm is required for train and evaluate")
    return run_arm(args, out, prior, manifest, original)


if __name__ == "__main__":
    raise SystemExit(main())
