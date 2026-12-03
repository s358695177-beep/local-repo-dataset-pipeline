"""Discover source-backed topics and generate business and design questions."""

import hashlib
import json
import re
import subprocess
from collections import Counter
from dataclasses import dataclass
from tempfile import NamedTemporaryFile
from pathlib import Path

import tree_sitter_java
from jsonschema import ValidationError
from tree_sitter import Language, Parser

from dataset_validation import LANGUAGES, validate_record
from discover_flows import COMMENTS, TYPE_NODES, annotations, arguments, f, nodes, text
from design_rules import focus_fields, infer_mechanism
from lookup_response import response_source
from compose_automatic_qa import (
    branch_requirement, condition_text, design_content, design_requirements, localized_scenario,
    projection_requirements, qa_content, switch_qa, words, workflow_design, workflow_qa,
)


STOP = TYPE_NODES | {"lambda_expression", "class_body"}
STATUSES = {"BAD_REQUEST": "400", "NOT_FOUND": "404", "NO_CONTENT": "204", "OK": "200",
            "PRECONDITION_FAILED": "412"}
INFRASTRUCTURE = re.compile(r"(?:Admin|Export|NodesInfo|Plugin|Security|Swagger|Test|Tenant)(?:Resource|Controller)$")


def compact(node):
    return " ".join(text(node).split())


def statements(node):
    if not node:
        return []
    if node.type == "block":
        return [child for child in node.named_children if child.type not in COMMENTS]
    return [node]


def invocation(statement):
    if statement.type != "expression_statement":
        return None
    expression = statement.named_children[0]
    return expression if expression.type == "method_invocation" else None


def assigned_call(statement):
    if statement.type != "expression_statement":
        return None
    expression = statement.named_children[0]
    if expression.type != "assignment_expression" or f(expression, "right").type != "method_invocation":
        return None
    return compact(f(expression, "left")), compact(f(expression, "right"))


@dataclass
class Topic:
    method: dict
    resource: str
    kind: str
    branch: object
    conditions: tuple
    effects: tuple
    signature: str
    fragment_ids: list
    call: dict | None = None
    target: dict | None = None
    event: str | None = None
    arguments: tuple = ()
    result: tuple = ()
    context: tuple = ()
    downstream: dict | None = None
    scope: tuple = ()
    dispatch: tuple = ()
    handler_outcome: tuple = ()
    lookup_missing: tuple = ()
    action_hint: str = ""

    @property
    def label(self):
        return f"{self.resource}.{self.method['name']}"


def ancestry(branch, body):
    conditions = [compact(f(branch, "condition"))]
    start = branch.start_point.row + 1
    ancestor = branch.parent
    while ancestor and ancestor != body:
        if ancestor.type == "if_statement":
            consequence = f(ancestor, "consequence")
            if not consequence.start_byte <= branch.start_byte < consequence.end_byte:
                return None
            conditions.insert(0, compact(f(ancestor, "condition")))
            start = ancestor.start_point.row + 1
        elif ancestor.type in {"for_statement", "enhanced_for_statement", "while_statement",
                               "do_statement", "switch_block_statement_group"}:
            return None
        elif ancestor.type == "catch_clause":
            handler = next((item for item in ancestor.named_children
                            if item.type == "catch_formal_parameter"), None)
            conditions.insert(0, f"catch ({compact(handler)})")
            start = ancestor.start_point.row + 1
        ancestor = ancestor.parent
    return tuple(conditions), start


def identify(branch):
    main, alternative = statements(f(branch, "consequence")), statements(f(branch, "alternative"))
    if len(main) != 1:
        return None
    statement = main[0]
    expression = compact(statement)
    if statement.type == "return_statement":
        status = re.search(r"\bResponse\.status\(Status\.(\w+)\)", expression)
        if not status or status[1] not in STATUSES:
            return None
        name = status[1]
        if name == "OK" and "Collections.emptyList()" in expression:
            return "empty-envelope", (("empty",),), "200-empty"
        if name in {"BAD_REQUEST", "NOT_FOUND", "NO_CONTENT"}:
            return "diagnostics" if name == "BAD_REQUEST" else "early-return", (
                ("response", STATUSES[name], name),), name
    elif statement.type == "throw_statement":
        error = re.search(r"new (\w+)\(ErrorCode\.(\w+)", expression)
        if error:
            return "exception", (("throw", error[1], error[2]),), error[2]
    elif len(alternative) == 1:
        first, second = assigned_call(statement), assigned_call(alternative[0])
        if first and second and first[0] == second[0] and first[1] != second[1]:
            family = "plugin-routing" if "pluginName" in compact(f(branch, "condition")) else first[0]
            return "selection-provenance", (("select", first[1]), ("select", second[1])), family
    else:
        call = invocation(statement)
        if call:
            name = text(f(call, "name"))
            condition = compact(f(branch, "condition"))
            if name.startswith("add") and re.search(r"\bexisting\w*\s*==\s*null", condition):
                return "idempotency", (("call", compact(call)),), name
            if name.startswith(("create", "update", "insert", "verify", "refresh", "tag")):
                return "guarded-call", (("call", compact(call)),), name
    return None


def canonical(conditions, action):
    joined = " && ".join(conditions)
    return re.sub(r"\s+", "", joined) + "|" + action


def workflow_key(label):
    resource, method = label.split(".", 1)
    method = re.sub(r"(?:By(?:ExternalKey|TransactionId|Key)|Paginated|Internal)$", "", method)
    method = re.sub(r"(?:Xml(?:Original)?|Json)$", "", method)
    return f"{resource}.{method}"


def source_group(workflow):
    # Key and number lookups can test distinct identifiers while sharing a holdout group.
    return re.sub(r"By(?:Id|Number|ItemId|Transaction(?:Id|ExternalKey))$", "", workflow)


