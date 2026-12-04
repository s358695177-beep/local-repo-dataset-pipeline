"""Recheck a published auto-pilot batch and its existing split without regenerating it."""

import argparse
import json
import subprocess
from collections import Counter
from pathlib import Path

from jsonschema import ValidationError

from dataset_validation import validate_release
from generate_dataset import SourceEvidence
from release_layout import artifact_path
from scan_source import repository_identity
from split_dataset import INPUTS, read_run, read_split


def verify(run_dir, repo):
    rows, original_lines, groups, source, hashes = read_run(run_dir)
    if not rows:
        raise ValueError("The published batch is empty")
    generation = json.loads((run_dir / "generation-report.json").read_text(encoding="utf-8"))
    rule_file = json.loads((run_dir / generation["design_rules_file"]).read_text(encoding="utf-8"))
    if rule_file["schema_version"] != 1 or rule_file["source"] != source:
        raise ValueError("Design rules use a different repository or revision")
    datasets = {filename: [row for row in rows if row["task_type"] == task]
                for filename, task in INPUTS.items()}
    checks = validate_release(datasets, generation, [(None, None, rule) for rule in rule_file["rules"]])

    git = ["git", "--no-replace-objects", "-c", f"safe.directory={repo.as_posix()}", "-C", str(repo)]
    root = Path(subprocess.check_output(git + ["rev-parse", "--show-toplevel"]).decode("utf-8").strip())
    commit = source["commit_sha"]
    if repository_identity(git, root) != source["repo_url"]:
        raise ValueError("The verification checkout is not the release repository")
    subprocess.check_call(git + ["cat-file", "-e", f"{commit}^{{commit}}"])
    evidence = SourceEvidence(git, source["repo_url"], artifact_path(run_dir, "source-scan/source-index.jsonl"),
                              commit=commit)
    spans = 0
    for question in generation["selected"]:
        for location in question["evidence"]:
            expected = location["evidence"]
            actual = evidence.extract(expected["evidence_id"], expected["file_path"],
                                      expected["start_line"], expected["end_line"],
                                      location["fragment_ids"], location["provenance"])
            if actual != expected:
                raise ValueError(f"Exported evidence differs from Git: {question['question_id']}")
            spans += 1

    _, manifest = read_split(run_dir, rows, original_lines, source, hashes)

    return {
        "source": source, "run": run_dir.name, "input_sha256": hashes,
        "verification": {**checks, "schema_and_references": len(rows), "fixed_commit_evidence_spans": spans,
                         "source_groups": len(groups), "split_exact_source_lines": True,
                         "partition_disjoint_fields": ["group_id", "question_id", "record_id"]},
        "languages": dict(Counter(row["language"] for row in rows)),
        "tasks": {task: {"records": len(datasets[filename]),
                         "questions": len({row["question_id"] for row in datasets[filename]})}
                  for filename, task in INPUTS.items()},
        "splits": manifest["splits"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        report = verify(args.run_dir.resolve(strict=True), args.repo.resolve(strict=True))
        payload = json.dumps(report, ensure_ascii=True, indent=2) + "\n"
        if args.report:
            with args.report.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(payload)
        print(payload, end="")
    except (OSError, ValueError, KeyError, ValidationError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Release verification failed: {error}\n")


if __name__ == "__main__":
    main()
