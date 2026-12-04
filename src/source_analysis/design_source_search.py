"""Find source entry points and verify implementation evidence for designs and offline answers."""

import math
import re
import subprocess
from collections import Counter, deque

from .discover_flows import Language, Parser, f, nodes, tree_sitter_java


STOP = set("""a an and are as at be before by caller can change clients code compatible current default
design do does existing for from give have how in is it let new of on optional or original present
preserve response result return should so support that the their this to use want what when with without
api context http java jaxrs resource void string boolean response json object org billing killbill
get final info public status build entity see parameter operation dry run execute""".split())
SYNONYMS = {
    "plugins": "plugin", "extension": "plugin", "extensions": "plugin", "catalogue": "catalog",
    "emails": "email", "mail": "email", "address": "email", "addresses": "email",
    "attach": "add", "attaching": "add", "append": "add", "register": "add",
    "modify": "update", "edit": "update", "updates": "update", "updating": "update",
    "change": "update", "fetch": "read", "retrieve": "read", "lookup": "read", "query": "read",
    "get": "read", "look": "read", "read": "read", "reading": "read", "fetching": "read",
    "listing": "read", "list": "read", "lists": "read",
    "definitions": "definition", "fields": "field", "items": "item", "names": "name",
    "describe": "description", "cancelled": "cancel", "canceled": "cancel",
    "diagnostic": "diagnostics", "committed": "commit", "retrying": "retry",
}


def words(text):
    text = re.sub(r"([A-Z]+)([A-Z][a-z])|([a-z0-9])([A-Z])",
                  lambda m: f"{m[1] or m[3]} {m[2] or m[4]}", text)
    return {word for raw in re.findall(r"[a-z][a-z0-9]+", text.lower())
            if (word := SYNONYMS.get(raw, raw)) not in STOP}


def top_entries(graph, text, search_terms=(), *, prefer_method_terms=False):
    primary_text = re.split(r"[,.;]\s+(?:add|support|let|provide|expose|allow|require)\b|\bshould\b", text,
                            maxsplit=1, flags=re.I)[0]
    primary = words(primary_text) | set(search_terms)
    query = primary | words(text)
    documents = []
    for entry in graph["entries"]:
        method = graph["methods"][entry["method_id"]]
        if method["source_set"] != "production":
            continue
        name = method["name"]
        owner = method["owner"].rsplit(".", 1)[-1]
        operation = words(name + " " + str(entry.get("method_path_expression", "")))
        domain = words(owner)
        documents.append((entry, method, operation, domain, f"{owner}.{name}"))
    frequency = Counter(word for _, _, operation, domain, _ in documents for word in operation | domain)
    weight = {word: math.log(1 + len(documents) / (1 + frequency[word])) for word in query}
    matches = []
    for entry, method, operation, domain, label in documents:
        covered = query & (operation | domain)
        explicit = bool(re.search(r"(?<![\w.])(?:" + re.escape(label) + r"|" + re.escape(method["name"])
                                  + r")(?!\w)", text))
        if not explicit and (len(covered) < 2 or not covered - {"read", "update", "add", "delete", "id"}):
            continue
        score = 100 if explicit else 0
        score += sum(weight[word] * (3 if word in operation else 2) * (1 if word in primary else .25)
                     for word in covered)
        if prefer_method_terms:
            # A term in a route suffix can also describe the inverse action
            # (for example an undo route). Prefer terms in the actual method name.
            score += sum(weight[word] for word in primary & words(method["name"]))
        if domain and domain <= primary:
            score += 2
        if operation and operation <= primary:
            score += 2
        score -= 1.1 * len((operation & {"audit", "history", "email", "tag", "bundle", "invoice", "pagination",
                                        "description", "account", "payment", "plugin", "configuration",
                                        "validation", "all"}) - primary)
        if "single" in primary and re.search(r"/\{\w+", str(entry.get("method_path_expression", ""))):
            score += 2
        matches.append((round(score, 3), entry, method, label))
    matches.sort(key=lambda item: (-item[0], item[3], item[2]["source"]["line"]))
    return matches, query


def location(match):
    score, _, method, label = match
    return {"entry": label, "file_path": method["source"]["path"], "line": method["source"]["line"], "score": score}


