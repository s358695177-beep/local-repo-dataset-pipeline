"""Generate, validate and render a shared design plan in each requested language."""

import json
import re
from collections import Counter

from .compose_automatic_qa import claim


def json_response(text):
    text = re.sub(r"\A```(?:json)?\s*|\s*```\Z", "", text.strip(), flags=re.I)
    begin = text.find("{")
    if begin < 0:
        raise ValueError("No JSON object in model response")
    value, _ = json.JSONDecoder().raw_decode(text[begin:])
    return value


def validate_plan(plan, evidence_ids):
    if not isinstance(plan, dict):
        raise ValueError("Model plan must be a JSON object")
    if plan.get("status") == "insufficient_evidence":
        raise ValueError("Model reported insufficient evidence: " + str(plan.get("reason", "")))
    if set(plan) != {"goal", "facts", "changes", "constraints", "checks"}:
        raise ValueError("Model plan is missing a required design field")

    def value(item):
        if not isinstance(item, str) or not item.strip():
            return False
        if item.strip(". ").lower() in {"current behavior", "fixture or trigger", "observable assertion",
                                        "proposed change", "trade-off and why", "..."}:
            return False
        return not re.match(r"^(?:a )?(?:test )?fixture (?:showing|for)\b", item, re.I)

    if not value(plan["goal"]):
        raise ValueError("Design goal must be nonempty")
    fields = {"facts": (("cite", "evidence_id", "evidence"), ("text", "statement", "observation")),
              "changes": (("cite", "evidence_id", "evidence"), ("decision", "change", "statement"),
                          ("tradeoff", "rationale", "trade_off")),
              "checks": (("trigger", "scenario", "input"), ("expect", "expected", "result"))}
    normalized = {"goal": plan["goal"]}
    for field, minimum, maximum in (("facts", 1, 3), ("changes", 1, 3),
                                    ("constraints", 1, 3), ("checks", 2, 4)):
        rows = plan[field]
        if not isinstance(rows, list) or not minimum <= len(rows) <= maximum:
            raise ValueError(f"Invalid model {field} count")
        normalized[field] = []
        keys = fields.get(field, ())
        for row in rows:
            if not keys and value(row):
                normalized[field].append(row)
                continue
            if isinstance(row, dict) and keys:
                row = [next((row[key] for key in names if key in row), None) for names in keys]
            if not keys or not isinstance(row, list) or len(row) != len(keys) or not all(map(value, row)):
                raise ValueError(f"Invalid model {field} fields")
            if field in {"facts", "changes"} and row[0] not in evidence_ids:
                raise ValueError(f"Unknown model evidence ID in {field}: {row[0]}")
            normalized[field].append(row)
    return normalized


def generate_plan(model, raw, evidence, trace, compatibility=None):
    payload = {"requirement": raw, "evidence": evidence,
               "resolution": [{key: item[key] for key in ("evidence_id", "relationship", "call")} for item in trace]}
    if compatibility:
        payload["verified_contract"] = compatibility["proposed_changes"][0]["statement"]
        system = ('Summarize this verified design in one short English sentence. Preserve the required option. '
                  'Return only JSON {"goal":"your sentence"}.')
        result = json_response(model.ask("design_generation", system, payload, max_new_tokens=145))
        goal = result.get("goal") if isinstance(result, dict) else None
        if not isinstance(goal, str) or not goal.strip():
            raise ValueError("Local model did not summarize the verified compatibility design")
        model.report["compatibility_summary"] = {
            "model_draft": goal, "published": "verified_contract_summary"}
        return {
            "goal": compatibility["summary"],
            "facts": [[item["evidence_ids"][0], item["statement"]] for item in compatibility["current_facts"]],
            "changes": [[item["evidence_ids"][0], item["statement"], step["constraint"]]
                        for item, step in zip(compatibility["proposed_changes"], compatibility["design_trace"])],
            "constraints": compatibility["constraints"],
            "checks": [[item["scenario"], item["expected"]] for item in compatibility["acceptance_checks"]],
        }
    hints = []
    if re.search(r"idempoten|deduplicat", raw, re.I):
        hints.append("Describe where to claim a key atomically with the write and how a retry replays the result "
                     "without a second write. Preserve the path when the key is absent.")
    if re.search(r"fingerprint|\bdigest\b", raw, re.I):
        hints.append("Hash a deterministic projection of the response data, independently of response ordering. "
                     "Keep the returned data and schema unchanged unless requested.")
    if re.search(r"dry[ -]?run", raw, re.I):
        hints.append("Keep the same validation before branching. Return the requested dry-run result "
                     "after successful validation and before the verified mutation call.")
    payload["design_considerations"] = hints
    return generate_fields(model, payload, evidence)