DEPENDENCY = re.compile(r"(?:Api|Dao|Repository|Service|Dispatcher|Handler|Processor|Notifier)$", re.I)
BUSINESS_CALL = re.compile(r"^(?:get|find|search|build|create|process|complete|capture|refund|void|chargeback|"
                           r"cancel|uncancel|undo|update|add|remove|delete|validate|upload|insert|transfer|"
                           r"consume|commit|pause|resume|trigger|refresh|record|notify|rebalance|setDefault|"
                           r"schedule|dispatch|handle|tag|post|send|rename|compute|save|persist|list|read)")


ACTION_GROUPS = ({"get", "find", "list", "read", "search", "retrieve"}, {"delete", "remove"},
                 {"add", "create", "save", "insert", "persist"}, {"update", "modify", "change"})


def same_action(operation, call):
    first, second = ((words(name) or [name])[0].lower() for name in (operation, call))
    if first == second:
        return True
    return any(first in group and second in group for group in ACTION_GROUPS)


def context_for_call(node, ids, *, spring_mvc=False):
    if node is None:
        return ()
    variables = {text(item) for item in nodes(node) if item.type == "identifier"}
    statement = node
    while statement.parent and statement.parent.type != "block":
        statement = statement.parent
    block = statement.parent
    if not block:
        return ()
    preceding = [item for item in statements(block) if item.end_byte <= statement.start_byte]
    context = []
    for item in preceding:
        if item.type == "local_variable_declaration":
            declaration = next((child for child in item.named_children if child.type == "variable_declarator"), None)
            name = text(f(declaration, "name")) if declaration else ""
            value = f(declaration, "value") if declaration else None
            if name in variables and value and value.type == "method_invocation":
                context.append(("setup", item.start_point.row + 1, item.end_point.row + 1, name, compact(value), ids))
        elif item.type == "if_statement" and node.start_point.row - item.start_point.row <= 22:
            for branch in nodes(item, STOP):
                if branch.type != "if_statement":
                    continue
                operation, premise = identify(branch), ancestry(branch, block)
                if operation is None and spring_mvc:
                    consequence = statements(f(branch, "consequence"))
                    if consequence and consequence[-1].type == "return_statement":
                        value = consequence[-1].named_children
                        if len(value) == 1 and value[0].type == "string_literal":
                            operation = ("early-return", (("view", compact(value[0])),))
                if operation and premise and operation[0] in {"exception", "diagnostics", "early-return", "empty-envelope"}:
                    conditions, start = premise
                    if branch.end_point.row + 1 - start <= 16:
                        context.append(("guard", start, branch.end_point.row + 1, conditions, operation[1][0], ids))
    return tuple(context[-3:])


def downstream_call(graph, call):
    if not call.get("target_state_id"):
        return None
    for step in graph["states"][call["target_state_id"]]["calls"]:
        name = step["name"]
        receiver = (step.get("receiver_type") or "").rsplit(".", 1)[-1]
        object_words = words(name)[1:]
        same_effect = (bool(object_words) and object_words == words(call["name"])[1:]
                       and same_action(call["name"], name))
        if DEPENDENCY.search(receiver) and name != call["name"] and (name.startswith(call["name"]) or same_effect):
            return step
    return None


def object_scope(body, downstream):
    if not downstream or not downstream.get("local_argument_calls"):
        return ()
    owner = body.parent.parent
    scopes = []
    for method in owner.named_children:
        if method.type != "method_declaration" or text(f(method, "name")) not in downstream["local_argument_calls"]:
            continue
        if f(method, "parameters").named_child_count:
            continue
        result = statements(f(method, "body"))
        if len(result) == 1 and result[0].type == "return_statement":
            value = compact(result[0].named_children[0])
            if re.fullmatch(r"[A-Z]\w*\.[A-Z][A-Z_0-9]*", value):
                scopes.append((text(f(method, "name")), value, method.start_point.row + 1,
                               method.end_point.row + 1))
    return tuple(scopes)


def response_step(node, body, call, target, context):
    name = call["name"]
    if re.search(r"^(?:create|build|to|map|render|format|serialize)\w*(?:Response|Json|Dto)$", name):
        return True
    backed_input = any(part[0] == "setup" for part in context)
    parent = node.parent
    while parent and parent != body:
        if parent.type == "method_invocation" and text(f(parent, "name")) in {"entity", "body"}:
            if backed_input and not DEPENDENCY.search(call.get("receiver_type") or ""):
                return True
        parent = parent.parent
    return bool(backed_input and target and re.search(r"(?:Json|Dto)$", target.get("return_type") or ""))


def switch_dispatch(method, body, calls, ids):
    sites = {(call["source"]["line"], call["source"]["column"]): call for call in calls}
    owner = method["owner"].rsplit(".", 1)[-1]
    workflow = workflow_key(f"{owner}.{method['name']}")
    for switch in statements(body):
        if switch.type != "switch_expression" or switch.end_point.row - switch.start_point.row > 26:
            continue
        cases = f(switch, "body")
        selector = compact(f(switch, "condition"))
        if not cases or not selector:
            continue
        dispatch, default = [], None
        for case in (item for item in cases.named_children if item.type not in COMMENTS):
            parts = [item for item in case.named_children if item.type not in COMMENTS]
            if case.type != "switch_block_statement_group" or len(parts) < 2 or parts[0].type != "switch_label":
                break
            label = compact(parts[0])
            if label == "default" and len(parts) == 2 and parts[1].type == "return_statement":
                status = re.search(r"Response\.status\(Status\.(\w+)\)", compact(parts[1]))
                if not status or status[1] not in STATUSES:
                    break
                default = ("response", STATUSES[status[1]], status[1])
                continue
            if len(parts) != 3 or parts[2].type != "break_statement":
                break
            statement = parts[1]
            expression = statement.named_children[0] if statement.type == "expression_statement" else None
            node = f(expression, "right") if expression and expression.type == "assignment_expression" else expression
            if not node or node.type != "method_invocation":
                break
            identifier = f(node, "name")
            call = sites.get((identifier.start_point.row + 1, identifier.start_point.column + 1))
            receiver = f(node, "object")
            if not receiver or not call or not DEPENDENCY.search(call.get("receiver_type") or compact(receiver)):
                break
            dispatch.append((label.removeprefix("case "), f"{compact(receiver)}.{call['name']}"))
        else:
            if len(dispatch) >= 2:
                scope = (selector, tuple(dispatch), default)
                semantic = f"{workflow}|switch|{selector}|{dispatch}"
                yield (Topic(method, owner, "switch-dispatch", switch, (), (), semantic, ids, dispatch=scope),
                       switch.start_point.row + 1)


