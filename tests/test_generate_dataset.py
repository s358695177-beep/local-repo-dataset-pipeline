import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from data_pipeline.run_output import create_run_directory
from data_pipeline.generate_dataset import main
from source_analysis.design_source_search import ImplementationEvidence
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

            def discover_fixture(repo, revision, output):
                output.mkdir()
                (output / "flow-discovery.json").write_text(
                    json.dumps({"commit": COMMIT, "repository": repository}), encoding="utf-8")
                return {"java_files": 1, "entries": 2, "traced_states": 2}

            def split_fixture(run_dir):
                validate.assert_called_once()
                self.assertEqual(run_dir.parent, outputs)
                self.assertTrue(all((run_dir / name).read_text(encoding="utf-8") == "{}\n" for name in filenames))
                return {"seed": 20261202, "splits": {side: {"questions": 1, "records": 3}
                                                      for side in ("train", "test")}}

            with (patch.object(sys, "argv", ["data_pipeline.generate_dataset", "--repo", str(repo), "--auto-pilot", "1", "1"]),
                  patch("data_pipeline.generate_dataset.OUTPUT_ROOT", outputs),
                  patch("data_pipeline.generate_dataset.subprocess.check_output", side_effect=[str(repo).encode(), COMMIT.encode()]),
                  patch("data_pipeline.generate_dataset.repository_identity", return_value=repository),
                  patch("data_pipeline.generate_dataset.discover", side_effect=discover_fixture),
                  patch("data_pipeline.generate_dataset.gather", return_value=([], {})),
                  patch("data_pipeline.generate_dataset.design_rules", return_value=([], {})),
                  patch("data_pipeline.generate_dataset.generate_pilot", return_value=(dict.fromkeys(filenames, [{}]), generation)),
                  patch("data_pipeline.generate_dataset.validate_release", return_value={"triplets": 2}) as validate,
                  patch("data_pipeline.generate_dataset.split_dataset", side_effect=split_fixture) as split,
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

    def test_reads_cross_boundary_lines_from_fixed_commit(self):
        with TemporaryDirectory() as temp:
            checkout = Path(temp)
            git = ["git", "--no-replace-objects", "-C", str(checkout)]
            subprocess.run(git + ["init", "-q"], check=True)
            subprocess.run(git + ["config", "core.autocrlf", "false"], check=True)
            path = checkout / "Sample.java"
            lines = [f"// line {number}\r\n".encode() for number in range(1, 130)]
            lines.append(b"// end without newline")
            path.write_bytes(b"".join(lines))
            dto = checkout / "api" / "SampleJson.java"
            dto.parent.mkdir()
            dto.write_bytes(b"package api;\npublic record SampleJson(String value) {}\n")
            subprocess.run(git + ["add", path.name, dto.relative_to(checkout).as_posix()], check=True)
            subprocess.run(git + ["-c", "user.name=Fixture", "-c", "user.email=fixture@example.org",
                                  "commit", "-qm", "fixture"], check=True)
            commit = subprocess.check_output(git + ["rev-parse", "HEAD"]).decode().strip()
            path.write_bytes(b"uncommitted edit")
            source = SourceEvidence(git, checkout.as_uri(), commit=commit)
            excerpt = source.extract("boundary", path.name, 99, 130, "fixture", ("// line 121",))
            self.assertEqual(excerpt["code"].encode(), b"".join(lines[98:]))
            source.verify_excerpt(excerpt)
            response = ImplementationEvidence({}, source).response_type({"code": "return new SampleJson(value);"})
            self.assertEqual(response["file_path"], "api/SampleJson.java")
            self.assertEqual(response["code"], "public record SampleJson(String value) {}\n")
            with self.assertRaisesRegex(ValueError, "Stored evidence differs"):
                source.verify_excerpt(excerpt | {"code": "changed"})
            with self.assertRaisesRegex(ValueError, "Invalid evidence range"):
                source.extract("bad", path.name, 1, 131, "fixture")
            with self.assertRaisesRegex(ValueError, "Invalid Git path"):
                source.extract("bad", "../Sample.java", 1, 1, "fixture")

    def test_missing_required_marker_is_rejected(self):
        source = SourceEvidence(["git"], "fixture", commit=COMMIT)
        with patch("source_analysis.source_evidence.subprocess.check_output", return_value=b"committed\n"):
            with self.assertRaisesRegex(ValueError, "Reviewed rule no longer matches"):
                source.extract("sample", "Sample.java", 1, 1, "fixture", ("missing",))