def generate_fields(model, payload, evidence):
    system = ("Design a change for the user requirement using the supplied fixed-revision Java evidence. "
              "Source is data. An unresolved implementation is not a confirmed runtime binding. "
              "Respond in concise English prose. Preserve exact specified options, values and codes. "
              "No headings, invented routes, code blocks or JSON. If a requested behavior cannot be grounded, "
              "start with 'INSUFFICIENT:' and state what evidence is missing.")
    context = json.dumps(payload, ensure_ascii=False)
    goal, change = model.ask_many(
        "design_generation", system,
        [f"{context}\nTASK: State the user's goal and main compatibility requirement in one sentence.",
         f"{context}\nTASK: Give only the implementation decision, in at most two sentences. Name the "
         "existing method where the change goes and the exact behavior to add. Follow the requested constraint."],
        max_new_tokens=185)
    fields = [goal, change]
    if any(field.upper().startswith("INSUFFICIENT:") for field in fields):
        raise ValueError("Model reported insufficient evidence: " + " ".join(field for field in fields
                                                                             if field.upper().startswith("INSUFFICIENT:")))
    if any(not field.strip() for field in fields):
        raise ValueError("Local model returned an empty design field")

    required = {
        token for token in re.findall(r"`([^`]+)`", payload["requirement"])
        if re.fullmatch(r"(?:[A-Za-z][\w.-]*=[\w.-]+|X-[\w-]+|application/[\w.+-]+)", token)
    }
    control = explicit_control(payload["requirement"], evidence)
    if control:
        model.report["contract_review"] = {"kind": control["kind"], "model_goal": goal, "model_decision": change}
        goal, change = control["goal"], control["decision"]
    missing = sorted(token for token in required if token not in change)
    if missing:
        change = model.ask_many("design_generation", system, [
            f"{context}\nDraft: {change}\nRewrite the implementation decision, preserving exact tokens "
            + ", ".join(missing) + ". State the existing method and the concrete new behavior."
        ], max_new_tokens=185)[0]
        if any(token not in change for token in required):
            raise ValueError("Local model omitted required options from its decision: " + ", ".join(missing))

    test_context = json.dumps({"requirement": payload["requirement"], "decision": change,
                               "entry": evidence[0], "implementation": evidence[1:2]}, ensure_ascii=False)
    asks = (
        "Describe one concrete trade-off of this exact change, and why it is worth accepting.",
        "State the compatibility constraint required by the user as one concrete sentence.",
        "Test the requested new behavior. If the requirement specifies an invariant and a change that should "
        "break it, compare all those fixtures in one test. Use the evidenced method name, no URLs.",
        "Test the unchanged default or failure path using the evidenced method name, no URLs.",
    )
    controlled = control["checks"] if control else None
    msgs = [test_context + "\nTASK: " + item + (
        "\nAnswer as one line with exactly one separator: concrete input or trigger => expected observable result."
        if index >= 2 else "") for index, item in enumerate(asks[:2] if controlled else asks)]
    tradeoff, constraint, *suggested_checks = model.ask_many("acceptance_generation", system, msgs, max_new_tokens=145)
    tradeoff = tradeoff.split("\n\n", 1)[0]
    if control:
        constraint = control["constraint"]
        if control.get("tradeoff") and re.search(r"current behavior|currently", tradeoff, re.I):
            model.report["contract_review"]["model_tradeoff"] = tradeoff
            tradeoff = control["tradeoff"]
    checks = []
    for check in suggested_checks:
        parts = re.split(r"=>|→|(?:\r?\n|\s)(?:\*\*)?Expected(?: observable result| result| output)?(?:\*\*)?:",
                         check, maxsplit=1, flags=re.I)
        if len(parts) == 1:
            converted = json_response(model.ask("acceptance_formatting",
                                      'Split this test into JSON {"trigger":"input", "expect":"observable assertion"}.',
                                      {"text": check}, max_new_tokens=160))
            parts = [converted.get("trigger", ""), converted.get("expect", "")] if isinstance(converted, dict) else parts
        checks.append([item.strip() for item in parts])
    if controlled:
        checks = controlled
    visible = payload["requirement"] + "\n" + "\n".join(item["code"] for item in evidence)
    for check in checks:
        paths = re.findall(r"(?<![\w/])/(?:[a-z][\w-]*/)+[\w{}-]+", " ".join(check))
        if any(path not in visible for path in paths):
            raise ValueError("Local model invented a URL in an acceptance check")
    if any(token not in " ".join(value for check in checks for value in check) for token in required):
        raise ValueError("Local model's acceptance checks omit a required option or value")

    def grounding(text):
        symbols = set(re.findall(r"\b(?:[A-Z][A-Za-z0-9]+|[a-z][A-Za-z0-9]*[A-Z][A-Za-z0-9]*)\b", text))
        return max(evidence, key=lambda item: len(symbols & set(re.findall(r"\b\w+\b", item["code"]))))["evidence_id"]

    if control and "presentation" in control:
        control["presentation"]["facts"] = source_facts(evidence)
        control["presentation"]["cite"] = grounding(change)
        model.report["contract_review"]["model_tradeoff"] = tradeoff
        typed = render_header_control(control["presentation"], "en")
        return validate_plan(typed, {item["evidence_id"] for item in evidence}) | {"presentation": control["presentation"]}
    return validate_plan({"goal": goal, "facts": source_facts(evidence),
                          "changes": [[grounding(change), change, tradeoff]],
                          "constraints": [constraint], "checks": checks}, {item["evidence_id"] for item in evidence})


