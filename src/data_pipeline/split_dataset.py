"""Split a validated run into train and test JSONL by source group."""

import argparse
import hashlib
import io
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from jsonschema import ValidationError

from .dataset_validation import LANGUAGES, validate_record
from .release_layout import batch_id


INPUTS = {"business-qa.jsonl": "business_qa", "architecture-design.jsonl": "architecture_design"}
SEED = 20261202
TEST_DENOMINATOR = 5
SIDES = ("train", "test")
ALPACA_FILES = {"train_alpaca.jsonl", "test_alpaca.jsonl", "dataset_info.json"}


def read_run(run_dir):
    rows, lines, questions, source = [], {}, {}, None
    languages = defaultdict(set)
    hashes = {}
    for filename, task in INPUTS.items():
        data = (run_dir / filename).read_bytes()
        hashes[filename] = hashlib.sha256(data).hexdigest()
        for number, line in enumerate(io.BytesIO(data), 1):
            try:
                row = json.loads(line.decode("utf-8"))
                validate_record(row)
                question_id = row["question_id"]
                record_id = row["record_id"]
                if record_id in lines or row["task_type"] != task:
                    raise ValueError("duplicate record ID or wrong task")
                if source is None:
                    source = row["source"]
                if row["source"] != source:
                    raise ValueError("records in the run must share a repository and commit")
                first = questions.setdefault(question_id, row)
                if any(row[field] != first[field] for field in ("group_id", "task_type", "evidence", "workflow_id")):
                    raise ValueError(f"question {question_id} has inconsistent group, task, workflow, or evidence")
                if row["language"] in languages[question_id]:
                    raise ValueError(f"duplicate language for question {question_id}")
            except (KeyError, ValueError, ValidationError) as error:
                raise ValueError(f"{filename}:{number}: {error}") from error
            languages[question_id].add(row["language"])
            rows.append(row)
            lines[record_id] = line if line.endswith(b"\n") else line + b"\n"

    for question_id, present in languages.items():
        if present != set(LANGUAGES):
            raise ValueError(f"Question {question_id} does not have all three languages")
    groups = defaultdict(Counter)
    for row in questions.values():
        groups[row["group_id"]][row["task_type"]] += 1
    return rows, lines, groups, source, hashes


def select_test_groups(groups, seed):
    if len(groups) < 2:
        raise ValueError(f"Cannot make two nonempty splits from {len(groups)} source groups")

    tasks = tuple(INPUTS.values())
    totals = tuple(sum(counts[task] for counts in groups.values()) for task in tasks)
    group_order = sorted(groups)
    random.Random(seed).shuffle(group_order)

    # Track each feasible pair of question counts with a predecessor for reconstruction.
    # The shuffled order selects the first representative for equivalent count pairs.
    states = {(0, 0): None}
    for group_id in group_order:
        qa, design = (groups[group_id][task] for task in tasks)
        for previous in tuple(states):
            counts = (previous[0] + qa, previous[1] + design)
            states.setdefault(counts, (previous, group_id))

    def distance(counts):
        deviations = [TEST_DENOMINATOR * actual - total for actual, total in zip(counts, totals)]
        return abs(sum(deviations)), sum(map(abs, deviations))

    best = min((counts for counts in states if counts not in ((0, 0), totals)), key=distance)
    selected = set()
    while states[best] is not None:
        best, group_id = states[best]
        selected.add(group_id)
    return selected


def validate_partition(rows, splits):
    for field in ("group_id", "question_id", "record_id"):
        train, test = ({row[field] for row in splits[side]} for side in ("train", "test"))
        if not train or not test or train & test or train | test != {row[field] for row in rows}:
            raise ValueError(f"Invalid train/test partition of {field}")
    expected = {row["record_id"]: row for row in rows}
    actual = [row for part in splits.values() for row in part]
    if len(actual) != len(rows) or {row["record_id"]: row for row in actual} != expected:
        raise ValueError("Splits do not preserve all input records exactly once")


def summarize(rows, total_questions):
    result = {"questions": len({row["question_id"] for row in rows}), "records": len(rows),
              "group_ids": sorted({row["group_id"] for row in rows}),
              "by_language": {lang: sum(row["language"] == lang for row in rows) for lang in LANGUAGES},
              "by_task_type": {}}
    result["ratio"] = result["questions"] / total_questions
    for task in INPUTS.values():
        task_rows = [row for row in rows if row["task_type"] == task]
        result["by_task_type"][task] = {
            "questions": len({row["question_id"] for row in task_rows}), "records": len(task_rows),
            "by_language": {lang: sum(row["language"] == lang for row in task_rows) for lang in LANGUAGES},
        }
    return result


def read_split(run_dir, rows, original_lines, source, hashes):
    directory = run_dir / "dataset"
    manifest = json.loads((directory / "split-manifest.json").read_text(encoding="utf-8"))
    if (manifest["input_sha256"] != hashes or manifest["source"] != source
            or manifest["source_batch"] != batch_id(run_dir)):
        raise ValueError("Split manifest does not describe this release")
    split_bytes = {side: (directory / f"{side}.jsonl").read_bytes() for side in SIDES}
    splits = {side: [json.loads(line) for line in io.BytesIO(data)] for side, data in split_bytes.items()}
    validate_partition(rows, splits)
    total = len({row["question_id"] for row in rows})
    for side, part in splits.items():
        if summarize(part, total) != manifest["splits"][side]:
            raise ValueError(f"Split manifest statistics differ for {side}")
        if split_bytes[side] != b"".join(original_lines[row["record_id"]] for row in part):
            raise ValueError(f"Source JSONL lines were changed in {side}")
    return splits, manifest