def lookup_outcome(body, node):
    """Recognize explicit successful empty bodies, never infer one from a nullable value."""
    last_line = body.end_point.row
    first_line = node.start_point.row + 1
    context = (first_line, last_line) if first_line <= last_line <= first_line + 24 else ()
    for statement in nodes(body, STOP):
        if statement.type != "return_statement":
            continue
        expression = compact(statement)
        empty = r"(?:Collections\.empty(?:List|Set|Map)\(\)|(?:List|Set|Map)\.of\(\))"
        if re.search(r"Response\.status\(Status\.OK\)\.entity\(" + empty + r"\)|Response\.ok\(" + empty + r"\)", expression):
            return context, (statement.start_point.row + 1, statement.end_point.row + 1)
    return context, ()


def spring_repository_action(entry, receiver, name):
    if entry.get("framework") != "spring-mvc" or not receiver.endswith("Repository"):
        return ""
    verb = entry.get("http_method")
    if verb == "GET" and name.startswith(("find", "get", "read", "list")):
        return "get"
    if verb in {"POST", "PUT", "PATCH"} and name in {"save", "saveAll", "saveAndFlush", "saveAllAndFlush"}:
        return "save"
    if verb == "DELETE" and name.startswith(("delete", "remove")):
        return "delete"
    return ""


def workflow_calls(graph, entry, method, body, calls):
    owner = method["owner"].rsplit(".", 1)[-1]
    label = f"{owner}.{method['name']}"
    sites = {(site["source"]["line"], site["source"]["column"], site["name"]): site
             for site in calls if site["source"]["path"] == method["source"]["path"]}
    event = method["parameter_types"][0].rsplit(".", 1)[-1] if entry["kind"] == "event_bus" else None
    documented_missing = next(((item.start_point.row + 1, item.end_point.row + 1)
                               for item in annotations(body.parent)
                               if re.search(r'responseCode\s*=\s*"404"', compact(item))), ())
    for node in nodes(body, STOP):
        if node.type != "method_invocation":
            continue
        identifier = f(node, "name")
        name = text(identifier)
        # Discovery records the method name, which can follow a multiline receiver.
        call = sites.get((identifier.start_point.row + 1, identifier.start_point.column + 1, name))
        if call is None:
            continue
        target = graph["methods"].get(call.get("target_method_id")) if call.get("target_state_id") else None
        receiver = (call.get("receiver_type") or "").rsplit(".", 1)[-1]
        local = target and target["owner"] == method["owner"]
        object_node = f(node, "object")
        receiver_expression = compact(object_node) if object_node else ""
        matching_receiver_call = (bool(receiver) and same_action(method["name"], name)
                                  and not receiver.endswith(("Context", "Response")))
        if not BUSINESS_CALL.match(name) or not (DEPENDENCY.search(receiver) or local or receiver_expression == "super"
                                                or DEPENDENCY.search(receiver_expression) or matching_receiver_call):
            continue
        expression = compact(node)
        if len(expression) > 520 or node.end_point.row - node.start_point.row > 12:
            continue
        conditions = []
        statement = node
        parent = node.parent
        while parent and parent != body:
            if parent.type == "if_statement":
                branch = f(parent, "consequence")
                alternate = f(parent, "alternative")
                condition = compact(f(parent, "condition"))
                if branch.start_byte <= node.start_byte < branch.end_byte:
                    conditions.insert(0, condition)
                elif alternate and alternate.start_byte <= node.start_byte < alternate.end_byte:
                    conditions.insert(0, f"!{condition}")
            elif parent.type in {"catch_clause", "for_statement", "enhanced_for_statement", "while_statement",
                                "do_statement", "switch_block_statement_group", "ternary_expression"}:
                # These require an execution premise beyond the call expression.
                break
            if parent.type in {"local_variable_declaration", "expression_statement", "return_statement"}:
                statement = parent
            parent = parent.parent
        if parent != body or any(len(item) > 180 for item in conditions):
            continue
        snippet = statement if statement.end_point.row - statement.start_point.row <= 12 else node
        # Include guards in the verified span when they are present.
        first = snippet.start_point.row + 1
        if conditions:
            parent = snippet.parent
            while parent and parent != body:
                if parent.type == "if_statement":
                    first = parent.start_point.row + 1
                parent = parent.parent
        if snippet.end_point.row + 1 - first > 24:
            continue
        receiver_key = receiver or (target["owner"].rsplit(".", 1)[-1] if target else owner)
        semantic_action = f"{receiver_key}.{name}"
        condition_key = "".join(conditions)
        workflow = workflow_key(label)
        # Normalize selector aliases at the workflow boundary and keep distinct operations/guards.
        signature = f"{workflow}|{semantic_action}|{condition_key}"
        # Call text and resolution describe a source-level dispatch, never an unobserved effect.
        effects = (("delegate", expression),)
        args = tuple(compact(argument) for argument in arguments(node))
        result = ()
        parent = node.parent
        if parent.type == "variable_declarator" and f(parent, "value") == node:
            result = ("bind", compact(f(parent, "name")))
        elif parent.type == "assignment_expression" and f(parent, "right") == node:
            result = ("bind", compact(f(parent, "left")))
        elif parent.type == "return_statement":
            result = ("return",)
        fragment_ids = list(dict.fromkeys(call["source"]["fragment_ids"] + method["source"]["fragment_ids"]
                                         + [identifier for site in calls for identifier in site["source"]["fragment_ids"]]))
        action_hint = spring_repository_action(entry, receiver, name)
        context = context_for_call(node, fragment_ids, spring_mvc=bool(action_hint))
        downstream = downstream_call(graph, call)
        if response_step(node, body, call, target, context):
            continue
        scope = object_scope(body, downstream)
        yield (Topic(method, owner, "workflow-call", snippet, tuple(conditions), effects, signature,
                     fragment_ids, call, target, event, args, result, context, downstream,
                     scope=scope, handler_outcome=lookup_outcome(body, node), lookup_missing=documented_missing,
                     action_hint=action_hint), first)