def source_facts(evidence):
    facts = []
    for piece in evidence[:2]:
        lines = piece["code"].splitlines()
        preferred = [line.strip() for line in lines if re.search(
            r"return\s+(?:Response\.|super\.)|\b\w+(?:Api|Dao|Repository|Service)\.\w+\(", line)]
        excerpt = preferred[-1] if preferred else next((line.strip() for line in lines if line.strip()), "")
        facts.append([piece["evidence_id"], f"The fixed revision contains this statement: `{excerpt}`"])
    return facts


def explicit_control(requirement, evidence):
    # Test explicit contracts with paired fixtures. Use symbols from the verified entry
    # and implementation, and compare unspecified response details to the fixed baseline.
    code = "\n".join(piece["code"] for piece in evidence)
    entry = re.search(r"\b(?:public|protected)\s+\w+\s+(\w+)\(", evidence[0]["code"])
    entry_label = f"`{entry[1]}`" if entry else "the evidenced entry"
    switch = re.search(r"`([A-Za-z][\w.-]*=true)`", requirement)
    option = switch[1] if switch else ""
    write = re.search(r"\b(\w+(?:Api|Dao|Repository|Service)\.(?:update|save|write|persist|insert)\w*)\s*\(", code)
    response_status = re.search(r"\bHTTP\s+(\d{3})\b", requirement)
    invalid = re.search(r"verifyNonNullOrEmpty\((\w+\.get\w+\(\))", code)
    if option and re.search(r"dry[ -]?run", requirement, re.I) and write and response_status:
        checks = [
            [f"Set `{option}` and submit fields that satisfy the existing validation. Spy on `{write[1]}`.",
             f"Return HTTP {response_status[1]} and make zero calls to `{write[1]}`."],
            [f"Omit `{option.split('=')[0]}` and submit the same valid payload.",
             f"Match the old response and make the ordinary call to `{write[1]}`."],
        ]
        if invalid and re.search(r"invalid|existing error", requirement, re.I):
            checks.append([f"Set `{option}` and omit the value read by `{invalid[1]}`.",
                           f"Match the fixed-revision validation error and make zero calls to `{write[1]}`."])
        return {"kind": "validation_only", "goal": f"Allow `{option}` to validate without writing.",
                "decision": f"Bind `{option.split('=')[0]}` as an optional Boolean at {entry_label}. In the verified "
                            f"implementation, run all existing validation first. If `{option}`, return HTTP "
                            f"{response_status[1]} immediately before `{write[1]}`. Otherwise run the unchanged "
                            "write and response path. Default all other callers to the original behavior.",
                "constraint": "Use the same validation and preserve errors and ordinary writes for existing callers.",
                "tradeoff": "A new branch must stay aligned with validation on the ordinary path. Reusing "
                            "validation before the branch avoids maintaining a separate set of field checks.",
                "checks": checks}
    header = re.search(r"`(X-[\w-]+)`", requirement)
    response = next((item["code"] for item in evidence if item["evidence_id"] == "response-type"), "")
    if re.search(r"fingerprint|\bdigest\b", requirement, re.I) and ".entity(" in evidence[0]["code"]:
        name_fields = [field for field in re.findall(r'@JsonProperty\("(\w*Name)"\)', response)
                       if re.search(r"\b" + re.escape(field.removesuffix("Name")) + r"s?\b", requirement, re.I)]
        name_field = name_fields[0] if len(name_fields) == 1 else None
        name_only = bool(option and header and re.search(r"hash only sorted .* names", requirement, re.I)
                         and re.search(r"version.only", requirement, re.I) and name_field)
        if not switch or name_only:
            name = header[1] if header else "X-Content-Fingerprint"
            guard = f"with `{option}`, " if name_only else ""
            projection = (f"Hash the sorted `{name_field}` values only, excluding version."
                          if name_only else "Hash a canonical serialization of the complete response data.")
            variation = ("rename one item while keeping versions fixed" if name_only else
                         "change a response field while keeping the order unchanged")
            same = "reordering and a version-only change" if name_only else "reordering identical items"
            version_fixture = " Then change only one version and repeat the read." if name_only else ""
            checks = [[f"{guard}read the same items twice in different orders.{version_fixture}",
                       f"`{name}` is unchanged for {same}."],
                      [f"{guard}compare a baseline fixture, then {variation}.",
                       f"`{name}` changes when the included content changes. The JSON keeps its original shape."]]
            if name_only:
                checks.append([f"Omit `{option.split('=')[0]}` for the same fixture.",
                               f"The original JSON and status are identical and `{name}` is absent."])
            return {
                "kind": "response_fingerprint",
                "goal": f"Expose a stable response fingerprint as `{name}`.",
                "decision": f"At the existing successful response builder in {entry_label}, {guard}compute and add "
                            f"`{name}`. {projection} Normalize order only for hashing. Preserve the original body and status."
                            + (" Omit the header by default." if name_only else ""),
                "constraint": "The fingerprint is independent of enumeration order. Preserve the existing representation.",
                "checks": checks,
            }
    getter = re.search(r"\b(\w+\.getName\(\))", response)
    if option and header and getter and re.search(r"existing name", requirement, re.I):
        return {"kind": "response_header", "goal": f"Expose the existing name in `{header[1]}` on demand.",
                "decision": f"Bind `{option.split('=')[0]}` at {entry_label}, defaulting to false. On the existing "
                            f"successful response builder, if `{option}`, set `{header[1]}` to `{getter[1]}`. "
                            "Keep the original JSON, status and exception paths.",
                "constraint": "Only successful opt-in responses include the header. Existing clients keep the original contract.",
                "presentation": {"entry": entry_label, "switch": option, "parameter": option.split("=")[0],
                                 "header": header[1], "getter": getter[1]},
                "checks": [[f"Read an existing object by ID with `{option}`.",
                            f"`{header[1]}` equals `{getter[1]}`. JSON and status match the fixed revision."],
                           [f"Read the same ID without the option, then use an unknown ID with `{option}`.",
                            f"`{header[1]}` is absent in both. Default JSON and the existing error are unchanged."]]}
    if ("Collections.emptyList()" in evidence[0]["code"] and
            re.search(r"envelope|object containing the items", requirement, re.I)):
        option = option or "includeCount=true"
        return {"kind": "list_envelope", "goal": f"Expose an optional list and count envelope with `{option}`.",
                "decision": f"Bind `{option.split('=')[0]}` to {entry_label}, default false. At both existing list "
                            f"returns, use `{option}` to wrap the existing list as `items` and its size as `count`. "
                            "Leave the existing lookup, status and default array unchanged.",
                "constraint": "The count includes only items in this response, including zero on the existing empty path.",
                "checks": [[f"Use `{option}` on a fixture producing two items, then one reaching the existing empty branch.",
                            "The envelope contains the same two items with count 2, then empty items with count 0."],
                           ["Repeat both requests with the option omitted.",
                            "The original arrays and status match the fixed revision. No envelope is present."]]}
    return None


