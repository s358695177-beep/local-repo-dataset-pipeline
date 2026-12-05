"""Apply the reviewed data corrections to a separate, source-verified batch."""

import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from shutil import copyfile

from qa_generation.automatic_question_generation import gather
from qa_generation.compose_automatic_qa import claim, reviewed_design, workflow_qa
from source_analysis.source_evidence import SourceEvidence

from .dataset_validation import LANGUAGES, validate_record
from .release_layout import artifact_path, batch_id
from .run_output import OUTPUT_ROOT, create_run_directory, publish, read_jsonl
from .split_dataset import INPUTS, split_dataset
from .verify_release import verify


COMPATIBILITY = (
    "关闭新行为时，响应状态、媒体类型、响应体及业务副作用与固定提交相同。原权限、校验和失败语义继续适用。",
    "With the new behavior off, status, media type, body and business side effects match the fixed revision. Existing authorization, validation and failure semantics remain.",
    "नया व्यवहार बंद होने पर स्टेटस, मीडिया प्रकार, उत्तर और व्यावसायिक प्रभाव स्थिर कमिट जैसे हों। मौजूदा अनुमति, जाँच और त्रुटि नियम बने रहें।",
)


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, payload):
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")


def hashes(directory):
    result = {}
    for path in sorted(directory.rglob("*")):
        if path.is_file():
            with path.open("rb") as stream:
                result[path.relative_to(directory).as_posix()] = hashlib.file_digest(stream, "sha256").hexdigest()
    return result


def localized(values):
    return dict(zip(LANGUAGES, values, strict=True))


def plan_for(case, profiles, rows):
    spec = profiles[case["profile"]] if "profile" in case else case
    detail = case.get("detail", ("",) * 3)
    fixture = case.get("fixture", ("",) * 3)
    by_language = []
    for index, language in enumerate(LANGUAGES):
        arguments = {"entry": case["entry"], "detail": detail[index], "fixture": fixture[index]}
        by_language.append({field: spec[field][index].format(**arguments)
                            for field in ("change", "scenario", "expected")})
        if "addendum" in case:
            by_language[-1]["change"] += " " + case["addendum"][index]
    fields = {field: localized(row[field] for row in by_language)
              for field in ("change", "scenario", "expected")}
    checks = [{"scenario": fields["scenario"], "expected": fields["expected"]}]
    checks.extend({key: localized(values) for key, values in check.items()}
                  for check in case.get("additional_checks", []))
    return {"requirement": {row["language"]: row["input"] for row in rows},
            "change": fields["change"], "compatibility": localized(COMPATIBILITY), "checks": checks}


def check_literals(versions):
    """Check symbols and API literals in each translated decision or case."""
    tokens = [set(re.findall(r"`([^`]+)`", versions[language])) for language in LANGUAGES]
    if not tokens[0] == tokens[1] == tokens[2]:
        raise ValueError(f"Translated contract literals disagree: {tokens}")
    if any(not versions[language].strip() for language in LANGUAGES):
        raise ValueError("Empty translation in reviewed contract")


def revise_business(rows, selection, topics, prompt_terms):
    anchor = next(item["evidence"] for item in selection["evidence"]
                  if item["evidence"]["evidence_id"] == "rule")
    key = (selection["entry"], anchor["file_path"], anchor["start_line"])
    matches = [topic for topic in topics[key] if topic.call and
               topic.call["source"]["line"] == anchor["start_line"]]
    if len(matches) != 1:
        raise ValueError(f"Expected one source-linked operation for {key}, found {len(matches)}")
    for row in rows:
        row["input"], _ = workflow_qa(matches[0], row["language"])
        if f"`{selection['entry']}`" not in row["input"]:
            raise ValueError("Rebuilt prompt lost its entry")
        if prompt_terms and prompt_terms[row["language"]] not in row["input"]:
            raise ValueError(f"Rebuilt prompt lost the business object for {row['record_id']}")


def revise_design(rows, selection, case, profiles, rule, source):
    plan = plan_for(case, profiles, rows)
    check_literals(plan["change"])
    for check in plan["checks"]:
        for field in ("scenario", "expected"):
            check_literals(check[field])

    anchors = []
    for number, anchor in enumerate(case.get("anchors", []), 1):
        key = f"review-{number}"
        path, start, end = anchor["path"], anchor["start"], anchor["end"]
        source.extract(key, path, start, end,
                       "fixed_commit_review_anchor", (anchor["marker"],))
        anchors.append((key, localized(anchor["observation"])))
        selection["evidence"].append(source.locations[key])

    rule["evidence"] = [item["evidence"] for item in selection["evidence"]]
    rule["requirement"] = plan["requirement"]
    ids = [item["evidence_id"] for item in rule["evidence"]]
    for row in rows:
        language = row["language"]
        previous = row["output"]
        for key, observations in anchors:
            previous["current_facts"].append(claim(observations[language], key))
        row["evidence"] = rule["evidence"]
        row["input"], row["output"] = reviewed_design(selection["entry"], language, previous, plan, ids)
    return plan