def gather(graph, source):
    parser = Parser(Language(tree_sitter_java.language()))
    file_methods = {}
    rejects = Counter()
    topics = []
    for entry in graph["entries"]:
        method = graph["methods"][entry["method_id"]]
        resource = method["owner"].rsplit(".", 1)[-1]
        if (entry["kind"] not in {"http", "event_bus"}
                or method["source_set"] != "production"):
            continue
        if INFRASTRUCTURE.fullmatch(resource):
            rejects["scope_excluded_entry"] += 1
            continue
        location = method["source"]
        path = location["path"]
        if path not in file_methods:
            data = subprocess.check_output(source.git + ["show", f"{graph['commit']}:{path}"])
            root = parser.parse(data).root_node
            file_methods[path] = {f(node, "name").start_point.row + 1: node
                                  for node in nodes(root) if node.type == "method_declaration"
                                  and not node.has_error}
        declaration = file_methods[path].get(location["line"])
        if not declaration:
            rejects["method_source_missing"] += 1
            continue
        body = f(declaration, "body")
        state = graph["states"][entry["state_id"]]
        if state["method_id"] != entry["method_id"]:
            raise ValueError(f"Entry state mismatch for {method['id']}")
        ids = list(dict.fromkeys(location["fragment_ids"] + [
            identifier for site in entry["evidence"] + [call["source"] for call in state["calls"]]
            if site["path"] == path for identifier in site["fragment_ids"]
        ]))
        found = False
        for branch in nodes(body, STOP):
            if branch.type != "if_statement":
                continue
            outcome, context = identify(branch), ancestry(branch, body)
            if not outcome or not context:
                continue
            conditions, start = context
            if any(len(condition) > 145 for condition in conditions) or branch.end_point.row + 2 - start > 20:
                rejects["branch_evidence_exceeds_supported_span"] += 1
                continue
            kind, effects, action = outcome
            signature = canonical(conditions, action)
            event = entry.get("event_type") if entry["kind"] == "event_bus" else None
            topics.append((Topic(method, resource, kind, branch, conditions, effects, signature, ids,
                                 event=event), start))
            found = True
        if not found:
            rejects["no_supported_business_branch"] += 1
        topics.extend(switch_dispatch(method, body, state["calls"], ids))
        topics.extend(workflow_calls(graph, entry, method, body, state["calls"]))
    return topics, rejects


def grounded_excerpt(source, topic, start):
    return source.extract("rule", topic.method["source"]["path"], start, topic.branch.end_point.row + 1,
                          topic.fragment_ids, "fixed_commit_entry_branch")


def grounded_context(source, topic, start, *, before=26, after=0, markers=()):
    location = topic.method["source"]
    # Include the handler's setup and branch. Long handlers use the nearest
    # preceding lines that fit the same verified fragment.
    end = topic.branch.end_point.row + 1
    fragment, _ = source.fragment(topic.fragment_ids, start, end)
    first = max(location["line"], fragment["start_line"], start - before)
    last = min(end + after, fragment["end_line"], topic.branch.parent.end_point.row + 1)
    return source.extract("entry-context", location["path"], first, last,
                          [fragment["fragment_id"]], "fixed_commit_entry_context", markers)


def build_records(graph, topic, evidence, task, *, design_rule=None, design_outputs=None):
    workflow = workflow_key(topic.label)
    identity = f"{graph['commit']}\n{topic.signature}"
    if design_rule:
        identity += f"\n{design_rule['rule_id']}"
    core = core_rule(topic)
    group_key = core if core and any(item["evidence_id"] == "downstream" for item in evidence) else source_group(workflow)
    group_identity = f"{graph['repository']}\n{graph['commit']}\n{group_key}"
    group = f"repo.group.{hashlib.sha256(group_identity.encode()).hexdigest()[:20]}"
    question = hashlib.sha256(f"{identity}\n{task}".encode()).hexdigest()[:20]
    question_id = f"repo.qa.{question}"
    common = {
        "schema_version": "1.2.0", "question_id": question_id, "group_id": group,
        "workflow_id": re.sub(r"[^a-z0-9.]", "-", workflow.lower()),
        "task_type": task, "usage": "generated_candidate",
        "source": {"repo_url": graph["repository"], "commit_sha": graph["commit"]},
        "evidence": evidence,
    }
    records = []
    languages = LANGUAGES if design_outputs is None else design_outputs
    for idx, language in enumerate(languages):
        if design_outputs is not None:
            prompt, output = design_rule["requirement"][language], design_outputs[language]
        elif task == "architecture_design":
            if design_rule and topic.call:
                prompt, output = workflow_design(topic, language, design_rule)
            else:
                prompt, output = design_content(topic, language)
                if design_rule:
                    prompt = design_rule["requirement"][language]
        elif topic.dispatch:
            prompt, output = switch_qa(topic, language)
        elif topic.call:
            prompt, output = workflow_qa(topic, language)
        else:
            prompt, output = qa_content(topic, language)
            prompt = f"{localized_scenario(topic, idx)} {prompt}"
        record = {**common, "record_id": f"{question_id}.{language.lower()}", "language": language,
                  "input": prompt, "output": output}
        validate_record(record)
        records.append(record)
    return records


