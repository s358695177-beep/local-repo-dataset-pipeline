import json
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from data_pipeline.split_dataset import ALPACA_FILES, INPUTS, SEED, export_alpaca, select_test_groups, split_dataset


class SplitDatasetTests(TestCase):
    def write_run(self, path, question_groups):
        fixtures = [json.loads(line) for line in (ROOT / "tests/fixtures/reference-samples.jsonl")
                    .read_text(encoding="utf-8").splitlines()]
        for filename, task in INPUTS.items():
            rows = []
            for number, group_id in enumerate(question_groups[task]):
                question_id = f"{task}.{number}"
                rows.extend(dict(row, question_id=question_id, group_id=group_id,
                                 usage="generated_candidate", record_id=f"{question_id}.{row['language'].lower()}")
                            for row in fixtures if row["task_type"] == task)
            # Preserve the source record bytes, including CRLF and nondefault spacing.
            (path / filename).write_bytes(b"".join(
                (json.dumps(row, ensure_ascii=False, separators=(",", ": ")) + "\r\n").encode("utf-8")
                for row in rows))

    def test_split_keeps_cross_task_groups_and_triplets_and_preserves_bytes(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)
            shared = ["shared", "shared"]
            self.write_run(path, {"business_qa": shared + ["qa.1", "qa.2", "qa.3"],
                                  "architecture_design": ["shared", "design.1", "design.2", "design.3", "design.4"]})
            originals = {name: (path / name).read_bytes() for name in INPUTS}
            manifest = split_dataset(path)
            output = path / "dataset"
            first = {file.name: file.read_bytes() for file in output.iterdir()}
            self.assertEqual(set(first), {"train.jsonl", "test.jsonl", "split-manifest.json"} | ALPACA_FILES)
            self.assertEqual(manifest["splits"]["test"]["questions"], 2)
            self.assertEqual([stats["questions"] for stats in manifest["splits"]["test"]["by_task_type"].values()], [1, 1])
            for field in ("group_id", "question_id", "record_id"):
                sides = [{json.loads(line)[field] for line in first[f"{side}.jsonl"].splitlines()}
                         for side in ("train", "test")]
                self.assertFalse(sides[0] & sides[1])
            combined = first["train.jsonl"] + first["test.jsonl"]
            self.assertEqual(Counter(combined.splitlines(keepends=True)),
                             Counter(b"".join(originals.values()).splitlines(keepends=True)))
            self.assertEqual(split_dataset(path), manifest)
            self.assertEqual({file.name: file.read_bytes() for file in output.iterdir()}, first)
            self.assertEqual({name: (path / name).read_bytes() for name in INPUTS}, originals)

    def test_relocated_export_preserves_original_rows_and_tracks_a_new_split(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)
            (path / "release-layout.json").write_text('{"source_batch":"historic"}', encoding="utf-8")
            self.write_run(path, {"business_qa": [f"qa.{i}" for i in range(8)],
                                  "architecture_design": [f"design.{i}" for i in range(8)]})
            dataset = path / "dataset"
            manifest = split_dataset(path)
            self.assertEqual(manifest["source_batch"], "historic")
            first = {file.name: file.read_bytes() for file in dataset.iterdir()}
            self.assertEqual(export_alpaca(path), {side: manifest["splits"][side]["records"]
                                                  for side in ("train", "test")})
            self.assertEqual(first, {file.name: file.read_bytes() for file in dataset.iterdir()})
            self.assertNotEqual(split_dataset(path, seed=42)["splits"]["test"]["group_ids"],
                                manifest["splits"]["test"]["group_ids"])
            for side in ("train", "test"):
                original = (dataset / f"{side}.jsonl").read_bytes().splitlines()
                converted = (dataset / f"{side}_alpaca.jsonl").read_bytes().splitlines()
                for source, result in zip(map(json.loads, original), map(json.loads, converted), strict=True):
                    self.assertEqual(result["instruction"], source["input"])
                    self.assertEqual(json.loads(result["input"]), source["evidence"])
                    self.assertEqual(json.loads(result["output"]), source["output"])

    def test_groups_are_reproducible_for_same_seed_in_any_input_order(self):
        groups = {str(n): Counter(business_qa=1, architecture_design=1) for n in range(30)}
        self.assertEqual(select_test_groups(groups, SEED),
                         select_test_groups(dict(reversed(list(groups.items()))), SEED))

    def test_uses_nearest_nonempty_split_when_fractions_are_infeasible(self):
        groups = {"large": Counter(business_qa=7), "small": Counter(architecture_design=3)}
        self.assertEqual(select_test_groups(groups, SEED), {"small"})
        with self.assertRaisesRegex(ValueError, "two nonempty splits from 1 source groups"):
            select_test_groups({"only": groups["large"]}, SEED)