def write_alpaca(directory, splits, source):
    registry = {}
    repo_name = source["repo_url"].rstrip("/").split("/")[-1].removesuffix(".git")
    dataset_name = re.sub(r"[^a-z0-9]+", "_", repo_name.lower()).strip("_") or "repository"
    for side in SIDES:
        filename = f"{side}_alpaca.jsonl"
        with (directory / filename).open("w", encoding="utf-8", newline="\n") as stream:
            for row in splits[side]:
                record = {
                    "instruction": row["input"],
                    "input": json.dumps(row["evidence"], ensure_ascii=False),
                    "output": json.dumps(row["output"], ensure_ascii=False),
                }
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")
        registry[f"{dataset_name}_{side}"] = {
            "file_name": filename,
            "formatting": "alpaca",
            "columns": {"prompt": "instruction", "query": "input", "response": "output"},
        }
    (directory / "dataset_info.json").write_text(
        json.dumps(registry, indent=2) + "\n", encoding="utf-8", newline="\n")


def export_alpaca(run_dir):
    rows, lines, _, source, hashes = read_run(run_dir)
    splits, _ = read_split(run_dir, rows, lines, source, hashes)
    directory = run_dir / "dataset"
    with TemporaryDirectory(dir=directory, prefix=".alpaca-") as temp:
        staging = Path(temp)
        write_alpaca(staging, splits, source)
        for filename in sorted(ALPACA_FILES - {"dataset_info.json"}) + ["dataset_info.json"]:
            (staging / filename).replace(directory / filename)
    return {side: len(part) for side, part in splits.items()}


def publish_split(run_dir, splits, lines, manifest):
    output = run_dir / "dataset"
    filenames = {"train.jsonl", "test.jsonl", "split-manifest.json"} | ALPACA_FILES
    with TemporaryDirectory(dir=run_dir, prefix=".split-") as temp:
        staging = Path(temp) / "next"
        staging.mkdir()
        for side, rows in splits.items():
            with (staging / f"{side}.jsonl").open("wb") as stream:
                for row in rows:
                    stream.write(lines[row["record_id"]])
        (staging / "split-manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        write_alpaca(staging, splits, manifest["source"])

        previous = Path(temp) / "previous"
        if output.exists():
            existing = {path.name for path in output.iterdir() if path.is_file() and not path.is_symlink()}
            if {path.name for path in output.iterdir()} - (existing & filenames):
                raise ValueError(f"Cannot replace {output} because it contains files outside the split")
            if filenames == existing and all((output / name).read_bytes() == (staging / name).read_bytes()
                                             for name in filenames):
                return
            output.rename(previous)
        try:
            staging.rename(output)
        except OSError:
            if previous.exists() and not output.exists():
                previous.rename(output)
            raise


def split_dataset(run_dir, *, seed=SEED):
    run_dir = Path(run_dir).resolve(strict=True)
    rows, lines, groups, source, hashes = read_run(run_dir)
    test_groups = select_test_groups(groups, seed)
    splits = {"train": [], "test": []}
    for row in rows:
        splits["test" if row["group_id"] in test_groups else "train"].append(row)
    validate_partition(rows, splits)

    ratios = {"train": 1 - 1 / TEST_DENOMINATOR, "test": 1 / TEST_DENOMINATOR}
    total_questions = len({row["question_id"] for row in rows})
    totals_by_task = {task: sum(counts[task] for counts in groups.values()) for task in INPUTS.values()}
    manifest = {
        "source_batch": batch_id(run_dir), "source": source,
        "input_sha256": hashes, "seed": seed, "ratio_basis": "independent_questions",
        "target_ratio": ratios,
        "target_questions": {side: {"total": total_questions * ratio,
                                    "by_task_type": {task: count * ratio for task, count in totals_by_task.items()}}
                             for side, ratio in ratios.items()},
        "splits": {side: summarize(part, total_questions) for side, part in splits.items()},
    }
    publish_split(run_dir, splits, lines, manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--seed", type=int, default=SEED, help=f"Random seed (default {SEED})")
    parser.add_argument("--export-alpaca-only", action="store_true",
                        help="Validate the existing split and export it without changing the original JSONL")
    args = parser.parse_args()
    try:
        if args.export_alpaca_only:
            for side, count in export_alpaca(args.run_dir.resolve(strict=True)).items():
                print(f"{side}_alpaca.jsonl: {count} records")
            return
        manifest = split_dataset(args.run_dir, seed=args.seed)
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"Dataset split or export failed for {args.run_dir}: {error}\n")
    for side, stats in manifest["splits"].items():
        print(f"{side}: {stats['questions']} questions, {stats['records']} records")


if __name__ == "__main__":
    main()