def candidate_order(items, key=lambda item: item[0].resource):
    # Interleave resources so several variants of one endpoint do not dominate.
    groups = {}
    for item in items:
        groups.setdefault(key(item), []).append(item)
    return [items[level] for level in range(max(map(len, groups.values()), default=0))
            for items in groups.values() if level < len(items)]


def business_priority(item):
    topic, _ = item
    if topic.dispatch:
        return (0, -1, 0, 0)
    if not topic.call:
        return (3, 0, 0, 0)
    if topic.action_hint:
        return (1, 0, 0, not topic.result)
    name = topic.call["name"].lower()
    entry = workflow_key(topic.label).split(".", 1)[1].lower()
    matching_operation = name.startswith(entry) or (len(name) >= 7 and entry.startswith(name))
    same_role = same_action(topic.method["name"], topic.call["name"])
    entry_parts = set(words(workflow_key(topic.label).split(".", 1)[1])[1:])
    call_parts = set(words(topic.call["name"])[1:])
    operation_objects = entry_parts & call_parts
    overlap = -len(operation_objects)
    extra = len(call_parts - entry_parts)
    read_entry = (words(topic.method["name"]) or [topic.method["name"]])[0].lower() in ACTION_GROUPS[0]
    if matching_operation or (same_role and operation_objects):
        if not read_entry and topic.context:
            return (0, not any(part[0] == "guard" for part in topic.context), overlap, extra)
        return (1, overlap, extra, not topic.result)
    if same_role and not read_entry and len(topic.context) >= 2:
        # A mutation on a prepared domain object is more informative than its preceding lookup.
        return (0, True, overlap, extra)
    if same_role:
        return (2, overlap, extra, not topic.result)
    return (4, overlap, extra, not topic.result)


def verify_candidate(source, topic, start, task):
    evidence = [grounded_excerpt(source, topic, start)]
    if topic.call:
        location = topic.method["source"]
        evidence.append(source.extract("entry", location["path"], location["line"], location["line"],
                                       location["fragment_ids"], "fixed_commit_entry_signature",
                                       (topic.method["name"],)))
        if topic.target and (task == "business_qa" or topic.downstream):
            target = topic.target["source"]
            evidence.append(source.extract("call-target", target["path"], target["line"], target["line"],
                                           target["fragment_ids"], "static_resolved_call_target",
                                           (topic.target["name"],)))
        if task == "business_qa":
            for index, (_, first, last, _, _, ids) in enumerate(topic.context, 1):
                evidence.append(source.extract(f"context-{index}", topic.method["source"]["path"], first,
                                               last, ids, "fixed_commit_call_precondition"))
        if topic.downstream:
            downstream = topic.downstream["source"]
            evidence.append(source.extract("downstream", downstream["path"], downstream["line"], downstream["line"],
                                           downstream["fragment_ids"], "fixed_commit_resolved_callee_call",
                                           (topic.downstream["name"],)))
        for index, (getter, value, first, last) in enumerate(topic.scope, 1):
            path = location["path"]
            evidence.append(source.extract(f"object-scope-{index}", path, first, last,
                                           source.fragment_ids_for(path, first, last), "fixed_commit_object_scope",
                                           (getter, value)))
        if task == "architecture_design" and infer_mechanism(topic) == "projection":
            context, empty = topic.handler_outcome or ((), ())
            for key, bounds in (("lookup-flow", context), ("empty-success", empty),
                                ("lookup-error-contract", topic.lookup_missing)):
                if bounds:
                    path = location["path"]
                    ids = source.fragment_ids_for(path, *bounds)
                    if ids or key == "empty-success":
                        evidence.append(source.extract(key, path, *bounds, ids, "fixed_commit_lookup_outcome"))
    if task == "architecture_design" and not topic.call:
        evidence.append(grounded_context(source, topic, start, after=6 if topic.kind == "empty-envelope" else 0))
    return evidence


def rule_anchor(topic, start):
    return {"method_id": topic.method["id"], "entry": topic.label,
            "call": topic.call["name"] if topic.call else None,
            "file_path": topic.method["source"]["path"], "start_line": start,
            "end_line": topic.branch.end_point.row + 1,
            "call_line": topic.call["source"]["line"] if topic.call else None,
            "call_column": topic.call["source"]["column"] if topic.call else None}


def design_operation(topic, category):
    if not topic.call:
        return None
    receiver = topic.call.get("receiver_type") or (topic.target or {}).get("owner") or topic.resource
    name = topic.call["name"]
    if category == "projection":
        name = re.sub(r"By(?:Id|Key|ExternalKey|Number|ItemId)$", "", name)
    return source_group(workflow_key(topic.label)), receiver, name, category, allows_empty(topic)


def allows_empty(topic):
    return bool(topic.handler_outcome and topic.handler_outcome[1])


def variant_operation(topic, category):
    operation = design_operation(topic, category)
    return operation[:-1] if operation and category == "projection" else operation


