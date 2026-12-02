"""Identical offline generation, deterministic checks and human-review export."""

import csv
import hashlib
import json
import re
from collections import Counter

from smoke_test import torch, write_json
from transformers import GenerationConfig


QUALITY_FIELDS = {
    "business_qa": ("key_conclusion", "source_grounding"),
    "architecture_design": ("current_vs_proposed", "tradeoff_quality", "testable_acceptance"),
}
STRUCTURE = {
    "business_qa": ("answer", "facts", "reasoning_trace"),
    "architecture_design": ("summary", "current_facts", "proposed_changes", "constraints",
                            "acceptance_checks", "design_trace"),
}


def parse_answer(text):
    fence = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL | re.IGNORECASE)
    try:
        value = json.loads(fence[1] if fence else text)
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


def populated(value):
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, list):
        return any(populated(item) for item in value)
    if isinstance(value, dict):
        return any(populated(item) for item in value.values())
    return False


def walk_evidence_ids(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "evidence_ids":
                if isinstance(child, list) and child and all(isinstance(item, str) for item in child):
                    yield from child
                else:
                    yield "<malformed evidence_ids>"
            else:
                yield from walk_evidence_ids(child)
    if isinstance(value, list):
        for item in value:
            yield from walk_evidence_ids(item)


def anchor_check(reference, generated):
    fragments = re.findall(r"`([^`\r\n]+)`|\b(HTTP\s+[1-5]\d{2})\b", reference)
    candidates = sorted({" ".join((code or status).split()) for code, status in fragments})
    normalized_answer = " ".join(generated.split())
    found = [item for item in candidates if re.search(
        r"(?<![\w$])" + re.escape(item) + r"(?![\w$])", normalized_answer, flags=re.ASCII)]
    return {"expected": candidates, "matched": found, "all_matched": len(found) == len(candidates) if candidates else None}


def automatic_checks(record, answer):
    task = record["task_type"]
    reference = record["output"]
    parsed = parse_answer(answer)
    fields = {key: populated((parsed or {}).get(key)) for key in STRUCTURE[task]}
    cited = set(walk_evidence_ids(parsed))
    available = {item["evidence_id"] for item in record["evidence"]}
    locations = []
    for item in record["evidence"]:
        path = item["file_path"]
        pattern = re.escape(path.rsplit("/", 1)[-1]) + r"[:#]\s*[Ll]?(\d+)\b"
        if any(item["start_line"] <= int(value) <= item["end_line"] for value in re.findall(pattern, answer)):
            locations.append(item["evidence_id"])
    checks = {
        "nonempty": bool(answer),
        "parseable_json_object": parsed is not None,
        "populated_reference_fields": fields,
        "all_reference_fields_populated": all(fields.values()),
        "matched_evidence_ids": sorted(cited & available),
        "unknown_evidence_ids": sorted(cited - available),
        "has_valid_evidence_id_references": bool(cited) and cited <= available,
        "matched_file_line_evidence_ids": sorted(set(locations)),
    }
    if task == "business_qa":
        checks["reference_answer_literal_overlap"] = anchor_check(reference["answer"], answer)
    else:
        current = " ".join(item["statement"] for item in reference["current_facts"])
        checks["reference_current_fact_literal_overlap"] = anchor_check(current, answer)
        cases = (parsed or {}).get("acceptance_checks")
        checks["has_structured_acceptance_case"] = isinstance(cases, list) and any(
            isinstance(item, dict) and all(isinstance(item.get(key), str) and item[key].strip()
                                           for key in ("scenario", "expected")) for item in cases)
    return checks


def make_generation_config(model, tokenizer, parameters):
    eos = model.generation_config.eos_token_id
    eos_ids = {eos} if isinstance(eos, int) else set(eos)
    pad = tokenizer.pad_token_id
    config = GenerationConfig(**parameters, eos_token_id=eos, pad_token_id=pad)
    return config, eos_ids, pad


def generate_continuations(model, prompt_ids, pad, config, **options):
    width = max(map(len, prompt_ids))
    input_ids, attention_mask = [], []
    for ids in prompt_ids:
        padding = width - len(ids)
        input_ids.append([pad] * padding + ids)
        attention_mask.append([0] * padding + [1] * len(ids))
    with torch.inference_mode():
        return model.generate(
            input_ids=torch.tensor(input_ids, device="cuda"),
            attention_mask=torch.tensor(attention_mask, device="cuda"),
            generation_config=config, **options,
        )[:, width:].tolist()


def trim_continuation(tokens, eos_ids):
    for index, token in enumerate(tokens):
        if token in eos_ids:
            return tokens[:index + 1], True
    return tokens, False


def decode_continuation(tokenizer, tokens):
    return tokenizer.decode(tokens, skip_special_tokens=True).strip()


def generate_test_answers(model, tokenizer, examples, parameters, batch_size, path, result):
    config, eos_ids, pad = make_generation_config(model, tokenizer, parameters)
    result["decode"] = {**parameters, "eos_token_ids": sorted(eos_ids), "pad_token_id": pad,
                        "padding_side": "left", "batch_size": batch_size}
    rows = []
    with path.open("w", encoding="utf-8", newline="\n") as output:
        for start in range(0, len(examples), batch_size):
            group = examples[start:start + batch_size]
            generated = generate_continuations(model, [example.prompt_ids for example in group], pad, config)
            for example, continuation in zip(group, generated, strict=True):
                tokens, stopped_on_eos = trim_continuation(continuation, eos_ids)
                generated_count = len(tokens)
                answer = decode_continuation(tokenizer, tokens)
                record = example.record
                row = {key: record[key] for key in ("record_id", "question_id", "group_id", "language", "task_type")}
                row.update(prompt_tokens=len(example.prompt_ids),
                           prompt_sha256=hashlib.sha256(example.prompt.encode("utf-8")).hexdigest(),
                           generated_answer=answer, generated_tokens=generated_count,
                           hit_token_limit=generated_count == parameters["max_new_tokens"],
                           stopped_on_eos=stopped_on_eos,
                           automatic_checks=automatic_checks(record, answer),
                           human_scoring_status="pending")
                output.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
                rows.append(row)
            output.flush()
            result["records_generated"] = len(rows)
            print(f"{result['method']}: evaluated {len(rows)}/{len(examples)}", flush=True)
    return rows


def score_counts(rows):
    checks = [row["automatic_checks"] for row in rows]
    business = [item["reference_answer_literal_overlap"] for item in checks if "reference_answer_literal_overlap" in item]
    architecture = [item["reference_current_fact_literal_overlap"] for item in checks
                    if "reference_current_fact_literal_overlap" in item]
    return {
        "records": len(rows), "generated_tokens": sum(row["generated_tokens"] for row in rows),
        "hit_token_limit": sum(row["hit_token_limit"] for row in rows),
        "hit_token_limit_without_eos": sum(row["hit_token_limit"] and not row["stopped_on_eos"] for row in rows),
        "stopped_on_eos": sum(row["stopped_on_eos"] for row in rows),
        "nonempty": sum(item["nonempty"] for item in checks),
        "parseable_json_objects": sum(item["parseable_json_object"] for item in checks),
        "all_reference_fields_populated": sum(item["all_reference_fields_populated"] for item in checks),
        "valid_evidence_id_references": sum(item["has_valid_evidence_id_references"] for item in checks),
        "at_least_one_matching_file_line": sum(bool(item["matched_file_line_evidence_ids"]) for item in checks),
        "reference_field_populated_counts": dict(Counter(key for item in checks
                                                     for key, present in item["populated_reference_fields"].items() if present)),
        "business_answer_literals_all_matched": sum(item["all_matched"] is True for item in business),
        "business_answer_literals_applicable": sum(item["all_matched"] is not None for item in business),
        "design_current_fact_literals_all_matched": sum(item["all_matched"] is True for item in architecture),
        "design_current_fact_literals_applicable": sum(item["all_matched"] is not None for item in architecture),
        "design_has_structured_acceptance_case": sum(item.get("has_structured_acceptance_case", False) for item in checks),
        "human_pending": len(rows),
    }


def summarize(rows):
    langs = sorted({row["language"] for row in rows})
    tasks = sorted({row["task_type"] for row in rows})
    return {
        "overall": score_counts(rows),
        "by_language": {lang: score_counts([row for row in rows if row["language"] == lang]) for lang in langs},
        "by_task_type": {task: score_counts([row for row in rows if row["task_type"] == task]) for task in tasks},
        "by_language_and_task_type": {
            lang: {task: score_counts([row for row in rows if row["language"] == lang and row["task_type"] == task])
                   for task in tasks} for lang in langs},
    }


def write_review(output_dir, examples, evaluation):
    path = output_dir / "human-review.csv"
    rubric_path = output_dir / "scoring-rubric.json"
    records = {item.record["record_id"]: item.record for item in examples}
    fields = ["model", "record_id", "question_id", "language", "task_type", "automatic_status", "human_status",
              "applicable_human_scores", "hit_token_limit", "question", "evidence", "reference",
              "generated_answer", "automatic_checks"]
    quality_fields = [field for group in QUALITY_FIELDS.values() for field in group]
    count = 0
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fields + quality_fields + ["reviewer_notes"])
        writer.writeheader()
        for method, result in evaluation.items():
            if result["status"] != "succeeded":
                continue
            answers = [json.loads(line) for line in open(result["answers_path"], encoding="utf-8")]
            if [item["record_id"] for item in answers] != list(records):
                raise RuntimeError(f"Evaluation record coverage or order differs for {method}")
            for item in answers:
                row = records[item["record_id"]]
                writer.writerow({
                    **{key: item[key] for key in ("record_id", "question_id", "language", "task_type",
                                                  "hit_token_limit", "generated_answer")},
                    "model": method, "automatic_status": "complete", "human_status": "pending",
                    "applicable_human_scores": ",".join(QUALITY_FIELDS[item["task_type"]]),
                    "question": row["input"], "evidence": json.dumps(row["evidence"], ensure_ascii=False),
                    "reference": json.dumps(row["output"], ensure_ascii=False),
                    "automatic_checks": json.dumps(item["automatic_checks"], ensure_ascii=False),
                })
                count += 1
    rubric = {
        "automatic_status": "complete for generated rows",
        "automatic_scope": [
            "Batched greedy generation, EOS and 768-token cap accounting.",
            "Whole-output JSON object recognition (plain or one markdown JSON fence); populated fields only.",
            "Case-sensitive exact code literals or HTTP status phrases from business answers and design current facts; whitespace normalized. A lexical match can occur without the finding being correct.",
            "Evidence IDs must appear in structured evidence_ids arrays and refer to IDs in the prompt. Explicit basename:line citations match only lines in the supplied excerpts.",
            "A structured design acceptance case has both nonempty scenario and expected fields. Feasibility remains for human review.",
        ],
        "human_status": "pending",
        "human_scale": {"0": "错误、缺失或与源码冲突", "1": "部分正确，关键条件或依据有遗漏",
                        "2": "正确且覆盖关键条件", "blank": "未评分或不适用，以 applicable_human_scores 为准"},
        "human_dimensions": {
            "key_conclusion": "业务题，核对真实操作、输入、分支与结果。",
            "source_grounding": "业务题，按证据核对调用、路径、行号和结论，区分推测。",
            "current_vs_proposed": "设计题，核查源码现状，区分现有行为与新增行为。",
            "tradeoff_quality": "设计题，核查方案能否实现，是否说明代价、约束和改动落点。",
            "testable_acceptance": "设计题，核查每项验收的触发条件和可观察结果。",
        },
    }
    write_json(rubric_path, rubric)
    return {"automatic_status": "complete for generated rows", "human_status": "pending",
            "human_review_rows": count, "human_review_path": str(path), "rubric_path": str(rubric_path)}