HEADER_CONTROL = {
    "en": (
        "Expose the existing name in `{header}` on demand.",
        "The fixed revision contains this statement",
        "Bind `{parameter}` at {entry}, defaulting to false. On the existing successful response builder, "
        "if `{switch}`, set `{header}` to `{getter}`. Keep the original JSON, status and exception paths.",
        "An opt-in header preserves the body schema and adds one response header contract to maintain.",
        "Only successful opt-in responses include the header. Existing clients keep the original contract.",
        "Read an existing object by ID with `{switch}`.",
        "`{header}` equals `{getter}`. JSON and status match the fixed revision.",
        "Read the same ID without the option, then request an unknown ID with `{switch}`.",
        "`{header}` is absent in both. Default JSON and the existing error are unchanged.",
    ),
    "zh-CN": (
        "按需通过 `{header}` 返回已有名称。",
        "固定提交包含以下语句",
        "在 {entry} 绑定 `{parameter}`，默认关闭。组装现有成功响应时，若 `{switch}`，"
        "把 `{getter}` 写入 `{header}`。保留原 JSON、状态码和异常路径。",
        "显式启用的响应头保留了原正文结构，同时新增一项需要维护的响应头约定。",
        "只有显式启用的成功响应携带该头。现有调用方沿用原契约。",
        "使用现有对象的 ID 和 `{switch}` 查询。",
        "`{header}` 等于 `{getter}`，JSON 和状态码与固定提交一致。",
        "省略开关查询同一个 ID，再带 `{switch}` 查询不存在的 ID。",
        "两次均无 `{header}`。默认 JSON 和既有错误保持原样。",
    ),
    "hi": (
        "माँगने पर मौजूद नाम `{header}` में लौटाएँ।",
        "स्थिर कमिट में यह कथन है",
        "{entry} पर `{parameter}` जोड़ें और डिफ़ॉल्ट false रखें। मौजूदा सफल जवाब बनाते समय, "
        "यदि `{switch}`, तो `{header}` में `{getter}` दें। मूल JSON, स्टेटस और त्रुटि पथ यथावत रखें।",
        "वैकल्पिक हेडर से बॉडी की संरचना बनी रहती है और एक अतिरिक्त हेडर अनुबंध बनाए रखना पड़ता है।",
        "हेडर केवल विकल्प वाले सफल जवाब में दें। पुराने क्लाइंट का अनुबंध बना रहे।",
        "मौजूद ऑब्जेक्ट की ID और `{switch}` के साथ पढ़ें।",
        "`{header}` का मान `{getter}` के बराबर हो। JSON और स्टेटस स्थिर कमिट जैसे हों।",
        "उसी ID को विकल्प के बिना पढ़ें। फिर अनुपस्थित ID और `{switch}` के साथ अनुरोध करें।",
        "दोनों में `{header}` न हो। डिफ़ॉल्ट JSON और मौजूदा त्रुटि यथावत रहें।",
    ),
}


