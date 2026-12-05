"""Recheck published records, Git evidence and any train/test split."""

import argparse
import json
import subprocess
from collections import Counter
from pathlib import Path

from jsonschema import ValidationError

from source_analysis.git_source import repository_identity
from source_analysis.source_evidence import SourceEvidence

from .dataset_validation import validate_record, validate_release
from .run_output import read_jsonl
from .split_dataset import INPUTS, read_run, read_split


def checkout_evidence(repo, source):
    git = ["git", "--no-replace-objects", "-c", f"safe.directory={repo.as_posix()}", "-C", str(repo)]
    root = Path(subprocess.check_output(git + ["rev-parse", "--show-toplevel"]).decode("utf-8").strip())
    commit = source["commit_sha"]
    if repository_identity(git, root) != source["repo_url"]:
        raise ValueError("The verification checkout is not the release repository")
    subprocess.check_call(git + ["cat-file", "-e", f"{commit}^{{commit}}"])
    return SourceEvidence(git, source["repo_url"], commit=commit)


def read_rules(run_dir, generation, source):
    rule_file = json.loads((run_dir / generation["design_rules_file"]).read_text(encoding="utf-8"))
    if rule_file["schema_version"] != 1 or rule_file["source"] != source:
        raise ValueError("Design rules use a different repository or revision")
    return rule_file["rules"]


def verify_example(run_dir, repo, generation):
    source = {"repo_url": generation["repository"], "commit_sha": generation["commit"]}
    evidence = checkout_evidence(repo, source)
    requirement = generation["mode"] == "requirement_file"
    filename = "architecture-design.jsonl" if requirement else "question-answer.jsonl"
    rows = list(read_jsonl(run_dir / filename))
    if not rows or len(rows) != generation["totals"]["record_count"]:
        raise ValueError("Example records do not match generation totals")
    for row in rows:
        validate_record(row)
        if row["source"] != source:
            raise ValueError("Example record uses a different repository or revision")
        for excerpt in row["evidence"]:
            evidence.verify_excerpt(excerpt)
    checks = {}
    if requirement:
        request = json.loads((run_dir / generation["requirement_input"]).read_text(encoding="utf-8"))
        rules = read_rules(run_dir, generation, source)
        checks = validate_release({"business-qa.jsonl": [], filename: rows}, generation,
                                  [(None, None, rule) for rule in rules],
                                  languages=request["output_languages"])
    return {"source": source, "run": run_dir.name,
            "verification": {**checks, "schema_and_references": len(rows),
                             "fixed_commit_evidence_spans": sum(len(row["evidence"]) for row in rows)}}


def verify(run_dir, repo):
    generation = json.loads((run_dir / "generation-report.json").read_text(encoding="utf-8"))
    if generation.get("mode") in {"requirement_file", "question_file", "desktop_question"}:
        return verify_example(run_dir, repo, generation)
    rows, original_lines, groups, source, hashes = read_run(run_dir)
    if not rows:
        raise ValueError("The published batch is empty")
    rules = read_rules(run_dir, generation, source)
    datasets = {filename: [row for row in rows if row["task_type"] == task]
                for filename, task in INPUTS.items()}
    checks = validate_release(datasets, generation, [(None, None, rule) for rule in rules])

    evidence = checkout_evidence(repo, source)
    spans = 0
    for question in generation["selected"]:
        for location in question["evidence"]:
            evidence.verify_excerpt(location["evidence"])
            spans += 1
    for rule in rules:
        for excerpt in rule.get("evidence", ()):
            evidence.verify_excerpt(excerpt)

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
