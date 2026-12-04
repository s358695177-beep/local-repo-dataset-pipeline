"""Find and verify source for a natural-language design requirement."""

import hashlib
import json
import re
from pathlib import Path
from types import SimpleNamespace

from .automatic_question_generation import (
    build_records, business_priority, compact, f, rule_anchor, statements, verify_candidate,
)
from data_pipeline.dataset_validation import LANGUAGES
from .design_plan_content import generate_plan, json_response, present_plan, render_design
from .design_rules import infer_mechanism
from source_analysis.design_source_search import ImplementationEvidence, location, top_entries, words
from model_runtime.local_model_client import LocalDesignModel


# Normalize domain terms and their Java spellings into common search terms.
TERMS = {
    "catalog": r"\bcatalog\w*\b|目录|商品目录|कैटलॉग|सूचीपत्र",
    "plan": r"\bplans?\b|套餐|方案查询|प्लान|योजना",
    "phase": r"\bphases?\b|阶段|चरण",
    "product": r"\bproducts?\b|产品|उत्पाद",
    "event": r"\bevents?\b|事件|इवेंट|घटना",
    "subscription": r"\bsubscriptions?\b|订阅|सदस्यता|सब्सक्रिप्शन",
    "start": r"\bstart(?:ed|ing)?\b|开始|起始|शुरू|आरंभ",
    "cancel": r"\bcancel\w*\b|取消|रद्द",
    "account": r"\baccounts?\b|账户|账号|खात[ाे]|अकाउंट",
    "invoice": r"\binvoices?\b|发票|चालान",
    "payment": r"\bpayments?\b|付款|支付|भुगतान",
    "bundle": r"\bbundles?\b|服务包|बंडल",
    "overdue": r"\boverdue\b|逾期|अतिदेय",
    "balance": r"\bbalances?\b|余额|शेष",
    "usage": r"\busage\b|用量|使用量|उपयोग",
    "tag": r"\btags?\b|标签|टैग",
    "audit": r"\baudit\b|审计|ऑडिट",
    "history": r"\bhistor(?:y|ies)\b|历史|इतिहास",
    "id": r"\bid\b|标识符|编号|पहचानकर्ता|आईडी",
    "key": r"\b(?:external )?key\b|外部键|外部键值|कुंजी|एक्सटर्नल की",
    "date": r"\bdates?\b|日期|तारीख|दिनांक",
}
RULE_TERMS = {"event", "start", "cancel", "date"}
DIAGNOSTIC = re.compile(r"diagnostic|machine.readable error|结构化(?:错误|诊断)|诊断|निदान|डायग्नॉस्टिक|संरचित त्रुटि", re.I)
PROJECTION = re.compile(r"metadata|lookupmeta|元数据|मेटाडेटा", re.I)
MISSING = re.compile(r"no .*?(?:match|event)|not found|missing|before .*?start|找不到|没有匹配|未找到|不存在|नहीं मिल|न मिले|पहले", re.I)
ASSIGNMENT = re.compile(r"`?([A-Za-z][\w.]*)\s*=\s*([A-Za-z0-9_.-]+)`?", re.ASCII)
MEDIA_TYPE = re.compile(r"\bapplication/[a-z][a-z0-9.+-]*\b", re.I)
QUERY_PARAMETER = re.compile(r"query (?:parameter|param)\b|查询参数|क्वेरी पैरामीटर", re.I)
ACCEPT_HEADER = re.compile(r"\bAccept\s*(?::|header)|Accept\s*请求头|Accept\s*हेडर", re.I)
OPT_IN = re.compile(r"\b(?:optional|opt[ -]in)\b|可选|选择|仅在|विकल्प", re.I)


def detect_language(raw):
    prose = re.sub(r"`[^`]*`", "", raw)
    chinese = len(re.findall(r"[\u3400-\u9fff]", prose))
    hindi = len(re.findall(r"[\u0904-\u0939]", prose))
    if chinese or hindi:
        return "zh-CN" if chinese >= hindi else "hi"
    if re.search(r"[A-Za-z]", prose):
        return "en"
    raise ValueError("Write requirement in Simplified Chinese, English, or Hindi")