def projection_evidence(source, topic, prefix=""):
    """Use the same route analysis for primary and alternate entry points."""
    method = topic.branch
    while method.type != "method_declaration":
        method = method.parent
    path = topic.method["source"]["path"]
    http, route, returns, errors = response_source(f(method, "body"))
    evidence = []

    def cite(key, node):
        start, end = node.start_point.row + 1, node.end_point.row + 1
        fragment_ids = source.fragment_ids_for(path, start, end)
        if not fragment_ids:
            return None
        key = prefix + key
        evidence.append(source.extract(key, path, start, end, fragment_ids, "fixed_commit_lookup_response"))
        return key

    def guarded(key, node):
        clauses = []
        child, parent = node, node.parent
        while parent != method:
            if parent.type == "if_statement":
                guard = f(parent, "condition")
                anchor = cite(f"{key}-condition-{len(clauses) + 1}", guard)
                if anchor:
                    condition = compact(guard)
                    clauses.append({"condition": f"!{condition}" if child == f(parent, "alternative") else condition,
                                    "evidence_id": anchor})
            child, parent = parent, parent.parent
        return list(reversed(clauses))

    route_id = cite("response-media", route) if route is not None else None
    shape_anchors = [route_id] if route_id else []
    shapes, empty = set(), []
    for index, (shape, node, declaration, schema, is_empty) in enumerate(returns, 1):
        key = f"response-return-{index}"
        returned = cite(key, node)
        if returned and is_empty:
            empty.append({"evidence_id": returned, "shape": shape if route is None or route_id else "unknown",
                          "conditions": guarded(key, node)})
        if is_empty:
            continue
        if returned:
            shape_anchors.append(returned)
        payload = cite(f"response-payload-{index}", declaration) if declaration is not None else None
        if payload:
            shape_anchors.append(payload)
        doc_ids = [cite(f"response-schema-{index}-{i}", item) for i, item in enumerate(schema, 1)]
        shape_anchors.extend(key for key in doc_ids if key)
        complete = (returned and (not route or route_id) and (declaration is None or payload)
                    and all(doc_ids))
        shapes.add(shape if complete else "unknown")

    failures = []
    for index, (status, node, documented) in enumerate(errors, 1):
        key = f"response-error-{index}"
        failure_id = cite(key, node)
        if failure_id:
            failures.append({"status": status, "documented": documented, "evidence_id": failure_id,
                             "conditions": [] if documented else guarded(key, node)})
    shape = next(iter(shapes)) if len(shapes) == 1 else "unknown"
    return {"shape": shape, "http": http, "shape_evidence": shape_anchors,
            "empty": empty, "errors": failures}, evidence


def variant_evidence(source, variant, index):
    anchor = variant["anchor"]
    location = variant["fragment_ids"]
    path = anchor["file_path"]
    start, end = variant.get("lookup_flow") or (anchor["start_line"], anchor["end_line"])
    return source.extract(f"variant-{index}", path, start, end,
                          location, "fixed_commit_alternate_identifier", (anchor["call"],))


def design_rules(graph, source, topics, path):
    provenance = {"repo_url": graph["repository"], "commit_sha": graph["commit"]}
    eligible, seen_call_entries = [], set()
    excluded_non_primary = 0
    for topic, start in sorted(topics, key=business_priority):
        if topic.call and (topic.method["id"] in seen_call_entries
                           or (business_priority((topic, start))[0] >= 2 and not topic.event)):
            excluded_non_primary += 1
            continue
        category = infer_mechanism(topic) if topic.call else (
            topic.kind if topic.kind in {"empty-envelope", "diagnostics", "selection-provenance", "idempotency"} else None)
        if category:
            eligible.append((topic, start, category))
            if topic.call:
                seen_call_entries.add(topic.method["id"])
    by_component = candidate_order(eligible, key=lambda item: (item[2], item[0].resource))
    ranked = candidate_order(by_component, key=lambda item: item[2])
    prepared, anchors, rejected = [], {}, []
    for topic, start, category in ranked:
        anchor = rule_anchor(topic, start)
        key = json.dumps(anchor, sort_keys=True)
        if key in anchors:
            continue
        try:
            evidence = verify_candidate(source, topic, start, "architecture_design")
            response = None
            if category == "projection":
                response, additional = projection_evidence(source, topic)
                evidence.extend(additional)
        except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
            rejected.append({"anchor": anchor, "reason": str(error)})
            continue
        fields = focus_fields(topic.arguments)
        if topic.call:
            requirement = design_requirements(topic, category, fields)
        else:
            prefixes = (" 现有触发条件为 ", " The existing trigger is ", " मौजूदा शर्त है ")
            requirement = {language: branch_requirement(topic, language) + prefixes[idx]
                           + condition_text(topic, language) + ("।" if language == "hi" else ".")
                           for idx, language in enumerate(LANGUAGES)}
        rule_id = "design." + hashlib.sha256(f"{graph['commit']}\n{key}\n{category}".encode()).hexdigest()[:20]
        prepared.append((topic, {"rule_id": rule_id, "category": category, "anchor": anchor,
                                 "scope_fields": fields, "requirement": requirement, "evidence": evidence,
                                 **({"lookup_response": response} if response is not None else {})}))
        anchors[key] = (topic, start)

    # Merge equivalent entry points before selection. Keep each verified selector as a test case.
    merged, by_operation = [], {}
    for topic, rule in prepared:
        operation = variant_operation(topic, rule["category"])
        representative = by_operation.get(operation) if operation else None
        if representative and topic.label != representative["anchor"]["entry"]:
            variants = representative.setdefault("variants", [])
            if all(variant["anchor"]["entry"] != topic.label for variant in variants):
                variant = {"anchor": rule["anchor"], "scope_fields": rule["scope_fields"],
                           "fragment_ids": topic.fragment_ids}
                context = next((item for item in rule["evidence"] if item["evidence_id"] == "lookup-flow"), None)
                if context:
                    variant["lookup_flow"] = [context["start_line"], context["end_line"]]
                    variant["fragment_ids"] = source.fragment_ids_for(context["file_path"], *variant["lookup_flow"])
                index = len(variants) + 1
                representative["evidence"].append(variant_evidence(source, variant, index))
                if rule["category"] == "projection":
                    variant["lookup_response"], additional = projection_evidence(source, topic, f"variant-{index}-")
                    representative["evidence"].extend(additional)
                variants.append(variant)
                continue
        merged.append((topic, rule))
        if operation:
            by_operation.setdefault(operation, rule)

    rules, fingerprints, duplicate_count = [], set(), 0
    for topic, rule in merged:
        if rule["category"] == "projection":
            rule["requirement"] = projection_requirements(rule)
        fingerprint = design_semantics(topic, rule)
        if fingerprint in fingerprints:
            duplicate_count += 1
            for anchor in (rule["anchor"], *(item["anchor"] for item in rule.get("variants", []))):
                anchors.pop(json.dumps(anchor, sort_keys=True))
            continue
        fingerprints.add(fingerprint)
        rules.append(rule | {"semantic_key": fingerprint})

    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent,
                            prefix=".design-rules-", delete=False) as stream:
        staged = Path(stream.name)
        try:
            json.dump({"schema_version": 1, "source": provenance, "rules": rules}, stream,
                      ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.close()
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)

    return read_design_rules(path, provenance, anchors, source), {
        "without_evidence": rejected, "non_primary": excluded_non_primary, "duplicates": duplicate_count}


