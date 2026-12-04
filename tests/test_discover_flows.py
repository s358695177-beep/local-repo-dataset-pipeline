import sys
import unittest
from pathlib import Path

import tree_sitter_java
from tree_sitter import Language, Parser

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from source_analysis.discover_flows import JavaModel, find_entries, trace


class FixtureEvidence:
    def location(self, source, node):
        return {"path": source.path, "line": node.start_point.row + 1, "fragment_ids": ["fixture"]}


class FlowDiscoveryTest(unittest.TestCase):
    def build_graph(self, java):
        parser = Parser(Language(tree_sitter_java.language()))
        root = parser.parse(java.encode()).root_node
        self.assertFalse(root.has_error)
        model = JavaModel(FixtureEvidence())
        model.add("demo/src/main/java/Fixture.java", root)
        model.finish()
        model.build_subtypes()
        return trace(model, find_entries(model))

    def test_same_names_and_overloads_resolve_against_receiver_and_signature(self):
        graph = self.build_graph("""
            package demo;
            import jakarta.ws.rs.GET;
            import jakarta.ws.rs.Path;
            import outside.Unknown;
            @Path("/fixture")
            class Resource {
                @GET public void entry(Unknown missing) {
                    final Left left = new Left();
                    final Right right = new Right();
                    left.run(1);
                    right.run("x");
                    missing.run(1);
                    left.run(null);
                    left.choose(1);
                }
            }
            class Left {
                void run(int value) {}
                void run(String value) {}
                void run(Integer value) {}
                void choose(long value) {}
                void choose(Integer value) {}
            }
            class Right {
                void run(int value) {}
                void run(String value) {}
            }
        """)
        entry, = graph["entries"]
        calls = graph["states"][entry["state_id"]]["calls"]
        left, right, unknown, ambiguous, widened = calls
        methods = graph["methods"]
        self.assertEqual(methods[left["target_method_id"]]["owner"], "demo.Left")
        self.assertEqual(methods[left["target_method_id"]]["parameter_types"], ("int",))
        self.assertEqual(methods[right["target_method_id"]]["owner"], "demo.Right")
        self.assertEqual(methods[right["target_method_id"]]["parameter_types"], ("java.lang.String",))
        self.assertEqual(unknown["unresolved_reason"], "receiver_source_missing")
        self.assertEqual(ambiguous["unresolved_reason"], "ambiguous_overload")
        self.assertNotIn("target_method_id", unknown)
        self.assertNotIn("target_method_id", ambiguous)
        self.assertEqual(methods[widened["target_method_id"]]["parameter_types"], ("long",))

    def test_anonymous_callback_follows_only_the_passed_instance(self):
        graph = self.build_graph("""
            package demo;
            import javax.ws.rs.GET;
            import javax.ws.rs.Path;
            import org.killbill.commons.eventbus.Subscribe;
            @Path("/fixture")
            class Resource {
                interface Callback { void run(); }
                @GET public void entry() {
                    final Callback first = new Callback() {
                        public void run() { firstTarget(); }
                    };
                    final Callback second = new Callback() {
                        public void run() { secondTarget(); }
                    };
                    dispatch(first);
                }
                private void dispatch(final Callback callback) { callback.run(); }
                private void firstTarget() {}
                private void secondTarget() {}
                @Subscribe public void onEvent(String event) {}
            }
        """)
        self.assertEqual({entry["kind"] for entry in graph["entries"]}, {"http", "event_bus"})
        entry = next(entry for entry in graph["entries"] if entry["kind"] == "http")
        states = graph["states"]
        dispatch, = states[entry["state_id"]]["calls"]
        callback, = states[dispatch["target_state_id"]]["calls"]
        call, = states[callback["target_state_id"]]["calls"]
        self.assertEqual(graph["methods"][call["target_method_id"]]["name"], "firstTarget")
        self.assertEqual(callback["resolution"], "exact_receiver")
        self.assertNotIn("secondTarget", {method["name"] for method in graph["methods"].values()})

    def test_source_candidates_do_not_confirm_external_dispatch(self):
        graph = self.build_graph("""
            package demo;
            import jakarta.ws.rs.GET;
            import jakarta.ws.rs.Path;
            import outside.Service;
            @Path("/fixture")
            class Resource {
                @GET public void entry(Service service) { service.run(1); }
            }
            class DefaultService implements Service { public void run(int value) {} }
            class Unrelated { public void run(int value) {} }
        """)
        entry, = graph["entries"]
        call, = graph["states"][entry["state_id"]]["calls"]
        self.assertEqual(call["unresolved_reason"], "receiver_source_missing")
        self.assertNotIn("target_state_id", call)
        candidate, = call["source_candidate_method_ids"]
        self.assertEqual(graph["methods"][candidate]["owner"], "demo.DefaultService")

    def test_super_resolves_only_a_unique_compatible_source_signature(self):
        graph = self.build_graph("""
            package demo;
            import jakarta.ws.rs.GET;
            import jakarta.ws.rs.Path;
            import outside.External;
            class Base {
                void getTags(String value, boolean include) {}
                void update(String value) {}
                void update(Integer value) {}
            }
            @Path("/fixture")
            class Resource extends Base {
                @GET public void entry(External outside) {
                    super.getTags(outside.getId(), true);
                    super.update(outside.getId());
                }
            }
        """)
        entry, = graph["entries"]
        calls = {call["name"]: call for call in graph["states"][entry["state_id"]]["calls"]}
        self.assertEqual(calls["getTags"]["resolution"], "unique_super_source_signature")
        self.assertIn("target_state_id", calls["getTags"])
        self.assertNotIn("target_state_id", calls["update"])
