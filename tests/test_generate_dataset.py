import json
import sys
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from data_pipeline.run_output import create_run_directory
from generate_dataset import main
from source_analysis.source_evidence import SourceEvidence


COMMIT = "a" * 40


class GeneratorTests(TestCase):
    def test_successful_generation_splits_the_published_run_after_validation(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            repo = root / "repo"
            repo.mkdir()
            outputs = root / "outputs"
            repository = "https://example.com/source"
            filenames = ("business-qa.jsonl", "architecture-design.jsonl")
            generation = {"verification": {}, "totals": {"record_count": 6},
                          "counts": {task: {"shortfall": 0} for task in ("business_qa", "architecture_design")}}

            def discover_fixture(repo, revision, index, output):
                output.mkdir()
                (output / "flow-discovery.json").write_text(
                    json.dumps({"commit": COMMIT, "repository": repository}), encoding="utf-8")
                return {"entries": 2, "traced_states": 2}

            def split_fixture(run_dir):
                validate.assert_called_once()
                self.assertEqual(run_dir.parent, outputs)
                self.assertTrue(all((run_dir / name).read_text(encoding="utf-8") == "{}\n" for name in filenames))
                return {"seed": 20261202, "splits": {side: {"questions": 1, "records": 3}
                                                      for side in ("train", "test")}}

            with (patch.object(sys, "argv", ["generate_dataset.py", "--repo", str(repo), "--auto-pilot", "1", "1"]),
                  patch("generate_dataset.OUTPUT_ROOT", outputs),
                  patch("generate_dataset.subprocess.check_output", side_effect=[str(repo).encode(), COMMIT.encode()]),
                  patch("generate_dataset.repository_identity", return_value=repository),
                  patch("generate_dataset.scan", return_value={"scanned_files": 1, "fragment_count": 1}),
                  patch("generate_dataset.discover", side_effect=discover_fixture),
                  patch("generate_dataset.gather", return_value=([], {})),
                  patch("generate_dataset.design_rules", return_value=([], {})),
                  patch("generate_dataset.generate_pilot", return_value=(dict.fromkeys(filenames, [{}]), generation)),
                  patch("generate_dataset.validate_release", return_value={"triplets": 2}) as validate,
                  patch("generate_dataset.split_dataset", side_effect=split_fixture) as split,
                  patch("builtins.print")):
                main()
            run_dir, = outputs.iterdir()
            split.assert_called_once_with(run_dir)
            report = json.loads((run_dir / "generation-report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["dataset_split"]["manifest"], "dataset/split-manifest.json")

    def test_run_directory_retries_timestamp_collision(self):
        with TemporaryDirectory() as temp:
            parent = Path(temp) / "outputs"
            first = datetime(2026, 12, 2, 19, 16, 0, 123456)
            second = first.replace(microsecond=123457)
            with patch("data_pipeline.run_output.datetime") as clock:
                clock.now.side_effect = [first, first, second]
                original = create_run_directory(parent)
                replacement = create_run_directory(parent)
            self.assertEqual(original.name, "20261202-191600-123456")
            self.assertEqual(replacement.name, "20261202-191600-123457")
            self.assertEqual(set(parent.iterdir()), {original, replacement})

    def test_prefers_embedded_text_and_falls_back_by_fragment_id(self):
        repository = "https://example.com/source"
        row = {"repository": repository, "commit": COMMIT, "fragment_id": "sample",
               "path": "Sample.java", "start_line": 1, "end_line": 1, "text": "committed\n"}
        embedded = SourceEvidence(["git"], repository, Path("unused-index.jsonl"), {"sample": row}, commit=COMMIT)
        missing_text = SourceEvidence(["git"], repository, Path("index.jsonl"),
                                      {"sample": row | {"text": ""}}, commit=COMMIT)
        with patch("source_analysis.source_evidence.read_jsonl", return_value=iter([row])) as read:
            self.assertEqual(embedded.fragment(["missing", "sample"], 1, 1), (row, "flow_graph"))
            read.assert_not_called()
            self.assertEqual(missing_text.fragment(["sample"], 1, 1), (row, "source_index"))
            read.assert_called_once_with(Path("index.jsonl"))

    def test_modified_fragment_is_rejected_against_git(self):
        repository = "https://example.com/source"
        record = {"repository": repository, "commit": COMMIT, "fragment_id": "sample",
                  "path": "Sample.java", "start_line": 1, "end_line": 1, "text": "updated\n"}
        evidence = SourceEvidence(["git"], repository, None, {"sample": record}, commit=COMMIT)
        with patch("source_analysis.source_evidence.subprocess.check_output", return_value=b"committed\n") as git:
            with self.assertRaisesRegex(ValueError, "Fragment disagrees with fixed commit"):
                evidence.extract("sample", "Sample.java", 1, 1, ["sample"], "fixture")
            git.assert_called_once_with(["git", "show", f"{COMMIT}:Sample.java"])