def read_design_rules(path, provenance, anchors, source):
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["schema_version"] != 1 or data["source"] != provenance:
        raise ValueError("Design rules repository or commit differs from the current Git source")
    verified = []
    for rule in data["rules"]:
        key = json.dumps(rule["anchor"], sort_keys=True)
        if key not in anchors:
            raise ValueError("Design rule anchor differs from current source discovery")
        topic, start = anchors.pop(key)
        if rule["semantic_key"] != design_semantics(topic, rule):
            raise ValueError("Design rule semantic key differs from its source operation")
        evidence = verify_candidate(source, topic, start, "architecture_design")
        if rule["category"] == "projection":
            response, additional = projection_evidence(source, topic)
            if rule["lookup_response"] != response:
                raise ValueError("Lookup response contract does not match verified source")
            evidence.extend(additional)
        for index, variant in enumerate(rule.get("variants", []), 1):
            variant_key = json.dumps(variant["anchor"], sort_keys=True)
            if variant_key not in anchors:
                raise ValueError("Design variant anchor differs from current source discovery")
            other, _ = anchors.pop(variant_key)
            expected_ids = (source.fragment_ids_for(other.method["source"]["path"], *variant["lookup_flow"])
                            if variant.get("lookup_flow") else other.fragment_ids)
            if (variant_operation(other, rule["category"]) != variant_operation(topic, rule["category"])
                    or variant["fragment_ids"] != expected_ids
                    or (variant.get("lookup_flow") and tuple(variant["lookup_flow"]) != other.handler_outcome[0])
                    or tuple(variant["scope_fields"]) != focus_fields(other.arguments)):
                raise ValueError("Design variant has a different underlying operation or selector")
            evidence.append(variant_evidence(source, variant, index))
            if rule["category"] == "projection":
                response, additional = projection_evidence(source, other, f"variant-{index}-")
                if variant["lookup_response"] != response:
                    raise ValueError("Alternate lookup response contract does not match verified source")
                evidence.extend(additional)
        if rule["evidence"] != evidence:
            raise ValueError("Design rule evidence differs from the fixed Git source")
        requirements = rule["requirement"]
        if rule["category"] == "projection" and requirements != projection_requirements(rule):
            raise ValueError("Lookup requirement does not match the verified response contracts")
        if set(requirements) != set(LANGUAGES) or any(not item.strip() for item in requirements.values()):
            raise ValueError("Design rule is missing a localized requirement")
        verified.append((topic, start, rule))
    if anchors:
        raise ValueError("Design rules omit an anchor generated from current discovery")
    return verified


def core_rule(topic):
    if topic.downstream:
        location = topic.downstream["source"]
        return f"{location['path']}:{location['line']}:{location['column']}:{topic.downstream['name']}"
    return None


def business_semantics(topic):
    core = core_rule(topic)
    if core:
        scope = ",".join(item[1] for item in topic.scope)
        return f"{core}|{scope}|{canonical(topic.conditions, '')}"
    if not topic.call:
        return topic.signature
    receiver = (topic.target or {}).get("owner") or topic.call.get("receiver_type") or topic.resource
    return f"{receiver}.{topic.call['name']}"


def design_semantics(topic, rule):
    category = rule["category"]
    if category == "history":
        # Auditing another entity with the same continuation contract is a paraphrase.
        return "history|stable_continuation"
    operation = design_operation(topic, category)
    if operation:
        _, receiver, method, _, empty = operation
        if core_rule(topic):
            return f"{category}|{business_semantics(topic)}|{empty}"
        return f"{category}|{receiver}.{method}|{empty}"
    return f"{category}|{topic.signature}"


