import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from qa_generation.automatic_question_generation import spring_repository_action
from qa_generation.design_plan_content import explicit_control, present_plan, render_design, validate_plan
from source_analysis.design_source_search import top_entries
from qa_generation.requirement_design import locate, parse_contract, read_requirement


class RequirementDesignTests(TestCase):
    def read(self, value):
        with TemporaryDirectory() as temp:
            file = Path(temp) / "requirement.json"
            file.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
            return read_requirement(file)

    def test_detects_language_and_validates_requested_languages(self):
        for value, language in (("为查不到的目录事件提供诊断。", "zh-CN"),
                                ("Offer optional diagnostics.", "en"),
                                ("रद्द सदस्यता पर संरचित निदान दें।", "hi")):
            with self.subTest(language=language):
                self.assertEqual(self.read({"requirement": value})["output_languages"], [language])
        override = ["hi", "en", "zh-CN"]
        self.assertEqual(self.read({"requirement": "Add diagnostics.", "output_languages": override})["output_languages"],
                         override)
        for value in ({"requirement": " "}, {"requirement": {}},
                      {"requirement": "Change response", "output_languages": []},
                      {"requirement": "Change response", "output_languages": ["fr"]},
                      {"requirement": "Change response", "output_languages": ["en", "en"]}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.read(value)

    def test_terms_disambiguate_two_branches_of_a_single_entry(self):
        # Compact receives the same text shape as a tree-sitter branch.
        entry = {"name": "getPlanByDate", "source": {"path": "CatalogController.java"}}
        branch = lambda code: SimpleNamespace(text=code.encode())
        base = {"label": "CatalogController.getPlanByDate", "method": entry, "call": None, "arguments": (),
                "effects": (("response", 404, "NOT_FOUND"),)}
        no_event = SimpleNamespace(**base, branch=branch('if (lastEvent == null) {return missingEvent();}'))
        cancelled = SimpleNamespace(**base, branch=branch('if (plan == null) {return cancelledSubscription();}'))
        topics = [(cancelled, 42), (no_event, 38)]
        ranks, locations = locate(topics, "目录查询找不到匹配事件时提供结构化诊断。")
        self.assertIs(ranks[0][1], no_event)
        self.assertGreater(ranks[0][0], ranks[1][0])
        self.assertEqual(locations[0]["line"], 38)
        ranks, _ = locate(topics, "Offer structured diagnostics for the catalog plan when a subscription was cancelled.")
        self.assertIs(ranks[0][1], cancelled)

    def test_opt_in_mechanism_changes_and_http_status_comes_from_evidence(self):
        topic = SimpleNamespace(label="Demo.lookup", conditions=("lastEvent == null",),
                                effects=(("response", 404, "NOT_FOUND"),))
        evidence = [{"code": 'return Response.status(Status.NOT_FOUND).entity(message).type("text/plain").build();'}]
        first = parse_contract("Offer opt-in structured diagnostics.", topic, "diagnostics", evidence)
        second = parse_contract("Use `diagnostics=true` and `application/json` with `code=NO_EVENT`.",
                                topic, "diagnostics", evidence)
        self.assertEqual((first["status"], second["status"]), (404, 404))
        self.assertEqual(first["switch_kind"], "accept")
        self.assertEqual(second["switch_kind"], "query")
        for language in ("zh-CN", "en", "hi"):
            with self.subTest(language=language):
                _, output = render_design(topic, language, second, {"rule", "entry-context"})
                self.assertIn("HTTP 404", output["current_facts"][0]["statement"])
                self.assertIn("diagnostics=true", output["design_trace"][0]["decision"])
                self.assertIn("application/json", output["acceptance_checks"][0]["expected"])
                self.assertIn("code=NO_EVENT", output["acceptance_checks"][0]["expected"])
                self.assertNotIn("application/problem+json", str(output))
        with self.assertRaisesRegex(ValueError, "conflicts with the evidenced HTTP 404"):
            parse_contract("Keep HTTP 400.", topic, "diagnostics", evidence)

    def test_lookup_exports_named_metadata_and_preserves_documented_errors(self):
        topic = SimpleNamespace(label="Demo.lookup", call={"name": "findById"})
        contract = parse_contract("Use `includeResult=true` to send `metadata.match=FOUND`.", topic, "projection", [])
        _, output = render_design(topic, "en", contract, {"rule", "entry", "lookup-flow", "lookup-error-contract"})
        self.assertIn("includeResult=true", output["acceptance_checks"][0]["scenario"])
        self.assertIn("metadata.match=FOUND", output["acceptance_checks"][0]["expected"])
        self.assertIn("nonexistent identifier", output["acceptance_checks"][1]["scenario"])

    def test_spring_repository_requires_typed_receiver_and_compatible_route(self):
        spring = {"framework": "spring-mvc", "http_method": "POST"}
        self.assertEqual(spring_repository_action(spring, "ExampleRepository", "saveAndFlush"), "save")
        self.assertEqual(spring_repository_action(spring, "ExampleRepository", "findById"), "")
        self.assertEqual(spring_repository_action(spring, "ExampleController", "save"), "")
        self.assertEqual(spring_repository_action({"http_method": "POST"}, "ExampleRepository", "save"), "")

    def test_general_retrieval_prefers_the_operation_over_a_proposed_feature(self):
        methods = {}
        entries = []
        for owner, name in (("InvoiceResource", "generateDryRunInvoice"),
                            ("InvoiceItemResource", "deleteInvoiceItemCustomFields"),
                            ("InvoiceItemResource", "modifyInvoiceItemCustomFields")):
            identifier = owner + "." + name
            methods[identifier] = {"name": name, "owner": owner, "id": identifier, "source_set": "production",
                                   "source": {"line": 10}}
            entries.append({"method_id": identifier})
        graph = {"entries": entries, "methods": methods}
        ranked, _ = top_entries(graph, "For invoice item custom-field updates, support `dryRun=true`.")
        self.assertEqual(ranked[0][-1], "InvoiceItemResource.modifyInvoiceItemCustomFields")

    def test_single_plan_renders_the_same_citations_and_acceptance_contract(self):
        plan = {"goal": "Add optional `dryRun=true`.",
                "facts": [["entry", "The handler calls `save`."]],
                "changes": [["entry", "Skip `save` when `dryRun=true`.", "Reuse validation."]],
                "constraints": ["Keep the existing path when omitted."],
                "checks": [["Enable `dryRun=true`.", "`save` is not called."],
                           ["Omit the query parameter.", "`save` is called."]]}
        validate_plan(plan, {"entry"})
        with self.assertRaisesRegex(ValueError, "Unknown model evidence ID"):
            validate_plan(plan, {"impl"})

        class Translator:
            def ask_many(self, stage, system, inputs, *, max_new_tokens):
                prefix = "测试" if stage.endswith("zh-CN") else "परीक्षण"
                return [prefix + text for text in inputs]

        for language in ("en", "zh-CN", "hi"):
            _, output = present_plan(Translator(), plan, language)
            self.assertEqual(output["design_trace"][0]["evidence_ids"], ["entry"])
            self.assertIn("`dryRun=true`", output["proposed_changes"][0]["statement"])
            self.assertEqual(len(output["acceptance_checks"]), 2)
            self.assertIn("`save`", output["acceptance_checks"][1]["expected"])

    def test_explicit_dry_run_checks_existing_validation_and_write(self):
        evidence = [{"evidence_id": "entry", "code": "public Response updateField() {"},
                    {"evidence_id": "implementation-1", "code":
                     'verifyNonNullOrEmpty(cur.getValue(), "required");\nfieldApi.updateFields(list, context);'}]
        control = explicit_control("Support `dryRun=true`. Return HTTP 204. Keep the existing error for invalid input.",
                                   evidence)
        self.assertIn("`fieldApi.updateFields`", control["decision"])
        self.assertIn("zero calls", control["checks"][0][1])
        self.assertIn("ordinary call", control["checks"][1][1])
        self.assertIn("`cur.getValue()`", control["checks"][2][0])

    def test_requested_fingerprint_changes_projection_not_body(self):
        evidence = [{"evidence_id": "entry", "code": "public Response collect() { return ok.entity(items).build(); }"},
                    {"evidence_id": "response-type", "code": '@JsonProperty("deviceName")\n@JsonProperty("version")'}]
        normal = explicit_control("Expose a canonical digest of device data.", evidence)
        versioned = explicit_control("Hash only sorted device names. A version-only change must keep the same digest. "
                                     "Use `includeFingerprint=true` and `X-Device-Fingerprint`.", evidence)
        self.assertIn("complete response data", normal["decision"])
        self.assertIn("`deviceName`", versioned["decision"])
        self.assertIn("`includeFingerprint=true`", versioned["decision"])
        self.assertIn("version-only", versioned["checks"][0][1])