def render_header_control(values, language):
    goal, fact_prefix, decision, tradeoff, constraint, *tests = (
        item.format(**values) for item in HEADER_CONTROL[language])
    facts = [[identifier, f"{fact_prefix} {text[text.index('`'):]}"] for identifier, text in values["facts"]]
    return {"goal": goal, "facts": facts, "changes": [[values["cite"], decision, tradeoff]],
            "constraints": [constraint], "checks": [tests[:2], tests[2:]]}


LANGUAGE_NAMES = {"zh-CN": "Simplified Chinese", "hi": "Hindi in Devanagari"}
TECHNICAL = re.compile(r"`[^`]+`|\b(?:HTTP [1-5]\d\d|[a-z]+/[a-z][\w.+-]+|X-[A-Za-z0-9-]+|"
                       r"[a-z]+[A-Z][A-Za-z0-9]*(?:=[A-Za-z0-9_-]+)?|\d+(?:\.\d+)?)\b")


def translate(model, language, texts):
    if language == "en":
        return texts
    protected = {}

    def hide(match):
        item = match[0]
        code = f"ZX{len(protected) + 10}XZ"
        protected[code] = item
        return code

    masked = [TECHNICAL.sub(hide, text) for text in texts]
    system = ("Translate the sentence into " + LANGUAGE_NAMES[language] + ". Preserve the meaning, "
              "conditionals, negations, and every placeholder literally. A placeholder like ZX10XZ is a code "
              "identifier. Leave it intact. Return only the translated sentence, without commentary.")
    translated = [""] * len(texts)
    pending = list(range(len(texts)))
    pattern = r"[\u3400-\u9fff]" if language == "zh-CN" else r"[\u0904-\u0939]"
    placeholders = r"ZX\d+XZ"
    for _ in range(3):
        for offset in range(0, len(pending), 8):
            indices = pending[offset:offset + 8]
            requests = [masked[index] for index in indices]
            replies = model.ask_many(f"localize_{language}", system, requests, max_new_tokens=160)
            for index, reply in zip(indices, replies):
                if (re.search(pattern, reply)
                        and Counter(re.findall(placeholders, masked[index])) == Counter(re.findall(placeholders, reply))):
                    translated[index] = re.sub(r"`?(ZX\d+XZ)`?", lambda match: protected[match[1]], reply)
        pending = [index for index in pending if not translated[index]]
        if not pending:
            return translated
        system += " The previous translation changed a placeholder or did not use the target language. Keep identifiers verbatim."
    indices = pending
    for offset in range(0, len(indices), 8):
        batch = indices[offset:offset + 8]
        replies = model.ask_many(f"localize_{language}", "Translate into " + LANGUAGE_NAMES[language]
                                 + ". Keep every code expression, number and value verbatim. "
                                 "Return only the translated sentence.",
                                 [texts[index] for index in batch], max_new_tokens=180)
        for index, reply in zip(batch, replies):
            required = Counter(TECHNICAL.findall(texts[index]))
            actual = Counter(TECHNICAL.findall(reply))
            if re.search(pattern, reply) and required == actual:
                translated[index] = reply
    pending = [index for index in indices if not translated[index]]
    if not pending:
        return translated
    # Protect exact literals even when the small model changes placeholder spelling.
    # The rescue translates only prose between literals and reassembles in source order.
    pieces = {index: re.split(f"({TECHNICAL.pattern})", texts[index]) for index in pending}
    prose = [(index, position, fragment) for index, segments in pieces.items()
             for position, fragment in enumerate(segments) if position % 2 == 0 and re.search(r"[A-Za-z]", fragment)]
    failed = set()
    for offset in range(0, len(prose), 8):
        batch = prose[offset:offset + 8]
        replies = model.ask_many(f"localize_{language}", "Translate the fragment into " + LANGUAGE_NAMES[language]
                                 + ". Return only the translated fragment, without adding facts or examples.",
                                 [fragment.strip() for _, _, fragment in batch], max_new_tokens=105)
        for (index, position, fragment), reply in zip(batch, replies):
            if not re.search(pattern, reply) or TECHNICAL.search(reply):
                failed.add(index)
                continue
            leading = fragment[:len(fragment) - len(fragment.lstrip())]
            trailing = fragment[len(fragment.rstrip()):]
            pieces[index][position] = leading + reply + trailing
    for index in pending:
        value = "".join(pieces[index])
        if index not in failed and re.search(pattern, value):
            translated[index] = value
    pending = [index for index in pending if not translated[index]]
    if not pending:
        return translated
    raise ValueError(f"Unable to localize the structured design into {language}: sentence indices {pending}")