class ImplementationEvidence:
    def __init__(self, graph, source):
        self.graph = graph
        self.source = source
        self.parser = Parser(Language(tree_sitter_java.language()))
        self.declarations = {}

    def method(self, method, identifier, provenance):
        site = method["source"]
        path = site["path"]
        if path not in self.declarations:
            data = subprocess.check_output(self.source.git + ["show", f"{self.source.commit}:{path}"])
            root = self.parser.parse(data).root_node
            self.declarations[path] = {f(node, "name").start_point.row + 1: node for node in nodes(root)
                                       if node.type == "method_declaration" and not node.has_error}
        declaration = self.declarations[path].get(site["line"])
        first, last = site["line"], site["line"]
        if declaration is not None:
            first = max(declaration.start_point.row + 1, first - 6)
            last = min(declaration.end_point.row + 1, first + 38)
        ids = self.source.fragment_ids_for(path, first, last)
        if not ids:
            clipped = self.source.load_index()
            covering = [clipped[key] for key in site["fragment_ids"] if key in clipped
                        and clipped[key]["start_line"] <= site["line"] <= clipped[key]["end_line"]]
            if not covering:
                raise ValueError(f"No source fragment covers {path}:{site['line']}")
            fragment = max(covering, key=lambda item: min(last, item["end_line"]) - max(first, item["start_line"]))
            first, last = max(first, fragment["start_line"]), min(last, fragment["end_line"])
            ids = [fragment["fragment_id"]]
        return self.source.extract(identifier, path, first, last, ids, provenance)

    def response_type(self, excerpt):
        names = set(re.findall(r"\b([A-Z][A-Za-z0-9]*(?:Json|Dto))\s*(?=::new|\(|\w)",
                               excerpt["code"]))
        if len(names) != 1:
            return None
        name, = names
        marker = re.compile(r"\b(?:class|record)\s+" + re.escape(name) + r"\b")
        hits = []
        for fragment in self.source.load_index().values():
            if not fragment["path"].endswith(f"/{name}.java"):
                continue
            for line, content in enumerate(fragment["text"].splitlines(), fragment["start_line"]):
                if marker.search(content):
                    hits.append((fragment, line))
        if len({fragment["path"] for fragment, _ in hits}) != 1:
            return None
        fragment, start = max(hits, key=lambda pair: pair[0]["end_line"])
        end = min(start + 40, fragment["end_line"])
        return self.source.extract("response-type", fragment["path"], start, end, [fragment["fragment_id"]],
                                   "fixed_commit_response_type_source")

    def follow(self, entry, query, evidence):
        states, methods = self.graph["states"], self.graph["methods"]
        queue = deque([(entry["state_id"], 0)])
        visited, seen, trace, gaps = set(), {entry["method_id"]}, [], []
        while queue and len(trace) < 3:
            state_id, depth = queue.popleft()
            if state_id in visited or depth > 1:
                continue
            visited.add(state_id)
            calls = states[state_id]["calls"]
            for call in sorted(calls, key=lambda item: -len(words(item["name"]) & query)):
                name = call["name"]
                if name in {"build", "entity", "status", "toString", "getId", "equals", "getLevel"}:
                    continue
                target = call.get("target_method_id")
                if target and call.get("target_state_id") and not call.get("unresolved_reason"):
                    if states[call["target_state_id"]]["method_id"] != target:
                        raise ValueError(f"Call target is inconsistent for {name}")
                    queue.append((call["target_state_id"], depth + 1))
                    relation = "confirmed_target"
                else:
                    candidates = call.get("source_candidate_method_ids", [])
                    if words(name) & (query - {"read", "update", "add"}):
                        gaps.append({"call": name, "reason": call.get("unresolved_reason"),
                                     "site": call["source"], "candidate_locations": [methods[k]["source"] for k in candidates]})
                    if len(candidates) != 1 or not words(name) & (query - {"read", "update", "add"}):
                        continue
                    target, = candidates
                    relation = "source_candidate_runtime_binding_unverified"
                if target in seen or not words(name) & query:
                    continue
                identifier = f"implementation-{len(trace) + 1}"
                seen.add(target)
                evidence.append(self.method(methods[target], identifier, relation))
                trace.append({"evidence_id": identifier, "relationship": relation, "call": name,
                              "site": call["source"]})
                if len(trace) == 3:
                    break
        return trace, gaps[:8]
