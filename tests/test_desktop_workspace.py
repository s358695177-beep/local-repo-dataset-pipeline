import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from desktop.desktop_workspace import (
    Project, Workspace, WorkspaceError, answer_language, display_path, find_answer, last_workspace, question_bank,
    write_json,
)
from data_pipeline.split_dataset import INPUTS
from model_runtime.astra_adapter_manager import digest


class DesktopWorkspaceTests(TestCase):
    def test_repository_identity_prevents_duplicate_entries_and_preserves_same_names(self):
        with TemporaryDirectory() as temp:
            parent = Path(temp).resolve()
            workspace = Workspace.create(parent)
            first = parent / "first" / "widget"
            second = parent / "second" / "widget"
            commit = "a" * 40
            with patch("desktop.desktop_workspace.checkout", side_effect=[
                (first, [], commit, "https://github.com/team-a/widget.git"),
                (second, [], commit, "https://github.com/team-b/widget.git"),
            ]):
                left, left_added = workspace.add_local(first)
                right, right_added = workspace.add_local(second)
            self.assertTrue(left_added and right_added)
            self.assertEqual(left.name, right.name)
            self.assertNotEqual(left.directory, right.directory)
            progress = Mock()
            self.assertEqual(workspace.add_github("https://github.com/TEAM-A/widget", progress), (left, False))
            progress.assert_not_called()
            settings = parent / "preferences" / "settings.json"
            write_json(settings, {"workspace": str(workspace.directory)})
            restored = Workspace.open(last_workspace(settings))
            self.assertEqual(set(restored.projects()), {left, right})
            self.assertEqual(left.repo, first)
            self.assertTrue((left.directory / "adapters").is_dir())

    def test_reusable_bank_requires_matching_input_hashes(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            project = Project(root / "demo", "demo", "key", root / "source", "https://example.org/demo.git", "a" * 40)
            batch = project.output_root / "run"
            write_json(batch / "generation-report.json", {
                "status": "generated", "repository": project.repository, "commit": project.commit,
                "totals": {"record_count": 12},
            })
            for name in INPUTS:
                (batch / name).write_text("{}\n", encoding="utf-8")
            self.assertIsNone(question_bank(project))
            write_json(batch / "dataset" / "split-manifest.json", {
                "source_batch": "run", "source": project.source,
                "input_sha256": {name: digest(batch / name) for name in INPUTS},
            })
            self.assertEqual(Path(display_path(question_bank(project))), batch)
            stable_batch = batch.with_name("formal-release")
            batch.rename(stable_batch)
            write_json(stable_batch / "release-layout.json", {"source_batch": batch.name})
            self.assertEqual(Path(display_path(question_bank(project))), stable_batch)
            (stable_batch / "business-qa.jsonl").write_text("changed", encoding="utf-8")
            self.assertIsNone(question_bank(project))

    def test_desktop_miss_uses_only_the_selected_english_corpus(self):
        project = Project(Path("workspace/projects/items"), "items", "key", Path("checkout"),
                          "https://example.org/items.git", "a" * 40)
        bank = project.output_root / "run"
        with (patch("desktop.desktop_workspace.question_bank", return_value=bank),
              patch("desktop.desktop_workspace.checkout", return_value=(project.repo, ["git"], project.commit, project.repository)),
              patch("desktop.desktop_workspace.lookup_question", return_value=None) as lookup):
            self.assertIsNone(find_answer(project, "What does the lookup do?"))
        batches, request, source, reader, _ = lookup.call_args.args
        self.assertEqual(batches, [bank])
        self.assertEqual(request, {"question": "What does the lookup do?", "language": "en"})
        self.assertEqual(source, project.source)
        self.assertEqual(reader.commit, project.commit)

    def test_language_switch_requires_the_same_question_and_source_evidence(self):
        project = Project(Path("workspace/projects/items"), "items", "key", Path("checkout"),
                          "https://example.org/items.git", "a" * 40)
        original = {"question_id": "question", "language": "en", "task_type": "business_qa",
                    "source": project.source, "group_id": "group", "evidence": [{"code": "original();"}]}
        hindi = original | {"language": "hi", "input": "प्रश्न"}
        unrelated = hindi | {"question_id": "other"}
        bank = project.output_root / "run"
        with (patch("desktop.desktop_workspace.question_bank", return_value=bank),
              patch("desktop.desktop_workspace.read_jsonl") as read,
              patch("desktop.desktop_workspace.validate_record") as validate):
            read.return_value = iter([unrelated, hindi])
            self.assertIs(answer_language(project, original, "hi"), hindi)
            validate.assert_called_once_with(hindi)
            read.return_value = iter([unrelated])
            self.assertIsNone(answer_language(project, original, "hi"))
            read.return_value = iter([hindi | {"evidence": [{"code": "changed();"}]}])
            with self.assertRaisesRegex(WorkspaceError, "does not match"):
                answer_language(project, original, "hi")