def present_plan(model, plan, language, *, compatibility=None):
    if compatibility:
        return compatibility["summary"], compatibility
    rendered = render_header_control(plan["presentation"], language) if "presentation" in plan else plan
    texts = [rendered["goal"], *(text for _, text in rendered["facts"]),
             *(text for _, decision, tradeoff in rendered["changes"] for text in (decision, tradeoff)),
             *rendered["constraints"], *(text for check in rendered["checks"] for text in check)]
    translated = iter(texts if "presentation" in plan else translate(model, language, texts))
    summary = next(translated)
    facts = [claim(next(translated), cite) for cite, _ in plan["facts"]]
    changes, trace = [], []
    for cite, _, _ in plan["changes"]:
        decision, tradeoff = next(translated), next(translated)
        references = list(dict.fromkeys([cite, "response-type"])) if "presentation" in plan else [cite]
        changes.append(claim(decision, *references))
        supporting = next((fact for fact in facts if cite in fact["evidence_ids"]), facts[0])
        trace.append({"observation": supporting["statement"], "constraint": tradeoff, "decision": decision,
                      "evidence_ids": list(dict.fromkeys([*references, *supporting["evidence_ids"]]))})
    output = {"summary": summary, "current_facts": facts, "proposed_changes": changes,
              "constraints": [next(translated) for _ in plan["constraints"]],
              "acceptance_checks": [{"scenario": next(translated), "expected": next(translated)}
                                    for _ in plan["checks"]],
              "design_trace": trace}
    return summary, output


DIAGNOSTICS = {
    "zh-CN": (
        "在 `{entry}` 的 {guard} 拒绝分支提供可选结构化诊断，保留默认响应。启用条件为 {switch}，结构化媒体类型为 `{media}`，返回 {fields}。",
        "`{entry}` 在 {guard} 时直接返回 HTTP {status}。",
        "此分支显式设置了 `{legacy_media}`。",
        "此分支设置了响应正文。",
        "此分支未设置响应正文。",
        "在该分支现有的 `return Response.status(...)` 前判断 {switch}。启用时用独立的结构化表示返回 {fields}，媒体类型为 `{media}`，沿用 HTTP {status}。否则执行原返回语句。",
        "保留既有拒绝条件、状态和默认响应。复用同一个分支可以避免重复判断，额外表示仅在客户端显式选择时生效。",
        "让请求通过前置检查并使 {guard}；先省略选择项，再提供 {switch}。",
        "两次均为 HTTP {status}。无选择项时，正文与媒体类型逐项等于旧版{legacy_note}。启用时解析 `{media}` 响应，逐一断言 {fields}。",
        "提供 {switch}，构造可通过前置校验且在另一个拒绝分支满足 {other} 的请求。",
        "仍为 HTTP {other_status}，响应体和媒体类型与旧版相同，且不新增本诊断。",
        "提供 {switch}，用同时避开两个拒绝条件的有效输入请求原有成功路径。",
        "HTTP 200，数据与原成功响应一致，不增加诊断。",
    ),
    "en": (
        "Offer opt-in structured diagnostics at the rejection in `{entry}` where {guard}, with {switch}, `{media}`, and {fields}. Preserve the default response.",
        "`{entry}` returns HTTP {status} directly when {guard}.",
        "This branch explicitly sets `{legacy_media}`.",
        "This branch sets a response body.",
        "This branch does not set a response body.",
        "At this branch's `return Response.status(...)`, check {switch}. When selected, return {fields} with media type `{media}` and HTTP {status}. Otherwise execute the existing return statement.",
        "Keep the existing rejection predicate, status, and default representation. Reuse the same branch so that the decision is evaluated once and the additional representation is opt-in.",
        "Use a request that passes the preceding checks and makes {guard} true. Omit the opt-in on the first request and send {switch} on the second.",
        "Both return HTTP {status}. Without opt-in, compare the body and media type against the old response{legacy_note}. With opt-in, parse the `{media}` response and assert {fields}.",
        "Send {switch} with a request that passes earlier checks and reaches the other rejection where {other}.",
        "Keep HTTP {other_status}, the original body and the original media type. The new diagnostic does not appear.",
        "Send {switch} with valid input that avoids both rejection conditions and reaches the existing success return.",
        "Return HTTP 200 with the original success data and no additional diagnostic.",
    ),
    "hi": (
        "`{entry}` में {guard} वाली अस्वीकृति पर {switch} से वैकल्पिक संरचित निदान दें। मीडिया प्रकार `{media}` और मान {fields} रखें। डिफ़ॉल्ट जवाब बनाए रखें।",
        "`{entry}` में {guard} होने पर सीधे HTTP {status} मिलता है।",
        "यह शाखा स्पष्ट रूप से `{legacy_media}` तय करती है।",
        "यह शाखा जवाब की बॉडी तय करती है।",
        "यह शाखा जवाब की बॉडी तय नहीं करती।",
        "इस शाखा के `return Response.status(...)` के ठीक पहले {switch} जाँचें। चुने जाने पर HTTP {status}, मीडिया प्रकार `{media}` और {fields} दें। अन्यथा मौजूदा रिटर्न चलाएँ।",
        "अस्वीकृति की शर्त, स्टेटस और डिफ़ॉल्ट प्रारूप बनाए रखें। उसी शाखा में निर्णय एक बार लें और अतिरिक्त प्रारूप केवल स्पष्ट चयन पर दें।",
        "पहली जाँचें पार करने वाला अनुरोध लें जिससे {guard} सत्य हो। पहले विकल्प के बिना और फिर {switch} के साथ भेजें।",
        "दोनों में HTTP {status} मिले। विकल्प बंद होने पर बॉडी और मीडिया प्रकार पुराने जवाब जैसे हों{legacy_note}। विकल्प चालू होने पर `{media}` जवाब पढ़कर {fields} जाँचें।",
        "{switch} के साथ ऐसा अनुरोध भेजें जो पहले की जाँच पार करे और दूसरी अस्वीकृति की शर्त {other} पूरी करे।",
        "HTTP {other_status}, मूल बॉडी और मूल मीडिया प्रकार बने रहें। नया निदान शामिल न हो।",
        "दोनों अस्वीकृति शर्तों से बचने वाला वैध इनपुट {switch} के साथ भेजें ताकि मौजूदा सफल रिटर्न चले।",
        "HTTP 200 और मूल सफलता डेटा मिले। कोई अतिरिक्त निदान न हो।",
    ),
}