def check_split(baseline, output):
    for side in ("train", "test"):
        name = f"dataset/{side}.jsonl"
        original = {row["record_id"]: row["group_id"] for row in read_jsonl(baseline / name)}
        revised = {row["record_id"]: row["group_id"] for row in read_jsonl(output / name)}
        if original != revised:
            raise ValueError(f"Split membership changed: {side}")


def compare_records(datasets, baseline, cases):
    """Verify that only reviewed fields changed and account for all archived questions."""
    differences = {}
    for filename in datasets:
        original = {row["record_id"]: row for row in read_jsonl(baseline / filename)}
        revised = datasets[filename]
        if set(original) != {row["record_id"] for row in revised}:
            raise ValueError(f"Record identities changed in {filename}")
        for row in revised:
            prior = original[row["record_id"]]
            qid = row["question_id"]
            updated = {key for key in row.keys() | prior.keys() if row.get(key) != prior.get(key)}
            if qid in cases["business"]:
                allowed = {"input"}
                required = allowed
            elif qid in cases["design"]:
                allowed = {"input", "output", "evidence"}
                required = {"output"}
            else:
                allowed = required = set()
            if not required <= updated <= allowed:
                raise ValueError(f"Unexpected fields changed for {row['record_id']}: {sorted(updated)}")
            differences.setdefault(qid, set()).update(updated)
    return differences


def revise(baseline, repo, cases_path, *, output_root=OUTPUT_ROOT):
    cases = load_json(cases_path)
    historical_batch = batch_id(baseline)
    if cases["baseline"] != historical_batch:
        raise ValueError("Review cases are for a different baseline")
    original_hashes = hashes(baseline)
    baseline_verification = verify(baseline, repo)
    output_root = output_root.resolve()
    if output_root.is_relative_to(baseline) or output_root.is_relative_to(repo):
        raise ValueError("Revision output must be outside the source repository and baseline")
    output = create_run_directory(output_root)
    print(f"Run directory: {output}", flush=True)

    try:
        return revise_run(baseline, repo, cases, baseline_verification, original_hashes, output, historical_batch)
    except (OSError, ValueError, KeyError) as error:
        write_json(output / "revision-failure.json", {"status": "failed", "reason": str(error)})
        raise


