import json
from collections import defaultdict
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

LANGUAGES = ("zh-CN", "en", "hi")

SCHEMA = json.loads((Path(__file__).resolve().parents[2] / "schemas" / "record.schema.json")
                    .read_text(encoding="utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA, format_checker=FormatChecker())

def validate_record(record, validator=VALIDATOR):
    validator.validate(record)
    evidence_ids = set()
    for evidence in record["evidence"]:
        evidence_id = evidence["evidence_id"]
        if evidence_id in evidence_ids:
            raise ValueError(f"Duplicate evidence ID: {evidence_id}")
        evidence_ids.add(evidence_id)

        path = evidence["file_path"]
        if "\\" in path or ":" in path or any(part in ("", ".", "..") for part in path.split("/")):
            raise ValueError(f"Expected a repository-relative path: {path}")
        span = evidence["end_line"] - evidence["start_line"] + 1
        if span < 1 or span != len(evidence["code"].splitlines()):
            raise ValueError(f"Invalid evidence line span: {evidence_id}")

    output = record["output"]
    if record["task_type"] == "business_qa":
        claims = output["facts"] + output.get("reasoning_trace", [])
    else:
        claims = output["current_facts"] + output["proposed_changes"] + output.get("design_trace", [])

    for claim in claims:
        missing = set(claim["evidence_ids"]) - evidence_ids
        if missing:
            raise ValueError(f"Unknown evidence reference: {', '.join(sorted(missing))}")


def validate_release(datasets, report, designs, *, languages=LANGUAGES):
    rules = {rule["rule_id"]: rule for _, _, rule in designs}
    manifest = {item["question_id"]: item for item in report["selected"]}
    if len(manifest) != len(report["selected"]):
        raise ValueError("Duplicate question identifier in the generation manifest")
    core_groups = defaultdict(set)
    for item in manifest.values():
        if item.get("core_rule"):
            core_groups[item["core_rule"]].add(item["group_id"])
    if any(len(groups) != 1 for groups in core_groups.values()):
        raise ValueError("A verified core source rule spans multiple source groups")
    question_ids, record_ids = set(), set()
    for filename, task in (("business-qa.jsonl", "business_qa"), ("architecture-design.jsonl", "architecture_design")):
        triplets = defaultdict(list)
        for row in datasets[filename]:
            if row["record_id"] in record_ids or row["task_type"] != task:
                raise ValueError(f"Duplicate record or wrong task in {filename}: {row['record_id']}")
            record_ids.add(row["record_id"])
            triplets[row["question_id"]].append(row)
        if len(triplets) != report["counts"][task]["passed"] or question_ids.intersection(triplets):
            raise ValueError(f"Question count or task identity mismatch in {filename}")
        question_ids.update(triplets)
        for question_id, rows in triplets.items():
            selected = manifest[question_id]
            evidence = [item["evidence"] for item in selected["evidence"]]
            records = {row["language"]: row["record_id"] for row in rows}
            if len(rows) != len(languages) or set(records) != set(languages) or records != selected["record_ids"]:
                raise ValueError(f"Invalid language record set for {question_id}")
            if any(row["group_id"] != selected["group_id"] or row["evidence"] != evidence
                   or row["source"] != {"repo_url": report["repository"], "commit_sha": report["commit"]}
                   for row in rows):
                raise ValueError(f"Source grouping or evidence mismatch for {question_id}")
            if task == "architecture_design":
                rule = rules[selected["design_rule_id"]]
                if (rule["evidence"] != evidence
                        or any(row["input"] != rule["requirement"][row["language"]] for row in rows)):
                    raise ValueError(f"Design rule mismatch for {question_id}")
    if question_ids != manifest.keys() or len(record_ids) != report["totals"]["record_count"]:
        raise ValueError("Exported records do not match generation totals")
    key = "triplets" if len(languages) == 3 else "question_language_sets"
    return {key: len(question_ids), "design_rule_links": report["counts"]["architecture_design"]["passed"]}