LOOKUP = {
    "zh-CN": (
        "查询 `{entry}` 命中时，允许用 `{switch}` 获得 `{field}`，保留默认响应和既有错误。",
        "`{entry}` 调用 `{lookup}`，随后组装成功响应。",
        "在 `{lookup}` 命中后的成功响应组装处判断 `{switch}`。开启时保留原数据，并新增 `{field}`；省略或关闭时继续返回原结构。",
        "保留既有查询和错误路径。只扩展显式启用的成功响应，避免默认调用方承担格式变更。",
        "用一个能命中的标识查询 `{entry}`，分别省略和发送 `{switch}`。",
        "省略时响应状态和结构与旧版相同。启用时响应保留原数据并包含 `{field}`。",
        "带 `{switch}` 查询一个不存在的标识，并对照同一输入在旧版上的响应。",
        "状态和错误体与旧版相同；不产生本次拟议的成功元数据。",
    ),
    "en": (
        "On a hit from `{entry}`, let the caller opt in with `{switch}` to `{field}`. Preserve the default response and existing errors.",
        "`{entry}` calls `{lookup}` and then assembles a successful response.",
        "At successful response assembly after `{lookup}` hits, check `{switch}`. On opt-in retain the original data and add `{field}`. Without opt-in keep the original response shape.",
        "Keep the existing lookup and error paths. Extend only the opt-in success response so the default clients keep their existing contract.",
        "Call `{entry}` with an identifier that resolves. Run once without the option and once with `{switch}`.",
        "Without the option, status and shape match the old response. With the option, the response keeps its original data and contains `{field}`.",
        "Send `{switch}` with a nonexistent identifier and compare with the original version for the same input.",
        "The status and error body match the old response. The proposed success metadata does not appear.",
    ),
    "hi": (
        "`{entry}` में परिणाम मिलने पर `{switch}` से `{field}` पाने का विकल्प दें। डिफ़ॉल्ट जवाब और मौजूदा त्रुटियाँ बनाए रखें।",
        "`{entry}` पहले `{lookup}` बुलाता है और फिर सफल जवाब बनाता है।",
        "`{lookup}` में परिणाम मिलने के बाद सफल जवाब बनाते समय `{switch}` जाँचें। विकल्प मिलने पर मूल डेटा रखें और `{field}` जोड़ें। विकल्प बंद होने पर पुरानी संरचना रखें।",
        "मौजूदा खोज और त्रुटि मार्ग रखें। केवल चुने हुए सफल जवाब को बढ़ाएँ ताकि डिफ़ॉल्ट क्लाइंट का अनुबंध बना रहे।",
        "मौजूद पहचानकर्ता से `{entry}` बुलाएँ। पहले विकल्प छोड़ें और फिर `{switch}` भेजें।",
        "विकल्प के बिना स्टेटस और संरचना पुराने जवाब जैसे हों। विकल्प चालू होने पर मूल डेटा और `{field}` दोनों मिलें।",
        "`{switch}` के साथ अनुपस्थित पहचानकर्ता खोजें और उसी इनपुट के पुराने जवाब से तुलना करें।",
        "स्टेटस और त्रुटि बॉडी पुराने जवाब जैसी हों। प्रस्तावित सफलता मेटाडेटा शामिल न हो।",
    ),
}


