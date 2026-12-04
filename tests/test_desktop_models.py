import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from desktop.desktop_models import Setup, ask_with_adapter, inspect_setup, install_model, prepare_adapter, project_adapter
from desktop.desktop_workspace import Project, Workspace, WorkspaceError, write_json


class DesktopModelTests(TestCase):
    def setup_for(self, directory):
        project = Project(directory / "projects" / "demo", "demo", "key", directory / "source",
                          "https://example.org/demo.git", "a" * 40)
        bank = project.output_root / "run"
        dataset = {"source": project.source, "batch": bank.name,
                   "paths_and_sha256": {"train.jsonl": {"sha256": "training"},
                                        "split-manifest.json": {"sha256": "manifest"}}}
        python = directory / "python.exe"
        python.touch()
        return Setup(project, bank, dataset, directory / "models" / "base", python, None, None)

    def test_inspection_and_decline_do_not_download_or_train(self):
        with TemporaryDirectory() as directory:
            plan = self.setup_for(Path(directory).resolve())
            with (patch("desktop.desktop_models.question_bank", return_value=plan.bank),
                  patch("desktop.desktop_models.verify_training_batch", return_value=plan.dataset),
                  patch("desktop.desktop_models.local_model_paths", return_value=(plan.model, plan.python)),
                  patch("desktop.desktop_models.model_available", return_value=False),
                  patch("desktop.desktop_models.download_model") as download,
                  patch("desktop.desktop_models.train_adapter") as train):
                pending = inspect_setup(Workspace(Path(directory)), plan.project, Mock())
                self.assertTrue(pending.needs_download)
                self.assertFalse(pending.ready)
                with self.assertRaisesRegex(WorkspaceError, "needs your approval"):
                    prepare_adapter(pending, Mock())
                download.assert_not_called()
                train.assert_not_called()

    def test_missing_base_uses_the_downloader_and_publishes_complete_files(self):
        with TemporaryDirectory() as directory:
            plan = self.setup_for(Path(directory).resolve())

            def populate(_, target):
                for filename in ("config.json", "tokenizer.json", "tokenizer_config.json", "model.safetensors"):
                    (target / filename).write_bytes(b"test fixture")

            progress = Mock()
            with patch("desktop.desktop_models.download_model", side_effect=populate) as download:
                self.assertEqual(install_model(plan, progress), plan.model)
                self.assertEqual(install_model(plan, progress), plan.model)
            download.assert_called_once()
            progress.assert_called_once_with("Downloading the base model...")
            self.assertTrue((plan.model / "model.safetensors").is_file())

    def test_project_receipts_require_same_base_and_training_identity(self):
        with TemporaryDirectory() as directory:
            template = self.setup_for(Path(directory).resolve())
            plan = Setup(template.project, template.bank, template.dataset, template.model,
                         template.python, template.model, "model")
            location = plan.project.directory / "adapters" / "attempt"
            identity = {"source": plan.project.source, "batch": plan.bank.name,
                        "hashes": {"train.jsonl": "training", "split-manifest.json": "manifest"}}
            receipt = location / "desktop-provenance.json"
            with patch("desktop.desktop_models.matching_adapter", return_value=Path("adapter")) as verify:
                write_json(receipt, {"model_fingerprint": "other", "dataset": identity})
                self.assertIsNone(project_adapter(plan))
                for altered in (identity | {"source": plan.project.source | {"commit_sha": "b" * 40}},
                                identity | {"source": plan.project.source | {"repo_url": "other"}},
                                identity | {"hashes": {"train.jsonl": "other"}}):
                    write_json(receipt, {"model_fingerprint": "model", "dataset": altered})
                    self.assertIsNone(project_adapter(plan))
                verify.assert_not_called()
                write_json(receipt, {"model_fingerprint": "model", "dataset": identity})
                self.assertEqual(project_adapter(plan), Path("adapter"))
                self.assertEqual(verify.call_args.args[0].name, "run-report.json")

    def test_inference_rejects_an_adapter_from_another_project(self):
        with TemporaryDirectory() as directory:
            plan = self.setup_for(Path(directory).resolve())
            other = plan.project.directory.parent / "other" / "adapters" / "export"
            other.mkdir(parents=True)
            with patch("desktop.desktop_models.answer_miss") as answer:
                with self.assertRaisesRegex(WorkspaceError, "could not answer"):
                    ask_with_adapter(plan, other, "What is the workflow?", "en", Mock())
                answer.assert_not_called()
