"""Find response contracts for Java lookup metadata proposals."""

import re

from source_analysis.discover_flows import TYPE_NODES, annotations, arguments, f, nodes, text


STOP = TYPE_NODES | {"lambda_expression", "class_body"}
RESPONSE_TYPES = {"Response", "ResponseEntity"}
SCALAR_TYPES = {"String", "Object", "Boolean", "Integer", "Long", "Float", "Double", "Number",
                "Short", "Byte", "Character", "BigDecimal", "BigInteger", "StreamingOutput",
                "boolean", "int", "long", "float", "double", "short", "byte", "char", "void"}
ARRAY_TYPES = {"Collection", "Iterable", "List", "ArrayList", "LinkedList", "Set", "HashSet",
               "LinkedHashSet", "SortedSet", "ArrayNode", "JSONArray"}
OBJECT_TYPES = {"Map", "HashMap", "LinkedHashMap", "SortedMap", "ObjectNode", "JSONObject"}
STATUS_CODES = {"OK": "200", "CREATED": "201", "ACCEPTED": "202", "NO_CONTENT": "204",
                "BAD_REQUEST": "400", "UNAUTHORIZED": "401", "FORBIDDEN": "403",
                "NOT_FOUND": "404", "CONFLICT": "409", "GONE": "410", "PRECONDITION_FAILED": "412",
                "UNPROCESSABLE_ENTITY": "422", "INTERNAL_SERVER_ERROR": "500",
                "BAD_GATEWAY": "502", "SERVICE_UNAVAILABLE": "503"}
EMPTY_ENTITY = re.compile(r"(?:Collections\.empty(?:List|Set|Map)|(?:List|Set|Map)\.of)\s*\(\s*\)")


def simple_type(node):
    value = text(node).split("<", 1)[0].strip()
    return value.rsplit(".", 1)[-1]


def annotation_name(node):
    return text(f(node, "name")).rsplit(".", 1)[-1]


def media_kind(value):
    kinds = set()
    for item in re.findall(r'"([^"]+/[^"]+)"|\b((?:APPLICATION|TEXT|MULTIPART)_[A-Z_]+)\b', value):
        literal, constant = item
        media = literal.split(";", 1)[0].strip().lower()
        if media == "application/json" or media.endswith("+json") or constant in {
            "APPLICATION_JSON", "APPLICATION_JSON_VALUE", "APPLICATION_JSON_TYPE"
        }:
            kinds.add("json")
        elif media in {"text/xml", "application/xml"} or media.endswith("+xml") or re.fullmatch(
            r"(?:TEXT_XML|APPLICATION_XML)(?:_VALUE|_TYPE)?", constant
        ):
            kinds.add("xml")
        else:
            kinds.add("other")
    if kinds in ({"json"}, {"xml"}):
        return kinds.pop()
    return None


def response_chain(expression):
    chain = []
    while expression is not None and expression.type == "method_invocation":
        chain.append((text(f(expression, "name")), arguments(expression)))
        expression = f(expression, "object")
    if simple_type(expression) in RESPONSE_TYPES:
        return dict(reversed(chain))
    return {}


def response_status(chain):
    if "ok" in chain:
        return "200"
    if "status" in chain and chain["status"]:
        value = text(chain["status"][0]).rsplit(".", 1)[-1]
        return value if re.fullmatch(r"[245]\d\d", value) else STATUS_CODES.get(value)
    for name, code in (("notFound", "404"), ("badRequest", "400"), ("noContent", "204")):
        if name in chain:
            return code
    return None


def entity_definition(entity, locals_by_name):
    declaration = locals_by_name.get(text(entity))
    if declaration is not None:
        return simple_type(f(declaration, "type")), declaration
    if entity.type == "array_creation_expression":
        return "[]", None
    if entity.type == "object_creation_expression":
        return simple_type(f(entity, "type")), None
    if EMPTY_ENTITY.fullmatch(text(entity)):
        return ("Map" if "Map" in text(entity) else "List"), None
    return "", None


def response_shape(entity_type, success_annotations):
    if entity_type.endswith("[]") or entity_type in ARRAY_TYPES:
        return "json_array"
    if entity_type in OBJECT_TYPES:
        return "json_object"
    for annotation in success_annotations:
        if re.search(r"\barray\s*=\s*@(?:\w+\.)*ArraySchema\s*\(", annotation):
            continue
        if re.search(r'@(?:\w+\.)*Schema\s*\(\s*type\s*=\s*"object"', annotation):
            return "json_object"
        # A typed DTO and its matching success schema corroborate the object contract.
        if (entity_type and entity_type not in SCALAR_TYPES
                and re.search(r"\bimplementation\s*=\s*(?:\w+\.)*" + re.escape(entity_type)
                              + r"\.class\b", annotation)):
            return "json_object"
    return "unknown"


def response_source(body):
    """Return observed routing and per-branch response facts with their AST nodes."""
    method = body.parent
    route = next((item for item in annotations(method) if annotation_name(item) == "Produces"), None)
    api = [(item, match[1]) for modifier in annotations(method) for item in nodes(modifier)
           if item.type == "annotation" and annotation_name(item) == "ApiResponse"
           if (match := re.search(r'\bresponseCode\s*=\s*"([245]\d\d)"', text(item)))]
    route_media = media_kind(text(route))
    http = simple_type(f(method, "type")) in RESPONSE_TYPES
    declarations = {}
    successes, failures = [], []
    for node in nodes(body, STOP):
        if node.type == "local_variable_declaration":
            for declarator in (item for item in node.named_children if item.type == "variable_declarator"):
                declarations[text(f(declarator, "name"))] = node
        if node.type != "return_statement" or not node.named_children:
            continue
        chain = response_chain(node.named_children[0])
        http |= bool(chain)
        status = response_status(chain)
        if status and status[0] in "45":
            failures.append((status, node, False))
            continue
        if not status or not status.startswith("2"):
            # A returned helper or a dynamically chosen status gives no body shape here.
            successes.append(("unknown", node, None, (), False))
            continue
        payload = chain.get("entity") or chain.get("body") or chain.get("ok")
        if not payload:
            successes.append(("unknown", node, None, (), False))
            continue
        entity = payload[0]
        entity_type, declaration = entity_definition(entity, declarations)
        response_media = chain.get("type") or chain.get("contentType")
        if not response_media and len(chain.get("ok", ())) > 1:
            response_media = chain["ok"][1:]
        media = media_kind(text(response_media[0])) if response_media else route_media
        schema = tuple(dict.fromkeys(item for item, code in api if code == status))
        # An explicit empty result is rendered separately from the matched response.
        empty = bool(EMPTY_ENTITY.fullmatch(text(entity)))
        shape = ("xml" if media == "xml" else
                 response_shape(entity_type, map(text, schema)) if media == "json" else "unknown")
        successes.append((shape, node, declaration, schema, empty))
    reported_codes = {status for status, _, _ in failures}
    for item, code in api:
        if code.startswith(("4", "5")) and code not in reported_codes:
            failures.append((code, item, True))
            reported_codes.add(code)
    return http, route, successes, failures