def generate_pilot(graph, source, qa_count, design_count, *, topics, scan_rejects, designs, rule_rejects):
    if min(qa_count, design_count) < 0 or qa_count + design_count == 0:
        raise ValueError("Pilot counts must be nonnegative, and at least one must be positive")
    manifest = []
    counts = {}
    datasets = {}
    ranked_business = candidate_order(sorted(topics, key=business_priority), key=lambda item: workflow_key(item[0].label))
    primary, fallback, workflows = [], [], set()
    for topic, start in ranked_business:
        workflow = workflow_key(topic.label)
        queue = fallback if workflow in workflows else primary
        queue.append((topic, start))
        workflows.add(workflow)
    ordered_primary = []
    for tier in range(5):
        ordered_primary.extend(candidate_order([item for item in primary if business_priority(item)[0] == tier]))
    business = [(topic, start, None) for topic, start in (*ordered_primary, *fallback)]
    designs = sorted(designs, key=lambda item: not item[2].get("variants"))
    for task, target, filename, candidates in (
        ("business_qa", qa_count, "business-qa.jsonl", business),
        ("architecture_design", design_count, "architecture-design.jsonl", designs),
    ):
        rows, rejected = [], []
        chosen_workflows = set()
        seen = set()
        for topic, start, rule in candidates:
            if len(chosen_workflows) == target:
                break
            workflow = workflow_key(topic.label)
            if rule:
                workflow = source_group(workflow)
            if rule:
                semantic_key = design_semantics(topic, rule)
            else:
                semantic_key = business_semantics(topic)
            try:
                if not rule and business_priority((topic, start))[0] == 4:
                    raise ValueError("Primary business action is not established by this call")
                if workflow in chosen_workflows or semantic_key in seen:
                    raise ValueError("duplicate_workflow_or_operation")
                evidence = verify_candidate(source, topic, start, task)
                if rule and rule["category"] == "projection":
                    # The rule was rebuilt and verified at load time. Restore its per-entry citations.
                    known = {item["evidence_id"] for item in evidence}
                    evidence = [
                        item if item["evidence_id"] in known else source.extract(
                            item["evidence_id"], item["file_path"], item["start_line"], item["end_line"],
                            source.fragment_ids_for(item["file_path"], item["start_line"], item["end_line"]),
                            "fixed_commit_lookup_response")
                        for item in rule["evidence"]
                    ]
                elif rule:
                    evidence.extend(variant_evidence(source, variant, index)
                                    for index, variant in enumerate(rule.get("variants", []), 1))
                records = build_records(graph, topic, evidence, task, design_rule=rule)
            except (ValueError, KeyError, OSError, subprocess.CalledProcessError, ValidationError) as error:
                rejected.append({"entry": topic.label, "line": start, "reason": str(error),
                                 "kind": "duplicate" if str(error) == "duplicate_workflow_or_operation"
                                 else "evidence_or_record_validation"})
                continue
            rows.extend(records)
            chosen_workflows.add(workflow)
            seen.add(semantic_key)
            manifest.append({"question_id": records[0]["question_id"], "group_id": records[0]["group_id"],
                             "task_type": task, "record_ids": {row["language"]: row["record_id"] for row in records},
                             "entry": topic.label, "workflow": workflow, "component": topic.resource,
                             **({"primary_call": topic.call["name"]} if topic.call else {}),
                             "module": topic.method["source"]["path"].split("/", 1)[0],
                             "entry_kind": "event_bus" if topic.event else "http",
                             "semantic_key": semantic_key, "rule": rule["category"] if rule else topic.kind,
                             **({"core_rule": core_rule(topic)} if core_rule(topic) else {}),
                             **({"design_rule_id": rule["rule_id"]} if rule else {}),
                             "evidence": [source.locations[item["evidence_id"]] for item in evidence]})
        datasets[filename] = rows
        passed = len(chosen_workflows)
        counts[task] = {"requested": target, "generated_candidates": passed + len(rejected), "passed": passed,
                        "rejected": len(rejected), "shortfall": target - passed,
                        "independent_questions": passed,
                        "language_records": dict.fromkeys(LANGUAGES, passed),
                        "rejections": rejected}
    coverage = {}
    for task in counts:
        selected = [item for item in manifest if item["task_type"] == task]
        coverage[task] = {field: dict(Counter(item[field] for item in selected))
                          for field in ("module", "component", "entry_kind", "rule")}
        coverage[task]["evidence_module"] = dict(Counter(
            module for item in selected for module in {
                location["evidence"]["file_path"].split("/", 1)[0] for location in item["evidence"]
            }
        ))
    return datasets, {
        "repository": graph["repository"], "commit": graph["commit"],
        "generation": "deterministic_java_branches_graph_calls_and_workflow_requirements",
        "acceptance": "pending_human_review", "counts": counts, "selected": manifest,
        "model_called": False,
        "totals": {"independent_questions": sum(item["independent_questions"] for item in counts.values()),
                   "record_count": sum(map(len, datasets.values())),
                   "language_records": {
                       language: sum(item["language_records"][language] for item in counts.values())
                       for language in LANGUAGES
                   }},
        "verification": {"schema_and_references": sum(map(len, datasets.values())),
                         "fixed_commit_evidence_spans": sum(len(item["evidence"]) for item in manifest)},
        "source_index_opened": source.index_fragments is not None, "scan_skips": dict(scan_rejects),
        "candidate_pool": {"source_topics": len(topics), "eligible_branches": sum(not topic.call for topic, _ in topics),
                           "graph_call_sites": sum(bool(topic.call) for topic, _ in topics),
                           "normalized_workflows": len({workflow_key(topic.label) for topic, _ in topics}),
                           "design_rules": len(designs),
                           "design_rules_without_evidence": rule_rejects["without_evidence"],
                           "design_non_primary_calls": rule_rejects["non_primary"],
                           "design_semantic_duplicates": rule_rejects["duplicates"]},
        "design_rules_file": "design-rules.json",
        "coverage": coverage,
        "counting": "generated_candidates counts proposals submitted to deduplication and validation",
    }
