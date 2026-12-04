import copy
import json
import sys
from pathlib import Path
from unittest import TestCase

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from data_pipeline.dataset_validation import SCHEMA, validate_record

RECORDS = [
    json.loads(line)
    for line in (ROOT / "tests" / "fixtures" / "reference-samples.jsonl")
    .read_text(encoding="utf-8")
    .splitlines()
]


class DatasetFormatTests(TestCase):
    def test_schema_is_valid(self):
        Draft202012Validator.check_schema(SCHEMA)

    def test_samples_cover_two_tasks_and_three_languages(self):
        expected = {
            (task_type, language)
            for task_type in ("business_qa", "architecture_design")
            for language in ("zh-CN", "en", "hi")
        }
        self.assertEqual(len(RECORDS), len(expected))
        combinations = set()
        for record in RECORDS:
            with self.subTest(record=record["record_id"]):
                validate_record(record)
                combinations.add((record["task_type"], record["language"]))
        self.assertEqual(combinations, expected)
        self.assertEqual(len({record["record_id"] for record in RECORDS}), len(RECORDS))

    def test_previous_format_supports_its_original_languages(self):
        for record in RECORDS:
            with self.subTest(record=record["record_id"]):
                old_record = {**record, "schema_version": "1.0.0"}
                if record["language"] == "hi":
                    with self.assertRaises(ValidationError):
                        validate_record(old_record)
                else:
                    validate_record(old_record)

    def test_hindi_samples_preserve_source_and_evidence(self):
        english_by_task = {
            record["task_type"]: record for record in RECORDS if record["language"] == "en"
        }
        for record in RECORDS:
            if record["language"] == "hi":
                with self.subTest(record=record["record_id"]):
                    english = english_by_task[record["task_type"]]
                    self.assertEqual(record["source"], english["source"])
                    self.assertEqual(record["evidence"], english["evidence"])

    def test_related_samples_are_kept_in_one_evaluation_group(self):
        self.assertEqual(len({record["group_id"] for record in RECORDS}), 1)
        self.assertEqual({record["usage"] for record in RECORDS}, {"reference_evaluation"})

    def test_wrong_output_for_task_is_rejected(self):
        record = copy.deepcopy(RECORDS[0])
        record["task_type"] = "architecture_design"
        with self.assertRaises(ValidationError):
            validate_record(record)

    def test_missing_evidence_reference_is_rejected(self):
        record = copy.deepcopy(RECORDS[0])
        record["output"]["facts"][0]["evidence_ids"] = ["not-in-this-record"]
        with self.assertRaisesRegex(ValueError, "Unknown evidence reference"):
            validate_record(record)

    def test_invalid_evidence_span_is_rejected(self):
        record = copy.deepcopy(RECORDS[0])
        record["evidence"][0]["end_line"] += 1
        with self.assertRaisesRegex(ValueError, "Invalid evidence line span"):
            validate_record(record)

    def test_parent_directory_escape_is_rejected(self):
        record = copy.deepcopy(RECORDS[0])
        record["evidence"][0]["file_path"] = "../outside.java"
        with self.assertRaisesRegex(ValueError, "Expected a repository-relative path"):
            validate_record(record)

    def test_duplicate_evidence_id_is_rejected(self):
        record = copy.deepcopy(RECORDS[0])
        record["evidence"].append(copy.deepcopy(record["evidence"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate evidence ID"):
            validate_record(record)