def revise_run(baseline, repo, cases, baseline_verification, original_hashes, output, historical_batch):
    report = load_json(baseline / "generation-report.json")
    if report["commit"] != cases["commit"]:
        raise ValueError("Review cases are for a different Git commit")
    for name in ("flow-discovery/flow-discovery.json", "flow-discovery/flow-discovery-report.json"):
        artifact = artifact_path(baseline, name)
        if artifact.is_file():
            destination = output / name
            destination.parent.mkdir(exist_ok=True)
            copyfile(artifact, destination)
    git = ["git", "--no-replace-objects", "-c", f"safe.directory={repo.as_posix()}", "-C", str(repo)]
    graph = load_json(output / "flow-discovery/flow-discovery.json")
    if (graph["commit"], graph["repository"]) != (report["commit"], report["repository"]):
        raise ValueError("Flow graph does not match the revision source")
    source = SourceEvidence(git, report["repository"], commit=report["commit"])
    topics = defaultdict(list)
    for topic, line in gather(graph, source)[0]:
        topics[(topic.label, topic.method["source"]["path"], line)].append(topic)
    datasets = {}
    by_question = defaultdict(list)
    for filename in INPUTS:
        datasets[filename] = list(read_jsonl(baseline / filename))
        for row in datasets[filename]:
            by_question[row["question_id"]].append(row)
    selected = {item["question_id"]: item for item in report["selected"]}
    rules_path = report["design_rules_file"]
    rules_file = load_json(baseline / rules_path)
    rules = {rule["rule_id"]: rule for rule in rules_file["rules"]}
    fixes = []
    with (output / "revision-progress.jsonl").open("x", encoding="utf-8", newline="\n") as log:
        for category, task in (("business", "business_qa"), ("design", "architecture_design")):
            for qid, case in cases[category].items():
                item, rows = selected[qid], by_question[qid]
                if (item["entry"], item["task_type"]) != (case["entry"], task):
                    raise ValueError(f"Review case does not match archived question: {qid}")
                before = {row["language"]: row["input"] for row in rows}
                fix = {"question_id": qid, "entry": item["entry"], "task_type": task,
                       "original_review": case["issue"], "record_ids": item["record_ids"]}
                if category == "business":
                    revise_business(rows, item, topics, localized(case["prompt_terms"]) if "prompt_terms" in case else None)
                    changes = {row["language"]: row["input"] for row in rows}
                    if any(before[language] == changes[language] for language in LANGUAGES):
                        raise ValueError(f"One or more business prompts were not corrected: {qid}")
                    fix["before"] = before
                    fix["changes"] = changes
                else:
                    fix["changes"] = revise_design(rows, item, case, cases["profiles"],
                                                   rules[item["design_rule_id"]], source)
                for row in rows:
                    validate_record(row)
                for location in item["evidence"]:
                    source.verify_excerpt(location["evidence"])
                fix["source"] = [{key: location["evidence"][key] for key in
                                  ("evidence_id", "file_path", "start_line", "end_line")}
                                 for location in item["evidence"]]
                fix["checks_passed"] = ["schema", "citation_references", "fixed_commit_excerpt",
                                        "shared_contract" if category == "design" else "original_core_call"]
                if case.get("pending"):
                    fix["static_review"] = "pending"
                    fix["pending"] = case["pending"]
                else:
                    fix["static_review"] = "resolved"
                log.write(json.dumps(fix, ensure_ascii=False) + "\n")
                log.flush()
                os.fsync(log.fileno())
                fixes.append(fix)
            print(f"Checked and checkpointed {len(cases[category])} {category} questions", flush=True)

    report.update(mode="quality_revision", status="revised", output=str(output),
                  revision_of=historical_batch, model_called=False)
    differences = compare_records(datasets, baseline, cases)
    write_json(output / rules_path, rules_file)
    publish(output, datasets, report)
    manifest = split_dataset(output, seed=load_json(baseline / "dataset/split-manifest.json")["seed"])
    report["dataset_split"] = {"manifest": "dataset/split-manifest.json", "seed": manifest["seed"],
                               **{side: {field: stats[field] for field in ("questions", "records")}
                                  for side, stats in manifest["splits"].items()}}
    publish(output, {}, report)
    check_split(baseline, output)
    verification = verify(output, repo)
    if hashes(baseline) != original_hashes:
        raise ValueError("Files in the formal batch changed during revision")
    write_json(output / "delivery-verification.json", verification)
    pending = [fix["question_id"] for fix in fixes if fix["static_review"] == "pending"]
    targeted = {fix["question_id"]: fix["static_review"] for fix in fixes}
    original_notes = cases.get("carried_forward_business_review", {})
    with (output / "revision-full-review.jsonl").open("x", encoding="utf-8", newline="\n") as log:
        for qid, item in selected.items():
            log.write(json.dumps({
                "question_id": qid, "entry": item["entry"], "task_type": item["task_type"],
                "static_review": targeted.get(qid, "carried_forward_unchanged"),
                "changed_fields": sorted(differences[qid]), "record_ids": item["record_ids"],
                "source_positions": [{key: location["evidence"][key] for key in
                                      ("file_path", "start_line", "end_line")}
                                     for location in item["evidence"]],
                "archived_scope_note": original_notes.get(qid),
                "git_excerpt_verification": "passed", "trilingual_evidence_and_split": "passed",
            }, ensure_ascii=False) + "\n")
    total_questions = verification["verification"]["triplets"]
    write_json(output / "revision-report.json", {
        "baseline": historical_batch, "commit": cases["commit"], "release_questions_reverified": total_questions,
        "targeted_questions": len(fixes), "resolved": len(fixes) - len(pending),
        "static_review_pending": pending, "retained_questions": total_questions - len(fixes),
        "archived_business_scope_notes_carried_forward": len(original_notes),
        "post_implementation_tests_executed": 0, "formal_files_unchanged": len(original_hashes),
        "formal_evidence_spans": baseline_verification["verification"]["fixed_commit_evidence_spans"],
        "same_split_membership": True, "verification": verification,
        "question_log": "revision-progress.jsonl", "all_questions": "revision-full-review.jsonl",
        "command": [sys.executable, *sys.orig_argv[1:]],
    })
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--review-cases", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, default=OUTPUT_ROOT)
    args = parser.parse_args()
    output = revise(args.run_dir.resolve(strict=True), args.repo.resolve(strict=True),
                    args.review_cases.resolve(strict=True), output_root=args.output_root)
    print(f"Revision report: {output / 'revision-report.json'}")


if __name__ == "__main__":
    main()
