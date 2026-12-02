"""Derive design-rule mechanisms and their scope from source workflows."""

import re


CONTEXT = re.compile(r"^(?:request|response|uriInfo|context|(?:call|tenant|internal)Context|"
                     r"createdBy|reason|comment|pluginProperties(?:String)?|null|true|false)$", re.I)


def focus_fields(arguments):
    fields = []
    for argument in arguments:
        if CONTEXT.fullmatch(argument):
            continue
        if re.fullmatch(r"[A-Za-z_$][\w$]*", argument) and not argument.isupper():
            fields.append(argument)
        else:
            getter = re.fullmatch(r"[\w$]+\.get([A-Z][\w$]*)\(\)", argument)
            if getter:
                name = getter[1]
                fields.append(name[0].lower() + name[1:])
    return tuple(dict.fromkeys(fields))[:4]


def infer_mechanism(topic):
    call = topic.call["name"].lower()
    operation = topic.method["name"].lower()
    fields = {field.lower() for field in focus_fields(topic.arguments)}
    if topic.event or re.search(r"notify.*state|process.*notification|record.*usage", operation):
        return "ordering"
    if fields & {"offset", "limit", "page", "pageable", "pagesize", "cursor"}:
        return "page"
    if topic.action_hint:
        return {"get": "projection", "save": "retry", "delete": "version"}[topic.action_hint]
    if re.search(r"audit.*history|event.*history", operation):
        return "history"
    if not fields and re.search(r"get.*(?:config|info|versions)", operation):
        return "fingerprint"
    if re.search(r"descriptor|formtoken", operation):
        return "delivery"
    if re.search(r"dryrun|preview|estimate", operation):
        return "projection"
    if re.search(r"^validate|^verify|^check", operation) or call.startswith(("validate", "verify", "check")):
        return "diagnostic"
    if operation.startswith("cancel") and "scheduled" in operation:
        return "schedule-cancel"
    if re.search(r"future|scheduled|^resume", operation):
        return "schedule"
    if re.search(r"^adjust|^commit|^transfer|^chargeback|^setdefault", operation):
        return "audit"
    if re.search(r"^refund|^rebalance|^change", operation):
        return "preview"
    if re.search(r"^void|^delete|^remove|^rename|^update|^upload|^pause|^uncancel", operation):
        return "version"
    if re.search(r"(?:tax|usage)", operation) and re.search(r"^getall|^create|^insert", operation):
        return "reconcile"
    if re.search(r"^create|^add|^record|^save|^insert|^post|^process", operation) or call.startswith(("save", "insert", "persist")):
        return "retry"
    if re.search(r"^capture|^complete|^set|^cancel", operation):
        return "validation"
    if re.search(r"^get|^find|^search|^show|^list", operation) or call.startswith(("get", "find", "search", "list")):
        return "projection"
    return "validation" if fields else None