def read_requirement(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Requirement file must be valid UTF-8 JSON: {error}") from error
    if not isinstance(value, dict) or set(value) - {"requirement", "output_languages"}:
        raise ValueError("Requirement file accepts only requirement and optional output_languages")
    raw = value.get("requirement")
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("requirement must be a nonempty string")
    raw = raw.strip()
    language = detect_language(raw)
    languages = value.get("output_languages", [language])
    if (not isinstance(languages, list) or not languages
            or any(item not in LANGUAGES for item in languages) or len(set(languages)) != len(languages)):
        raise ValueError("output_languages must be a nonempty list of unique values from zh-CN, en, hi")
    return {"requirement": raw, "input_language": language, "output_languages": languages}


def concepts(value):
    words = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", value)
    return {key for key, pattern in TERMS.items() if re.search(pattern, words, flags=re.I)}


def locate(topics, raw):
    requested = concepts(raw)
    matches = []
    wants_diagnostics = bool(DIAGNOSTIC.search(raw))
    wants_projection = bool(PROJECTION.search(raw))
    for topic, line in topics:
        is_rejection = (not topic.call and topic.effects and topic.effects[0][0] == "response"
                        and 400 <= int(topic.effects[0][1]) < 500)
        is_lookup = (topic.call and business_priority((topic, line))[0] < 2
                     and infer_mechanism(topic) == "projection" and topic.handler_outcome and topic.handler_outcome[0])
        if not (is_rejection and wants_diagnostics or is_lookup and wants_projection):
            continue
        operation = concepts(topic.label + " " + (topic.call["name"] if topic.call else ""))
        arguments = concepts(" ".join(" ".join(map(str, item)) for item in topic.arguments))
        rule = concepts(compact(topic.branch)) if is_rejection else set()
        matched = requested & (operation | arguments | rule)
        identity = re.search(r"\b(?:" + re.escape(topic.label) + r"|" + re.escape(topic.method["name"]) + r")\b", raw)
        if not identity and not matched - {"id", "key", "date", "start", "cancel"}:
            continue
        score = 4 * len(requested & operation) + 2 * len(requested & arguments)
        score += 5 * len(requested & rule & RULE_TERMS)
        if is_rejection and MISSING.search(raw) and re.search(r"==\s*null", compact(topic.branch)):
            score += 1
        if is_lookup:
            score -= len(operation - requested)  # Prefer a directly requested object over e.g. its audit history.
        if identity:
            score += 30
        matches.append((score, topic, line, "diagnostics" if is_rejection else "projection"))
    matches.sort(key=lambda item: (-item[0], item[1].label, item[2]))
    locations = [{"entry": topic.label, "file_path": topic.method["source"]["path"], "line": line,
                  "category": category, "score": score}
                 for score, topic, line, category in matches[:5]]
    return matches, locations


def parse_contract(raw, topic, category, evidence):
    assignments = dict(ASSIGNMENT.findall(raw))
    flags = [(name, value.lower()) for name, value in assignments.items()
             if "." not in name and value.lower() == "true"]
    media = list(dict.fromkeys(MEDIA_TYPE.findall(raw)))
    if len(flags) > 1 or len(media) > 1:
        raise ValueError("Use one opt-in parameter and at most one requested response media type")
    flag = "=".join(flags[0]) if flags else None
    if category == "projection":
        extra = [(name, value) for name, value in assignments.items() if "." in name]
        if len(extra) > 1 or media or (set(assignments) - {name for name, _ in flags + extra}):
            raise ValueError("Lookup metadata supports one opt-in parameter and one field=value contract")
        return {"kind": category, "switch": flag or "includeLookupMeta=true",
                "field": "=".join(extra[0]) if extra else "lookupMeta.matchState=FOUND"}

    source = evidence[0]["code"]
    status = int(topic.effects[0][1])
    requested_status = {int(item) for item in re.findall(r"\bHTTP\s+(\d{3})\b", raw, flags=re.I)}
    if requested_status and requested_status != {status}:
        raise ValueError(f"Requested HTTP status conflicts with the evidenced HTTP {status} at this return")
    existing_media = re.search(r'\.type\(\s*"([^"]+)"\s*\)', source)
    existing_body = bool(re.search(r"\.entity\(", source))
    if set(assignments) - {name for name, _ in flags} - {"code", "field"}:
        raise ValueError("Diagnostics supports one Boolean opt-in and optional code= and field= values")
    guard = " / ".join(topic.conditions)
    signal = re.search(r"\b([A-Za-z_]\w*)\s*==\s*null\b", guard)
    reason = (re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", signal[1]).upper() + "_MISSING"
              if signal else "REJECTED_BY_" + re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", topic.method["name"]).upper())
    fields = [("code", assignments.get("code", reason))]
    if "field" in assignments:
        fields.append(("field", assignments["field"]))
    flag = flag or ("includeDiagnostics=true" if QUERY_PARAMETER.search(raw) else None)
    if flag and ACCEPT_HEADER.search(raw):
        raise ValueError("Specify a query opt-in or an Accept header, or clarify which should control the diagnostic")
    return {"kind": category, "status": status, "legacy_media": existing_media[1] if existing_media else None,
            "legacy_entity": existing_body, "switch_kind": "query" if flag else "accept",
            "switch": flag or "Accept: " + (media[0] if media else "application/problem+json"),
            "media": media[0] if media else "application/json" if flag else "application/problem+json",
            "fields": dict(fields)}


def add_diagnostic_controls(source, topic, topics, evidence, contract):
    path = evidence[0]["file_path"]
    node = topic.branch.parent
    while node is not None and node.type != "method_declaration":
        node = node.parent
    if node is not None:
        modifiers = next((child for child in node.named_children if child.type == "modifiers"), None)
        if modifiers is not None:
            produces = next((child for child in modifiers.named_children if compact(child).startswith("@Produces(")), None)
            if produces is not None:
                first, last = produces.start_point.row + 1, produces.end_point.row + 1
                ids = source.fragment_ids_for(path, first, last)
                if ids:
                    evidence.append(source.extract("route-media", path, first, last, ids, "fixed_commit_route_media"))
                    contract["route_produces"] = compact(produces)
    others = [(other, start) for other, start in topics
              if other.method["id"] == topic.method["id"] and other.branch != topic.branch
              and not other.call and other.effects and other.effects[0][0] == "response"]
    if others:
        other, start = min(others, key=lambda item: abs(item[1] - evidence[0]["start_line"]))
        evidence.append(source.extract("other-response", path, start, other.branch.end_point.row + 1,
                                       other.fragment_ids, "fixed_commit_other_branch"))
        contract["other_response"] = {"status": int(other.effects[0][1]), "conditions": list(other.conditions)}
    tail = statements(topic.branch.parent)
    if tail and tail[-1].type == "return_statement" and "Response.status(Status.OK)" in compact(tail[-1]):
        start, end = tail[-1].start_point.row + 1, tail[-1].end_point.row + 1
        ids = source.fragment_ids_for(path, start, end)
        if ids:
            evidence.append(source.extract("success-response", path, start, end, ids, "fixed_commit_success_return"))


def find_implementation(graph, source, topics, request, report, model):
    raw = request["requirement"]
    recognized, branch_locations = locate(topics, raw)
    ranked, query = top_entries(graph, raw, request.get("search_terms", ()),
                                prefer_method_terms="search_terms" in request)
    if recognized:
        report["requirement_candidates"] = branch_locations
        score, topic, start, category = recognized[0]
        if len(recognized) > 1 and recognized[1][0] == score:
            choices = " | ".join(f"{item['entry']} {item['file_path']}:{item['line']}"
                                 for item in branch_locations if item["score"] == score)
            raise ValueError(f"Ambiguous source location. Describe the specific object, trigger or identifier. {choices}")
        anchor = rule_anchor(topic, start)
        entry = next(item for item in graph["entries"] if item["method_id"] == topic.method["id"])
        evidence = verify_candidate(source, topic, start, "architecture_design")
        contract = None
        if OPT_IN.search(raw) and (category == "diagnostics"
                                  or any(item["evidence_id"] == "lookup-flow" for item in evidence)):
            try:
                contract = parse_contract(raw, topic, category, evidence)
            except ValueError as error:
                report["legacy_contract_note"] = str(error)
        if contract and category == "diagnostics":
            add_diagnostic_controls(source, topic, topics, evidence, contract)
        query |= words(topic.label + " " + " ".join(topic.conditions))
        return topic, start, anchor, category, evidence, contract, entry, query

    report["requirement_candidates"] = [location(item) for item in ranked[:8]]
    if not ranked:
        normalized = json_response(model.ask("retrieval_terms", "Extract English domain objects and the existing "
                                             "operation to locate in Java. Ignore the proposed new features. "
                                             'Return JSON {"terms":["noun","operation"]}.',
                                             {"requirement": raw}, max_new_tokens=120))
        terms = normalized.get("terms", []) if isinstance(normalized, dict) else []
        if isinstance(terms, list) and all(isinstance(term, str) for term in terms):
            ranked, query = top_entries(graph, raw, words(" ".join(terms)))
            report["requirement_candidates"] = [location(item) for item in ranked[:8]]
            report["normalized_search_terms"] = terms
    if not ranked:
        raise ValueError("No indexed entry matched. Describe the operation and business object, or supply a route or symbol.")
    score, entry, method, label = ranked[0]
    if len(ranked) > 1 and score - ranked[1][0] < .5:
        candidates = [location(item) for item in ranked[:5] if score - item[0] < .5]
        choices = " | ".join(f"{item['entry']} {item['file_path']}:{item['line']}" for item in candidates)
        raise ValueError(f"Ambiguous source location. Specify which route or business operation to change. {choices}")
    evidence = [ImplementationEvidence(graph, source).method(method, "entry", "fixed_commit_entry_body")]
    site = method["source"]
    anchor = {"method_id": method["id"], "entry": label, "file_path": site["path"], "start_line": site["line"],
              "end_line": evidence[0]["end_line"]}
    topic = SimpleNamespace(label=label, signature=method["id"], downstream=None)
    return topic, site["line"], anchor, "model_design", evidence, None, entry, query


def generate_requirement(graph, source, topics, request, report, *, adapter=None, model_paths=None):
    raw = request["requirement"]
    report["model_backend"] = {"run_dir": report["output"]}
    backend = report["model_backend"]
    report["requirement_phase"] = "model_startup"
    with LocalDesignModel(backend, adapter=adapter, model_paths=model_paths) as model:
        report["requirement_phase"] = "source_retrieval"
        topic, start, anchor, category, evidence, contract, entry, query = find_implementation(
            graph, source, topics, request, report, model)
        reader = ImplementationEvidence(graph, source)
        trace, gaps = reader.follow(entry, query, evidence)
        response_type = reader.response_type(evidence[0])
        if response_type:
            evidence.append(response_type)
        report["requirement_match"] = {"anchor": anchor, "category": category, "implementation_trace": trace,
                                       "unresolved_calls": gaps,
                                       "evidence_locations": [{key: item[key] for key in (
                                           "evidence_id", "file_path", "start_line", "end_line")} for item in evidence]}
        report["requirement_phase"] = "design_generation"
        languages = request["output_languages"]
        protected = ({language: render_design(topic, language, contract, {item["evidence_id"] for item in evidence})[1]
                      for language in set(languages) | {"en"}} if contract else {})
        plan = generate_plan(model, raw, evidence, trace, protected.get("en"))
        report["design_composition"] = ("verified_compatibility_with_local_model_preview" if protected
                                        else "local_model_design_and_acceptance")
        report["model_called"] = True
        plan_file = Path(report["output"]) / "requirement-plan.json"
        plan_file.write_text(json.dumps({"plan": plan, "evidence": evidence}, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
        report["canonical_plan_file"] = plan_file.name
        report["requirement_phase"] = "localization"
        prompts, outputs = {}, {}
        for language in languages:
            prompt, output = present_plan(model, plan, language, compatibility=protected.get(language))
            prompts[language] = raw if language == request["input_language"] else prompt
            outputs[language] = output
        backend["status"] = "succeeded"
    report["requirement_phase"] = "record_assembly"
    signature = json.dumps([graph["repository"], graph["commit"], anchor, raw], sort_keys=True, ensure_ascii=False)
    rule_id = "requirement." + hashlib.sha256(signature.encode()).hexdigest()[:20]
    rule = {"rule_id": rule_id, "category": category, "anchor": anchor, "contract": contract, "plan": plan,
            "requirement": prompts, "evidence": evidence}
    task = "architecture_design"
    rows = build_records(graph, topic, evidence, task, design_rule=rule, design_outputs=outputs)
    selected = {"question_id": rows[0]["question_id"], "group_id": rows[0]["group_id"], "task_type": task,
                "entry": topic.label, "record_ids": {row["language"]: row["record_id"] for row in rows},
                "design_rule_id": rule_id, "evidence": [source.locations[item["evidence_id"]] for item in evidence]}
    report["requirement_match"].update(rule_id=rule_id, contract=contract)
    report["requirement_phase"] = "completed"
    report.update(generation="source_verified_local_model_design", acceptance="pending_human_review",
                  counts={"business_qa": {"passed": 0, "shortfall": 0}, task: {"passed": 1, "shortfall": 0}},
                  totals={"independent_questions": 1, "record_count": len(rows),
                          "language_records": dict.fromkeys(languages, 1)},
                  verification={"schema_and_references": len(rows), "fixed_commit_evidence_spans": len(evidence)},
                  selected=[selected], design_rules_file="design-rules.json")
    return {"business-qa.jsonl": [], "architecture-design.jsonl": rows}, [(topic, start, rule)]