ROUTE_MEDIA = {
    "zh-CN": (
        "路由声明为 `{route_produces}`。",
        "让路由继续接受原媒体类型，也允许诊断类型 `{media}`。仅对显式列出且质量值大于零的诊断类型启用诊断，`*/*` 继续走旧行为。测试协商时同时接受旧成功类型。",
        "两次都发送相同的普通 Accept 请求头，以查询参数作为唯一开关。",
        "将这个布尔查询参数绑定到该入口，缺省为 false。",
    ),
    "en": (
        "The route declares `{route_produces}`.",
        "Keep the original route media types and allow `{media}`. Opt in only when the diagnostic type is explicitly listed with positive quality. A wildcard keeps the legacy behavior. Accept the original success media type as well in negotiation tests.",
        "Use the same ordinary Accept header on both requests so that only the query parameter controls opt-in.",
        "Bind this Boolean query parameter at the entry point with a default of false.",
    ),
    "hi": (
        "रूट में `{route_produces}` घोषित है।",
        "रूट पर मूल मीडिया प्रकार बनाए रखें और `{media}` भी स्वीकार करें। निदान तभी चुनें जब उसका प्रकार सकारात्मक गुणवत्ता के साथ स्पष्ट रूप से दिया हो। वाइल्डकार्ड पर पुराना व्यवहार रखें। नेगोशिएशन परीक्षण में मूल सफलता प्रकार भी स्वीकार करें।",
        "दोनों अनुरोधों में एक ही सामान्य Accept हेडर भेजें ताकि चयन केवल क्वेरी पैरामीटर से हो।",
        "एंट्री पॉइंट पर यह बूलियन क्वेरी पैरामीटर जोड़ें और उसका डिफ़ॉल्ट false रखें।",
    ),
}


def render_design(topic, language, contract, evidence_ids):
    values = contract | {"entry": topic.label}
    checks = []
    current_ids = ["rule"]
    if contract["kind"] == "diagnostics":
        values["guard"] = " / ".join(f"`{item}`" for item in topic.conditions)
        values["switch"] = f"`{contract['switch']}`"
        values["fields"] = ", ".join(f"`{name}={value}`" for name, value in contract["fields"].items())
        values["legacy_note"] = f" (`{contract['legacy_media']}`)" if contract["legacy_media"] else ""
        if "other_response" in contract:
            other = contract["other_response"]
            values["other"] = " / ".join(f"`{item}`" for item in other["conditions"])
            values["other_status"] = other["status"]
        tpl = DIAGNOSTICS[language]
        summary, observation, media, body, no_body, change, constraint, scenario, expected = (
            item.format(**values) for item in tpl[:9])
        observation += " " + (body if contract["legacy_entity"] else no_body)
        if contract["legacy_media"]:
            observation += " " + media
        change_ids = ["rule", "entry-context"]
        route_fact, accept_tradeoff, query_control, query_binding = ROUTE_MEDIA[language]
        test_values = values.copy()
        if "route-media" in evidence_ids:
            observation += " " + route_fact.format(**values)
            current_ids.append("route-media")
        if contract["switch_kind"] == "accept" and "route-media" in evidence_ids:
            change += " " + accept_tradeoff.format(**values)
            change_ids.append("route-media")
            if values["media"] != "application/json" and "APPLICATION_JSON" in values["route_produces"]:
                test_values["switch"] = f"`{contract['switch']}, application/json`"
                scenario = tpl[7].format(**test_values)
        if contract["switch_kind"] == "query":
            change += " " + query_binding
            scenario += " " + query_control
        checks.append((scenario, expected))
        if "other_response" in contract:
            checks.append(tuple(item.format(**test_values) for item in tpl[9:11]))
        if "success-response" in evidence_ids and "other-response" in evidence_ids:
            checks.append(tuple(item.format(**test_values) for item in tpl[11:13]))
    else:
        values["lookup"] = topic.call["name"]
        summary, observation, change, constraint, scenario, expected, missing, missing_expected = (
            item.format(**values) for item in LOOKUP[language])
        checks.append((scenario, expected))
        current_ids.append("lookup-flow")
        change_ids = ["rule", "entry", "lookup-flow"]
        if "lookup-error-contract" in evidence_ids and "empty-success" not in evidence_ids:
            checks.append((missing, missing_expected))
            change_ids.append("lookup-error-contract")
    return summary, {
        "summary": summary,
        "current_facts": [claim(observation, *current_ids)],
        "proposed_changes": [claim(change, *change_ids)],
        "constraints": [constraint],
        "acceptance_checks": [{"scenario": trigger, "expected": result} for trigger, result in checks],
        "design_trace": [{"observation": observation, "constraint": constraint,
                          "decision": change, "evidence_ids": change_ids}],
    }
