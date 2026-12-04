import json
import sys
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock

import tree_sitter_java
from jsonschema import ValidationError
from tree_sitter import Language, Parser

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from qa_generation.automatic_question_generation import (Topic, ancestry, build_records, business_priority, business_semantics, canonical,
                           design_operation, design_rules, design_semantics, identify, read_design_rules,
                           switch_dispatch, workflow_calls)
from data_pipeline.dataset_validation import validate_record
from source_analysis.discover_flows import f, nodes
from qa_generation.compose_automatic_qa import localized_scenario, switch_qa, workflow_design, workflow_qa
from source_analysis.source_evidence import SourceEvidence


class AutoQAPilotTest(TestCase):
    def branch(self, source):
        root = Parser(Language(tree_sitter_java.language())).parse(source.encode()).root_node
        self.assertFalse(root.has_error)
        method = next(node for node in nodes(root) if node.type == "method_declaration")
        body = f(method, "body")
        return body, [node for node in nodes(body) if node.type == "if_statement"]

    def test_nested_business_guard_preserves_both_conditions(self):
        body, branches = self.branch("""
            class Resource {
                Response handle() {
                    if (end != null) {
                        if (timestamp.isAfter(end)) {
                            return Response.status(Status.BAD_REQUEST).build();
                        }
                    }
                    return Response.ok().build();
                }
            }
        """)
        condition, _ = ancestry(branches[1], body)
        self.assertEqual(condition, ("(end != null)", "(timestamp.isAfter(end))"))
        self.assertEqual(identify(branches[1])[0], "diagnostics")

    def test_response_builder_without_return_is_not_a_response_rule(self):
        _, (branch,) = self.branch("""
            class Resource {
                void handle() {
                    if (missing) { Response.status(Status.BAD_REQUEST).build(); }
                }
            }
        """)
        self.assertIsNone(identify(branch))

    def test_deduplication_ignores_whitespace_and_preserves_distinct_rules(self):
        self.assertEqual(canonical(("(value == null)",), "BAD_REQUEST"),
                         canonical(("(value==null)",), "BAD_REQUEST"))
        self.assertNotEqual(canonical(("(value == null)",), "BAD_REQUEST"),
                            canonical(("(value == null)",), "NOT_FOUND"))

    def pilot_records(self, task):
        rule = "if (missing) { return Response.status(Status.BAD_REQUEST).build(); }"
        body, (branch,) = self.branch(f"class Resource {{ Response handle() {{ {rule} }} }}")
        kind, effects, action = identify(branch)
        conditions, _ = ancestry(branch, body)
        topic = Topic({"name": "handle"}, "Resource", kind, branch, conditions, effects,
                      canonical(conditions, action), [])
        graph = {"repository": "https://example.org/source.git", "commit": "a" * 40}
        evidence = [{"evidence_id": key, "file_path": "Resource.java", "start_line": 1,
                     "end_line": 1, "code": rule} for key in ("rule", "entry-context")]

        return build_records(graph, topic, evidence, task)

    def test_pilot_triplets_share_identity_and_evidence(self):
        qa = self.pilot_records("business_qa")
        design = self.pilot_records("architecture_design")
        self.assertEqual(len({row["record_id"] for row in qa + design}), 6)
        self.assertEqual(len({row["group_id"] for row in qa + design}), 1)
        self.assertNotEqual(qa[0]["question_id"], design[0]["question_id"])
        for triplet in (qa, design):
            self.assertEqual([row["language"] for row in triplet], ["zh-CN", "en", "hi"])
            self.assertEqual(len({row["question_id"] for row in triplet}), 1)
            self.assertEqual(len({row["input"] for row in triplet}), 3)
            self.assertEqual([row["evidence"] for row in triplet], [triplet[0]["evidence"]] * 3)
            self.assertRegex(triplet[0]["input"], r"[\u4e00-\u9fff]")
            self.assertTrue(triplet[1]["input"].isascii())
            self.assertRegex(triplet[2]["input"], r"[\u0900-\u097f]")

    def check_pilot_trace(self, task, trace_field):
        for record in self.pilot_records(task):
            with self.subTest(language=record["language"]):
                validate_record(record)
                row = deepcopy(record)
                del row["output"][trace_field]
                with self.assertRaises(ValidationError):
                    validate_record(row)

                row = deepcopy(record)
                step = row["output"][trace_field][0]
                del step["evidence_ids"]
                with self.assertRaises(ValidationError):
                    validate_record(row)
                step["evidence_ids"] = []
                with self.assertRaises(ValidationError):
                    validate_record(row)
                step["evidence_ids"] = ["unknown"]
                with self.assertRaisesRegex(ValueError, "Unknown evidence reference"):
                    validate_record(row)

    def test_generated_business_trace_requires_evidence(self):
        self.check_pilot_trace("business_qa", "reasoning_trace")

    def test_generated_design_trace_requires_evidence(self):
        self.check_pilot_trace("architecture_design", "design_trace")

    def test_generated_rules_reject_mismatched_source(self):
        source = {"repo_url": "https://example.org/java.git", "commit_sha": "a" * 40}
        path = Mock()
        for altered in (source | {"repo_url": "https://example.org/other.git"},
                        source | {"commit_sha": "b" * 40}):
            path.read_text.return_value = json.dumps({"schema_version": 1, "source": altered, "rules": []})
            with self.assertRaisesRegex(ValueError, "repository or commit differs"):
                read_design_rules(path, source, {}, None)

    def test_generated_rules_reject_unknown_anchor(self):
        source = {"repo_url": "https://example.org/java.git", "commit_sha": "a" * 40}
        path = Mock()
        path.read_text.return_value = json.dumps({"schema_version": 1, "source": source,
                                                 "rules": [{"anchor": {"method_id": "unknown"}}]})
        with self.assertRaisesRegex(ValueError, "differs from current source discovery"):
            read_design_rules(path, source, {}, None)

    def test_primary_operation_beats_preparatory_lookup(self):
        examples = (
            ("InvoiceItemResource", "getTags", "getAccountById", "getTags", "super.getTags(id)"),
            ("SubscriptionResource", "uncancelSubscriptionPlan", "getEntitlementForId",
             "uncancelEntitlement", "current.uncancelEntitlement(properties, context)"),
            ("AccountResource", "deleteAccountTags", "getAccountById", "deleteTags", "super.deleteTags(id, tags)"),
        )
        for resource, method, setup, action, expression in examples:
            with self.subTest(method=method):
                lookup = Topic({"name": method}, resource, "workflow-call", None, (), (("delegate", setup),),
                               "lookup", [], {"name": setup}, result=("bind", "target"))
                operation = Topic({"name": method}, resource, "workflow-call", None, (), (("delegate", expression),),
                                  "operation", [], {"name": action})
                self.assertLess(business_priority((operation, 2)), business_priority((lookup, 1)))
        for index, subject in enumerate(("账户标签", "account tags", "खाते के टैग")):
            self.assertIn(subject, localized_scenario(operation, index))

    def test_schedule_selectors_share_the_same_design_operation(self):
        variants = []
        for suffix, field in (("ById", "transactionId"), ("ByExternalKey", "externalKey")):
            method = {"name": "cancelScheduledPaymentTransaction" + suffix}
            call = {"name": "cancelScheduledPaymentTransaction", "receiver_type": "PaymentApi"}
            topic = Topic(method, "PaymentResource", "workflow-call", None, (), (("delegate", "paymentApi.cancel()"),),
                          suffix, [], call, arguments=(field,))
            rule = {"category": "schedule-cancel", "scope_fields": [field]}
            variants.append((design_operation(topic, rule["category"]), design_semantics(topic, rule)))
        self.assertEqual(variants[0], variants[1])

    def workflow_fixture(self, java, resource, operation, receivers):
        body, _ = self.branch(java)
        method = {"name": operation, "owner": f"demo.{resource}",
                  "source": {"path": "Fixture.java", "fragment_ids": ["a"]}}
        calls = []
        for node in nodes(body):
            if node.type != "method_invocation":
                continue
            name = f(node, "name")
            value = name.text.decode()
            location = {"path": "Fixture.java", "line": name.start_point.row + 1,
                        "column": name.start_point.column + 1, "fragment_ids": ["a"]}
            calls.append({"name": value, "source": location, "receiver_type": receivers.get(value)})
        return body, method, calls

    def test_payment_switch_records_three_business_dispatches(self):
        body, method, calls = self.workflow_fixture("""
            class PaymentResource {
                Response createComboPayment() {
                    switch (transactionType) {
                        case AUTHORIZE: result = paymentApi.createAuthorizationWithPaymentControl(); break;
                        case PURCHASE: result = paymentApi.createPurchaseWithPaymentControl(); break;
                        case CREDIT: result = paymentApi.createCreditWithPaymentControl(); break;
                        default: return Response.status(Status.PRECONDITION_FAILED).build();
                    }
                    return createPaymentResponse(result);
                }
            }
        """, "PaymentResource", "createComboPayment", {})
        (topic, _), = switch_dispatch(method, body, calls, ["a"])
        for language in ("zh-CN", "en", "hi"):
            _, output = switch_qa(topic, language)
            for value, call in zip(("AUTHORIZE", "PURCHASE", "CREDIT"), ("Authorization", "Purchase", "Credit")):
                self.assertTrue(any(value in step["conclusion"] and f"create{call}WithPaymentControl" in step["conclusion"]
                                    for step in output["reasoning_trace"]))
            self.assertNotIn("createPaymentResponse", output["answer"])
            self.assertIn("412", output["answer"])

    def test_audit_history_ignores_response_formatting_call(self):
        body, method, calls = self.workflow_fixture("""
            class AccountResource {
                Response getAccountAuditLogsWithHistory() {
                    final List history = accountUserApi.getAuditLogsWithHistoryForId(id);
                    return Response.status(Status.OK).entity(getAuditLogsWithHistory(history)).build();
                }
            }
        """, "AccountResource", "getAccountAuditLogsWithHistory",
            {"getAuditLogsWithHistoryForId": "AccountUserApi", "getAuditLogsWithHistory": "AccountResource"})
        topics = list(workflow_calls({"methods": {}}, {"kind": "http"}, method, body, calls))
        self.assertEqual([topic.call["name"] for topic, _ in topics], ["getAuditLogsWithHistoryForId"])

    def test_compound_blocking_state_scenario_retains_owner_and_facet(self):
        topic = Topic({"name": "addBundleBlockingState"}, "BundleResource", "workflow-call", None, (),
                      (("delegate", "addBlockingState(json, bundle.getAccountId(), id)"),), "blocking", [],
                      {"name": "addBlockingState"})
        for idx, phrase in enumerate(("给已有服务包添加阻断状态", "add a blocking state to an existing bundle",
                                      "मौजूदा सेवा बंडल में ब्लॉकिंग स्टेटस जोड़ना")):
            self.assertIn(phrase, localized_scenario(topic, idx))

    def test_scenario_uses_the_business_object_rather_than_its_selector(self):
        examples = (
            ("CatalogResource", "getProductForSubscriptionAndDate", "event.getNextProduct()",
             ("指定日期的订阅对应的产品", "the subscription's product for a specified date", "सदस्यता से संबंधित उत्पाद")),
            ("OverdueResource", "uploadOverdueConfigXmlOriginal", "api.uploadOverdueConfig(overdueXML)",
             ("上传逾期配置 XML", "upload overdue configuration XML", "बकाया नीति का कॉन्फ़िगरेशन XML")),
            ("InvoicePaymentResource", "createChargebackReversal", "paymentApi.createChargebackReversal(id)",
             ("撤销已有拒付", "reverse an existing chargeback", "मौजूदा चार्जबैक को उलटना")),
            ("AccountResource", "getBlockingStateAuditLogsWithHistory", "api.getAuditLogsWithHistoryForId(id)",
             ("读取阻断状态审计历史", "read blocking state audit history", "ब्लॉकिंग स्टेटस के ऑडिट इतिहास")),
        )
        for resource, method, call, phrases in examples:
            with self.subTest(entry=method):
                topic = Topic({"name": method}, resource, "workflow-call", None, (),
                              (("delegate", call),), call, [], {"name": call.split("(")[0]})
                for idx, phrase in enumerate(phrases):
                    self.assertIn(phrase, localized_scenario(topic, idx))

    def lookup_rules(self, java):
        path, repo, commit = "Fixture.java", "https://example.org/java.git", "a" * 40
        root = Parser(Language(tree_sitter_java.language())).parse(java.encode())
        self.assertFalse(root.root_node.has_error)
        fragment = {"fragment_id": "a", "repository": repo, "commit": commit, "path": path,
                    "start_line": 1, "end_line": len(java.splitlines()), "text": java}
        source = SourceEvidence([], repo, None, {"a": fragment}, commit=commit)
        source.files[path] = java.encode().splitlines(keepends=True)
        graph = {"repository": repo, "commit": commit, "methods": {}}
        topics = []
        for method in (node for node in nodes(root.root_node) if node.type == "method_declaration"):
            name = f(method, "name")
            body = f(method, "body")
            anchor = {"path": path, "line": name.start_point.row + 1, "fragment_ids": ["a"]}
            method_info = {"id": name.text.decode(), "name": name.text.decode(), "owner": "demo.WidgetResource",
                           "source": anchor}
            calls = []
            for node in nodes(body):
                if node.type != "method_invocation" or f(node, "name").text != b"getWidget":
                    continue
                identifier = f(node, "name")
                calls.append({"name": "getWidget", "receiver_type": "demo.WidgetApi",
                              "source": anchor | {"line": identifier.start_point.row + 1,
                                                  "column": identifier.start_point.column + 1}})
            topics.extend(workflow_calls(graph, {"kind": "http"}, method_info, body, calls))
        with TemporaryDirectory() as directory:
            rules, _ = design_rules(graph, source, topics, Path(directory) / "design-rules.json")
        (topic, _, rule), = rules
        return build_records(graph, topic, rule["evidence"], "architecture_design", design_rule=rule), rule

    def test_lookup_projection_distinguishes_formats_within_one_rule(self):
        rows, rule = self.lookup_rules("""
            class WidgetResource {
                @Produces(TEXT_XML)
                Response getWidgetXml(String id) {
                    final Widget widget = widgetApi.getWidget(id);
                    return Response.ok(render(widget)).build();
                }
                @Produces(APPLICATION_JSON)
                Response getWidgetJson(String id) {
                    final Widget widget = widgetApi.getWidget(id);
                    if (widget == null) {
                        return Response.ok(Collections.emptyList()).build();
                    }
                    final List<WidgetJson> results = List.of(new WidgetJson(widget));
                    return Response.ok(results).build();
                }
                @Produces(MediaType.APPLICATION_JSON)
                @ApiResponse(content = @Content(schema = @Schema(implementation = WidgetJson.class)), responseCode = "200")
                Response getWidgetById(String id) {
                    final Widget widget = widgetApi.getWidget(id);
                    if (widget == null) {
                        return Response.status(Status.NOT_FOUND).build();
                    }
                    final WidgetJson result = new WidgetJson(widget);
                    return Response.ok(result).build();
                }
            }
        """)
        self.assertEqual(len({row["question_id"] for row in rows}), 1)
        self.assertTrue(all(row["evidence"] == rows[0]["evidence"] for row in rows))
        contracts = {item["anchor"]["entry"]: item["lookup_response"] for item in (rule, *rule["variants"])}
        self.assertEqual({entry: contract["shape"] for entry, contract in contracts.items()},
                         {"WidgetResource.getWidgetXml": "xml", "WidgetResource.getWidgetJson": "json_array",
                          "WidgetResource.getWidgetById": "json_object"})
        expected = {"getWidgetXml": "X-Lookup-Match: FOUND", "getWidgetJson": "X-Lookup-Match: FOUND",
                    "getWidgetById": "lookupMeta.matchState=FOUND"}
        for row in rows:
            for entry, token in expected.items():
                with self.subTest(entry=entry, language=row["language"]):
                    label = "WidgetResource." + entry
                    self.assertIn(label, row["input"])
                    checks = [check for check in row["output"]["acceptance_checks"] if label in check["scenario"]]
                    self.assertIn(token, checks[0]["expected"])
                    self.assertIn("`includeLookupMeta`", checks[1]["scenario"])
                    self.assertIn("includeLookupMeta=false", checks[2]["scenario"])
                    results = " ".join(check["expected"] for check in checks)
                    self.assertEqual("X-Lookup-Match: EMPTY" in results, entry == "getWidgetJson")
                    self.assertEqual("404" in results, entry == "getWidgetById")
                    self.assertEqual("lookupMeta.matchState=FOUND" in results, entry == "getWidgetById")
                    self.assertEqual(any("widget == null" in check["scenario"] for check in checks),
                                     entry != "getWidgetXml")
        all_evidence = {item["evidence_id"]: item["code"] for item in rows[0]["evidence"]}
        for entry, fragment in (("getWidgetXml", "@Produces(TEXT_XML)"), ("getWidgetJson", "List<WidgetJson>"),
                                ("getWidgetById", "implementation = WidgetJson.class")):
            self.assertTrue(any(fragment in all_evidence[key]
                                for key in contracts[f"WidgetResource.{entry}"]["shape_evidence"]))

    def test_lookup_projection_uses_header_when_http_shape_is_not_established(self):
        rows, rule = self.lookup_rules("""
            class WidgetResource {
                @Produces(APPLICATION_JSON)
                Response getWidget(String id) {
                    final Widget widget = widgetApi.getWidget(id);
                    return serialize(widget);
                }
            }
        """)
        contract = rule["lookup_response"]
        self.assertTrue(contract["http"])
        self.assertEqual(contract["shape"], "unknown")
        output = rows[1]["output"]
        self.assertIn("body shape still needs confirmation", rows[1]["input"])
        self.assertIn("fixed revision's HTTP status", output["acceptance_checks"][0]["scenario"])
        self.assertIn("X-Lookup-Match: FOUND", output["acceptance_checks"][0]["expected"])
        self.assertNotIn("EMPTY", json.dumps(output))

    def test_lookup_projection_does_not_infer_json_from_one_of_multiple_media_types(self):
        rows, rule = self.lookup_rules("""
            class WidgetResource {
                @Produces({APPLICATION_JSON, TEXT_PLAIN})
                Response getWidget(String id) {
                    final Widget widget = widgetApi.getWidget(id);
                    final List<Widget> results = List.of(widget);
                    return Response.ok(results).build();
                }
            }
        """)
        self.assertEqual(rule["lookup_response"]["shape"], "unknown")
        self.assertIn("X-Lookup-Match: FOUND", rows[1]["output"]["acceptance_checks"][0]["expected"])


    def test_call_answer_composes_the_verified_early_return_before_the_call(self):
        for miss, status in (
            ("return Response.status(Status.OK).entity(Collections.emptyList()).build();", "200"),
            ("return Response.status(Status.BAD_REQUEST).build();", "400"),
        ):
            body, method, calls = self.workflow_fixture(f"""
                class CatalogResource {{ Response getAvailableBasePlans() {{
                    final Catalog catalog = catalogApi.getCatalog();
                    if (catalog == null) {{ {miss} }}
                    final List result = catalog.getAvailableBasePlanListings();
                    return Response.status(Status.OK).entity(result).build();
                }} }}
            """, "CatalogResource", "getAvailableBasePlans",
                {"getCatalog": "CatalogApi", "getAvailableBasePlanListings": "Catalog"})
            topic = next(topic for topic, _ in workflow_calls({"methods": {}}, {"kind": "http"}, method, body, calls)
                         if topic.call["name"] == "getAvailableBasePlanListings")
            self.assertEqual([item[0] for item in topic.context], ["setup", "guard"])
            for language in ("zh-CN", "en", "hi"):
                _, output = workflow_qa(topic, language)
                guard, call = output["facts"][:2]
                self.assertIn(f"HTTP {status}", guard["statement"])
                self.assertEqual(guard["evidence_ids"], ["context-2"])
                self.assertIn("catalog.getAvailableBasePlanListings()", call["statement"])
                self.assertEqual(call["evidence_ids"], ["rule"])

    def test_branch_envelope_composes_distinct_opt_in_default_and_failure_fixtures(self):
        body, (branch,) = self.branch("""
            class CatalogResource { Response getAvailableBasePlans() {
                if (catalog == null) { return Response.status(Status.OK).entity(Collections.emptyList()).build(); }
                return Response.status(Status.OK).entity(items).build();
            } }
        """)
        kind, effects, action = identify(branch)
        conditions, _ = ancestry(branch, body)
        topic = Topic({"name": "getAvailableBasePlans"}, "CatalogResource", kind, branch, conditions,
                      effects, action, [])
        graph = {"repository": "https://example.org/source.git", "commit": "a" * 40}
        evidence = [dict(evidence_id=key, file_path="Catalog.java", start_line=1, end_line=1,
                         code=branch.text.decode() + "\n") for key in ("rule", "entry-context")]
        for row in build_records(graph, topic, evidence, "architecture_design"):
            output = row["output"]
            self.assertIn("HTTP 200", output["current_facts"][0]["statement"])
            checks = output["acceptance_checks"]
            self.assertIn("false", checks[0]["scenario"])
            self.assertIn("includeCount=true", checks[1]["scenario"])
            self.assertIn('"returnedCount":0', checks[1]["expected"])
            self.assertIn("includeCount=true", checks[3]["scenario"])
            self.assertNotIn("???", json.dumps(checks, ensure_ascii=False))
            self.assertEqual(len(checks), 4)

    def test_shared_tag_core_groups_distinct_object_scopes_and_deduplicates_aliases(self):
        graph = {"repository": "https://example.org/java.git", "commit": "a" * 40}
        core = {"name": "getTagsForObject", "source": {"path": "Base.java", "line": 202, "column": 43}}
        evidence = [{"evidence_id": key, "file_path": "Fixture.java", "start_line": 1,
                     "end_line": 1, "code": "fixture();\n"} for key in
                    ("rule", "entry", "call-target", "downstream", "object-scope-1")]
        names = (("InvoiceItemResource", "INVOICE_ITEM"), ("InvoicePaymentResource", "PAYMENT"),
                 ("BundleResource", "BUNDLE"), ("TransactionResource", "TRANSACTION"), ("PaymentResource", "PAYMENT"))
        topics, records = [], []
        for resource, value in names:
            topic = Topic({"name": "getTags"}, resource, "workflow-call", None, (),
                          (("delegate", "super.getTags(id)"),), resource, [], {"name": "getTags"},
                          {"name": "getTags", "owner": "demo.Base"}, downstream=core,
                          scope=(("getObjectType", f"ObjectType.{value}", 1, 1),))
            topics.append(topic)
            records.extend(build_records(graph, topic, evidence, "business_qa"))
        self.assertEqual(len({row["group_id"] for row in records}), 1)
        self.assertEqual(len({business_semantics(topic) for topic in topics}), 4)
        self.assertEqual(business_semantics(topics[1]), business_semantics(topics[-1]))
