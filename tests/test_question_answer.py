import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from model_runtime.astra_adapter_manager import digest, matching_adapter, resolve_adapter
from qa_generation.question_answer import business_output, lookup_question, question_task, read_question, semantic_key


ORIGINAL = ("A caller wants to withdraw the cancellation of subscription and sends the request to "
            "`SubscriptionResource.uncancelSubscriptionPlan`. Which dependency call handles the operation, "
            "and which inputs does it receive?")
PARAPHRASE = ("For SubscriptionResource.uncancelSubscriptionPlan, to undo subscription cancellation, "
              "which downstream method is invoked, and what parameters are passed to it?")


class QuestionTests(TestCase):
    def test_language_and_input_shape(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "question.json"
            for raw, language in (("现在如何查询？", "zh-CN"), ("Which call runs?", "en"),
                                  ("खाता कैसे पढ़ा जाता है?", "hi")):
                path.write_text(json.dumps({"question": raw}, ensure_ascii=False), encoding="utf-8")
                self.assertEqual(read_question(path)["language"], language)
            path.write_text('{"question":"  "}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "nonempty"):
                read_question(path)

    def test_paraphrase_preserves_goal_entry_and_all_constraints(self):
        self.assertEqual(semantic_key(ORIGINAL), semantic_key(PARAPHRASE))
        for changed in (PARAPHRASE + " Include HTTP status.",
                        PARAPHRASE.replace("uncancelSubscriptionPlan", "cancelSubscriptionPlan"),
                        PARAPHRASE.replace("undo subscription cancellation", "cancel a subscription")):
            self.assertNotEqual(semantic_key(ORIGINAL), semantic_key(changed))
        self.assertEqual(question_task(PARAPHRASE), "business_qa")
        self.assertEqual(question_task("网络超时后，客户端可能重发取消订阅请求，怎样保证只生效一次？"),
                         "architecture_design")

    def test_hit_returns_same_language_row_without_model_or_changed_evidence(self):
        with TemporaryDirectory() as temp:
            batch = Path(temp)
            fixture = ROOT / "tests/fixtures/reference-samples.jsonl"
            row = next(r for r in map(json.loads, fixture.read_text(encoding="utf-8").splitlines())
                       if r["task_type"] == "business_qa" and r["language"] == "en")
            row["input"] = ORIGINAL
            (batch / "business-qa.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
            (batch / "architecture-design.jsonl").touch()
            source, report = Mock(), {}
            with patch.dict("os.environ", {"REQUIREMENT_MODEL_DIR": str(batch / "missing")}):
                self.assertEqual(lookup_question([batch], {"question": PARAPHRASE, "language": "en"},
                                                 row["source"], source, report), row)
            self.assertEqual(report["question_route"], "corpus_hit")
            self.assertFalse(report["model_called"])
            self.assertEqual(source.verify_excerpt.call_count, len(row["evidence"]))
            source.verify_excerpt.side_effect = ValueError("changed source")
            self.assertIsNone(lookup_question([batch], {"question": PARAPHRASE, "language": "en"},
                                              row["source"], source, {}))

    def test_missing_model_and_dataset_are_distinct(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            python = root / "python.exe"
            python.touch()
            report = {"output": str(root / "run")}
            with patch("model_runtime.astra_adapter_manager.local_model_paths", return_value=(root / "model", python)):
                with self.assertRaisesRegex(ValueError, "Download"):
                    resolve_adapter([], root, {}, report)
                self.assertEqual(report["question_route"], "missing_model")
                with patch("model_runtime.astra_adapter_manager.model_available", return_value=True):
                    with self.assertRaisesRegex(ValueError, "dataset/train.jsonl"):
                        resolve_adapter([], root, {}, report)
                self.assertEqual(report["question_route"], "missing_training_data")

    def test_adapter_requires_provenance_and_hash(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            model = (root / "model").resolve()
            adapter = root / "astra-converted-adapter"
            adapter.mkdir()
            config = {"peft_type": "LORA", "init_lora_weights": True, "r": 8,
                      "base_model_name_or_path": str(model)}
            (adapter / "adapter_config.json").write_text(json.dumps(config), encoding="utf-8")
            weight = adapter / "adapter_model.safetensors"
            weight.write_bytes(b"fixture")
            dataset = {"source": {"commit_sha": "a" * 40}, "batch": "fixture",
                       "paths_and_sha256": {"train.jsonl": {"sha256": "hash", "path": str(root / "train.jsonl")}}}
            astra = {"status": "succeeded", "adapter_path": str(adapter), "exported_rank": 8,
                     "adapter_sha256": digest(weight)}
            run = root / "run-report.json"
            run.write_text(json.dumps({"status": "succeeded", "model_dir": str(model), "dataset": dataset,
                                       "training": {"astra": astra}}), encoding="utf-8")
            self.assertEqual(matching_adapter(run, model, dataset), adapter.resolve())
            with self.assertRaisesRegex(ValueError, "training batch"):
                matching_adapter(run, model, dataset | {"batch": "other"})
            weight.write_bytes(b"damaged")
            with self.assertRaisesRegex(ValueError, "weights"):
                matching_adapter(run, model, dataset)

    def test_relocated_report_keeps_historical_paths_and_verifies_current_hashes(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            old = root / "historic"
            new = root / "release"
            model = root / "model"
            adapter = new / "finetuning/astra-converted-adapter"
            adapter.mkdir(parents=True)
            (adapter / "adapter_config.json").write_text(json.dumps({
                "peft_type": "LORA", "init_lora_weights": True, "r": 8,
                "base_model_name_or_path": str(model),
            }), encoding="utf-8")
            weights = adapter / "adapter_model.safetensors"
            weights.write_bytes(b"fixture")
            report = adapter.parent / "run-report.json"
            historical = {"source": {"commit_sha": "a" * 40}, "batch": old.name,
                          "paths_and_sha256": {"train.jsonl": {"sha256": "same",
                                                              "path": str(old / "dataset/train.jsonl")}}}
            report.write_text(json.dumps({
                "status": "succeeded", "model_dir": str(model), "dataset": historical,
                "training": {"astra": {"status": "succeeded", "exported_rank": 8,
                                       "adapter_path": str(old / "finetuning" / adapter.name),
                                       "adapter_sha256": digest(weights)}},
            }), encoding="utf-8")
            relocated = historical | {"batch_directory": str(new), "paths_and_sha256": {
                "train.jsonl": {"sha256": "same", "path": str(new / "dataset/train.jsonl")}}}
            self.assertEqual(matching_adapter(report, model, relocated), adapter)
            relocated["paths_and_sha256"]["train.jsonl"]["sha256"] = "modified"
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                matching_adapter(report, model, relocated)

    def test_missing_adapter_dispatches_trainer_and_returns_checked_export(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            python = root / "python.exe"
            python.touch()
            run = root / "question-run"
            batch = root / "batch"
            report = {"output": str(run)}
            model = root / "model"
            trained_report = run / "astra-training/run-report.json"
            adapter = trained_report.parent / "astra-converted-adapter"
            with (patch("model_runtime.astra_adapter_manager.local_model_paths", return_value=(model, python)),
                  patch("model_runtime.astra_adapter_manager.model_available", return_value=True),
                  patch("model_runtime.astra_adapter_manager.verify_training_batch", return_value={"batch": batch.name}),
                  patch("model_runtime.astra_adapter_manager.train_adapter", return_value=trained_report) as train,
                  patch("model_runtime.astra_adapter_manager.matching_adapter", return_value=adapter) as verify):
                self.assertEqual(resolve_adapter([batch], root, {}, report), adapter)
            self.assertEqual(train.call_args.args[2], batch)
            self.assertEqual(verify.call_args.args[0], trained_report)
            self.assertEqual(report["question_route"], "trained_adapter_generation")

    def test_business_generation_keeps_only_verified_citations_and_question_language(self):
        output = {"answer": "The existing handler makes the call.",
                  "facts": [{"statement": "The call appears in the handler.", "evidence_ids": ["entry"]}]}
        valid = business_output(json.dumps(output), {"entry"}, "en")
        self.assertEqual(valid["reasoning_trace"][0]["evidence_ids"], ["entry"])
        with self.assertRaisesRegex(ValueError, "language"):
            business_output(json.dumps(output), {"entry"}, "hi")
        with self.assertRaisesRegex(ValueError, "evidence IDs"):
            business_output(json.dumps(output), {"other"}, "en")
