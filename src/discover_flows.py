"""Discover source-backed Java entry points and calls at a fixed Git commit."""

import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict, deque
from contextlib import ExitStack
from dataclasses import dataclass, field
from importlib.metadata import version
from pathlib import Path
from tempfile import NamedTemporaryFile

import tree_sitter_java
from tree_sitter import Language, Parser

from scan_source import read_blob


TYPE_NODES = {"class_declaration", "interface_declaration", "enum_declaration",
              "record_declaration", "annotation_type_declaration"}
HTTP = {"GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"}
JAX_RS = {"jakarta.ws.rs", "javax.ws.rs"}
SPRING_WEB = "org.springframework.web.bind.annotation"
SPRING_MAPPINGS = {f"{SPRING_WEB}.{verb.title()}Mapping": verb
                   for verb in ("GET", "POST", "PUT", "DELETE", "PATCH")}
SPRING_REQUEST = f"{SPRING_WEB}.RequestMapping"
SUBSCRIBE = {"org.killbill.commons.eventbus.Subscribe", "com.google.common.eventbus.Subscribe"}
QUEUE = "org.killbill.notificationq.api.NotificationQueueService"
QUEUE_CALLBACK = ("org.killbill.notificationq.api.NotificationEvent", "org.joda.time.DateTime",
                  "java.util.UUID", "java.lang.Long", "java.lang.Long")
INJECT = {"jakarta.inject.Inject", "javax.inject.Inject", "com.google.inject.Inject"}
PRIMITIVES = {"boolean", "byte", "short", "char", "int", "long", "float", "double", "void"}
BOXED = dict(zip(("boolean", "byte", "short", "char", "int", "long", "float", "double"),
                 ("Boolean", "Byte", "Short", "Character", "Integer", "Long", "Float", "Double")))
WIDENING = {
    "byte": {"short", "int", "long", "float", "double"},
    "short": {"int", "long", "float", "double"},
    "char": {"int", "long", "float", "double"},
    "int": {"long", "float", "double"},
    "long": {"float", "double"},
    "float": {"double"},
}
JAVA_LANG = set(BOXED.values()) | {"String", "Object", "Class", "Enum", "Iterable",
                                  "Throwable", "Exception", "Override", "Runnable"}
COMMENTS = {"line_comment", "block_comment"}


def f(node, name):
    return node.child_by_field_name(name)


def child(node, kind):
    return next((item for item in node.named_children if item.type == kind), None)


def text(node):
    return node.text.decode("utf-8", errors="replace") if node is not None else ""


def nodes(root, stop=()):
    """Walk a subtree without entering declarations or deferred scopes in stop."""
    if root is None:
        return
    stack = [root]
    while stack:
        node = stack.pop()
        yield node
        if node.type not in stop:
            stack.extend(reversed(node.named_children))


def modifiers(node):
    result = child(node, "modifiers")
    return set(text(result).split()) if result else set()


def annotations(node):
    result = child(node, "modifiers")
    return [item for item in result.named_children if f(item, "name")] if result else []


def arguments(node):
    args = f(node, "arguments")
    return [item for item in args.named_children if item.type not in COMMENTS] if args else []


@dataclass
class Source:
    path: str
    root: object
    package: str = ""
    imports: dict = field(default_factory=dict)
    stars: set = field(default_factory=set)

    @property
    def test(self):
        return "/src/test/" in "/" + self.path

    @property
    def module(self):
        return self.path.split("/src/", 1)[0] if "/src/" in self.path else "."


@dataclass
class JavaType:
    name: str
    source: Source
    node: object
    outer: str | None
    parent_nodes: list
    enclosing_method: object = None
    parents: list = field(default_factory=list)
    fields: dict = field(default_factory=dict)
    final_fields: set = field(default_factory=set)
    methods: dict = field(default_factory=lambda: defaultdict(list))
    injected: dict = field(default_factory=dict)


@dataclass
class Method:
    id: str
    owner: JavaType
    node: object
    name: str
    params: list
    returns: str | None
    body: object
    flags: set


@dataclass(frozen=True)
class Value:
    declared: str | None = None
    exact: str | None = None
    injection: tuple | None = None
    type_reference: bool = False


@dataclass
class Resolution:
    target: Method
    kind: str
    exact_receiver: str | None
    arguments: list
    evidence: list
    return_type: str | None


class Evidence:
    def __init__(self, index, commit):
        self.by_path = defaultdict(list)
        self.repository = None
        with index.open(encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                if row["commit"] != commit:
                    raise ValueError("Source index commit differs from requested commit")
                if self.repository is None:
                    self.repository = row["repository"]
                if row["repository"] != self.repository:
                    raise ValueError("Source index mixes repositories")
                if row["path"].endswith(".java"):
                    self.by_path[row["path"]].append(row)
        if not self.by_path:
            raise ValueError("Source index contains no Java evidence")

    def check(self, path, data):
        # Compare against the full blob, including CRLF and a missing terminal LF.
        lines = data.split(b"\n")
        lines = [line + b"\n" for line in lines[:-1]] + ([lines[-1]] if lines[-1] else [])
        previous = 0
        for row in sorted(self.by_path.get(path, ()), key=lambda row: row["start_line"]):
            start, end = row["start_line"], row["end_line"]
            if (not 1 <= start <= end <= len(lines) or start > previous + 1
                    or row["text"].encode("utf-8") != b"".join(lines[start - 1:end])):
                raise ValueError(f"Source index disagrees with Git for {path}:{start}-{end}")
            previous = max(previous, end)
        return bool(lines) and previous == len(lines)

    def location(self, source, node):
        line = node.start_point.row + 1
        return {"path": source.path, "line": line, "column": node.start_point.column + 1,
                "fragment_ids": [row["fragment_id"] for row in self.by_path.get(source.path, ())
                                 if row["start_line"] <= line <= row["end_line"]]}


class JavaModel:
    def __init__(self, evidence):
        self.evidence = evidence
        self.types = {}
        self.duplicates = set()
        self.allocations = {}
        self.methods = {}
        self.sources = []
        self.imported_types = set()
        self.bindings = defaultdict(list)
        self.other_bindings = set()

    def add(self, path, root):
        source = Source(path, root)
        self.sources.append(source)
        for node in root.named_children:
            if node.type == "package_declaration":
                source.package = text(node.named_children[0])
            elif node.type == "import_declaration" and not text(node).startswith("import static"):
                target = text(node.named_children[0])
                if child(node, "asterisk"):
                    source.stars.add(target)
                else:
                    source.imports[target.rsplit(".", 1)[-1]] = target
                    qualified = target
                    while "." in qualified and qualified.rsplit(".", 1)[-1][:1].isupper():
                        self.imported_types.add(qualified)
                        qualified = qualified.rsplit(".", 1)[0]
        self.collect(root, source)

    def collect(self, node, source, outer=None, enclosing=None):
        if node.type in TYPE_NODES:
            name = ".".join(filter(None, [outer or source.package, text(f(node, "name"))]))
            parents = []
            for part in node.named_children:
                if part.type == "superclass":
                    parents.extend(part.named_children)
                if part.type in {"super_interfaces", "extends_interfaces"}:
                    listing = child(part, "type_list")
                    if listing:
                        parents.extend(listing.named_children)
            if name in self.types:
                self.duplicates.add(name)
            else:
                self.types[name] = JavaType(name, source, node, outer, parents, enclosing)
            outer = name
        if node.type == "method_declaration":
            enclosing = node
        if node.type == "object_creation_expression":
            body = child(node, "class_body")
            if body is not None:
                name = f"{outer or source.path}.$anonymous@{node.start_byte}"
                self.allocations[source.path, node.start_byte] = name
                self.types[name] = JavaType(name, source, body, outer, [f(node, "type")], enclosing)
                self.collect(body, source, name, enclosing)
                for argument in arguments(node):
                    self.collect(argument, source, outer, enclosing)
                return
        for item in node.named_children:
            self.collect(item, source, outer, enclosing)

    def qualify(self, raw, owner):
        if not raw or raw == "var":
            return None
        if raw.endswith("[]"):
            base = self.qualify(raw[:-2], owner)
            return base + "[]" if base else None
        if raw in PRIMITIVES:
            return raw
        first, dot, tail = raw.partition(".")
        if dot and first[0].islower():
            return raw
        source = owner.source
        scope = owner.name
        while scope:
            nested = scope + "." + raw
            if nested in self.types:
                return nested
            info = self.types.get(scope)
            scope = info.outer if info else None
        if first in source.imports:
            return source.imports[first] + (dot + tail if dot else "")
        same = ".".join(filter(None, [source.package, raw]))
        if same in self.types or same in self.imported_types:
            return same
        inherited = {f"{ancestor}.{raw}" for ancestor in self.hierarchy(owner.name)
                     if f"{ancestor}.{raw}" in self.types or
                     f"{ancestor}.{raw}" in self.imported_types}
        if inherited:
            return next(iter(inherited)) if len(inherited) == 1 else None
        candidates = {f"{package}.{raw}" for package in source.stars
                      if f"{package}.{raw}" in self.types or
                      f"{package}.{raw}" in self.imported_types}
        if raw in JAVA_LANG:
            candidates.add("java.lang." + raw)
        return next(iter(candidates)) if len(candidates) == 1 else None

    def java_type(self, node, owner):
        if node is None:
            return None
        if node.type == "generic_type":
            return self.java_type(node.named_children[0], owner)
        if node.type == "array_type":
            element = self.java_type(f(node, "element"), owner)
            return element + text(f(node, "dimensions")) if element else None
        return self.qualify(text(node), owner)

    def annotation_map(self, node, owner):
        result = {}
        for item in annotations(node):
            name = text(f(item, "name"))
            qualified = self.qualify(name, owner)
            if qualified is None:
                known = {f"{namespace}.{verb}" for namespace in JAX_RS for verb in HTTP | {"Path"}}
                candidates = {f"{namespace}.{name}" for namespace in owner.source.stars} & (
                    known | SPRING_MAPPINGS.keys() | {SPRING_REQUEST} | SUBSCRIBE | INJECT)
                if len(candidates) == 1:
                    qualified = next(iter(candidates))
            result[qualified] = item
        return result

    def parameters(self, node, owner):
        result = []
        for param in f(node, "parameters").named_children:
            if param.type == "formal_parameter":
                result.append((text(f(param, "name")), self.java_type(f(param, "type"), owner),
                               "final" in modifiers(param)))
            elif param.type == "spread_parameter":
                decl = child(param, "variable_declarator")
                result.append((text(f(decl, "name")), None, False))
        return result

    def finish(self):
        for owner in self.types.values():
            if owner.name in self.duplicates:
                continue
            owner.parents = [value for node in owner.parent_nodes
                             if (value := self.java_type(node, owner))]
        for owner in self.types.values():
            if owner.name in self.duplicates:
                continue
            body = f(owner.node, "body") if owner.node.type in TYPE_NODES else owner.node
            if body is None:
                continue
            for node in body.named_children:
                if node.type in {"field_declaration", "constant_declaration"}:
                    declared = self.java_type(f(node, "type"), owner)
                    for decl in node.children_by_field_name("declarator"):
                        name = text(f(decl, "name"))
                        owner.fields[name] = declared
                        if "final" in modifiers(node):
                            owner.final_fields.add(name)
                            found = self.annotation_map(node, owner).keys()
                            if found and found <= INJECT:
                                owner.injected[name] = node
                if node.type == "method_declaration":
                    name_node = f(node, "name")
                    name = text(name_node)
                    key = f"{owner.source.path}:{name_node.start_byte}"
                    method = Method(key, owner, node, name, self.parameters(node, owner),
                                    self.java_type(f(node, "type"), owner), f(node, "body"),
                                    modifiers(node))
                    owner.methods[name].append(method)
                    self.methods[key] = method
            for node in body.named_children:
                if node.type == "constructor_declaration":
                    self.constructor_injections(owner, node)
            if "com.google.inject.AbstractModule" in self.hierarchy(owner.name):
                self.collect_bindings(owner, body)

    def constructor_injections(self, owner, constructor):
        if not INJECT & self.annotation_map(constructor, owner).keys():
            return
        params = {name: declared for name, declared, _ in self.parameters(constructor, owner)}
        for parameter in f(constructor, "parameters").named_children:
            if annotations(parameter):
                params.pop(text(f(parameter, "name")), None)
        for statement in f(constructor, "body").named_children:
            assignment = child(statement, "assignment_expression")
            if assignment is None:
                continue
            left, right = f(assignment, "left"), f(assignment, "right")
            if left.type != "field_access" or text(f(left, "object")) != "this":
                continue
            name = text(f(left, "field"))
            declared = params.get(text(right))
            if name in owner.final_fields and declared and owner.fields.get(name) == declared:
                owner.injected[name] = assignment

    def collect_bindings(self, owner, body):
        if owner.source.test:
            return
        for node in nodes(body, TYPE_NODES | {"object_creation_expression"}):
            if (node.type != "method_invocation" or text(f(node, "name")) != "bind"
                    or f(node, "object") is not None):
                continue
            args = arguments(node)
            if len(args) != 1 or args[0].type != "class_literal":
                continue
            interface = self.java_type(args[0].named_children[0], owner)
            call = node.parent
            # Walk a qualified binding chain and reject named/provider bindings.
            if interface and call.type == "method_invocation" and text(f(call, "name")) == "to":
                targets = arguments(call)
                if len(targets) == 1 and targets[0].type == "class_literal":
                    implementation = self.java_type(targets[0].named_children[0], owner)
                    if implementation:
                        self.bindings[interface].append((implementation, owner, call))
                        continue
            if interface:
                self.other_bindings.add(interface)

    def hierarchy(self, name):
        queue = deque([name])
        seen = set()
        while queue:
            current = queue.popleft()
            if current is None or current in seen or current in self.duplicates:
                continue
            seen.add(current)
            yield current
            if current in self.types:
                queue.extend(self.types[current].parents)

    def compatible(self, expected, actual, boxing=False):
        if expected is None or actual is None:
            return False
        if actual == "<null>":
            return expected not in PRIMITIVES
        if expected == actual or expected in self.hierarchy(actual) or expected in WIDENING.get(actual, ()):
            return True
        if not boxing:
            return False
        for primitive, wrapper in BOXED.items():
            if actual == "java.lang." + wrapper:
                return expected == primitive or expected in WIDENING.get(primitive, ())
        return "java.lang." + BOXED.get(actual, "_") == expected

    def declarations(self, owner, name):
        methods = {}
        for ancestor in self.hierarchy(owner):
            if ancestor not in self.types:
                continue
            for method in self.types[ancestor].methods.get(name, ()):
                if ancestor != owner and "private" in method.flags:
                    continue
                signature = tuple(kind for _, kind, _ in method.params)
                methods.setdefault(signature, method)
        return methods

    def select(self, owner, name, arg_types):
        declarations = self.declarations(owner, name)
        arities = {sig: method for sig, method in declarations.items() if len(sig) == len(arg_types)}
        if not arities:
            return None, "no_source_signature"
        if None in arg_types or any(None in signature for signature in declarations):
            return None, "argument_or_parameter_type_unknown"
        exact = arities.get(tuple(arg_types))
        if exact:
            return exact, None
        for boxing in (False, True):
            matches = [method for sig, method in arities.items()
                       if all(self.compatible(expected, actual, boxing=boxing)
                              for expected, actual in zip(sig, arg_types))]
            if len(matches) == 1:
                return matches[0], None
            if matches:
                return None, "ambiguous_overload"
        return None, "no_compatible_signature"

    def location(self, owner, node):
        return self.evidence.location(owner.source, node)

    def implementations(self, owner, name, arg_types, test):
        if owner is None or None in arg_types:
            return []
        candidates = {}
        declared, _ = self.select(owner, name, arg_types)
        for subtype in self.subtypes.get(owner, ()):
            declaration = self.types[subtype]
            if not test and declaration.source.test:
                continue
            target, _ = self.select(subtype, name, arg_types)
            if (target and target.body and target.owner.name != owner
                    and (declared is None or method_signature(declared) == method_signature(target))):
                candidates[target.id] = target
        return list(candidates.values())

    def build_subtypes(self):
        self.subtypes = defaultdict(list)
        for name in self.types:
            for ancestor in self.hierarchy(name):
                if name != ancestor and ".$anonymous@" not in name:
                    self.subtypes[ancestor].append(name)


class Frame:
    def __init__(self, model, method, exact_receiver=None, exact_arguments=()):
        self.model = model
        self.method = method
        self.owner = method.owner
        self.exact_receiver = exact_receiver
        self.exact_arguments = dict(exact_arguments)
        self.cached = {}
        self.resolutions = {}

    def field(self, owner, name, allow_injection=True):
        for ancestor in self.model.hierarchy(owner):
            java = self.model.types.get(ancestor)
            if java and name in java.fields:
                site = java.injected.get(name) if allow_injection else None
                proof = (java.name, site) if site is not None else None
                return Value(java.fields[name], injection=proof)
        return None

    def local(self, name, site):
        scope = site
        while scope != self.method.node and scope.parent:
            parent = scope.parent
            if parent.type in {"block", "constructor_body", "switch_block_statement_group",
                               "for_statement", "try_with_resources_statement"}:
                for previous in reversed(parent.named_children):
                    if previous.end_byte > scope.start_byte:
                        continue
                    if previous.type == "local_variable_declaration":
                        for decl in previous.children_by_field_name("declarator"):
                            if text(f(decl, "name")) == name:
                                initializer = f(decl, "value")
                                declared = self.model.java_type(f(previous, "type"), self.owner)
                                exact = None
                                if (initializer is not None and "final" in modifiers(previous)
                                        and initializer.type == "object_creation_expression"):
                                    exact = self.model.allocations.get(
                                        (self.owner.source.path, initializer.start_byte))
                                    exact = exact or self.model.java_type(f(initializer, "type"), self.owner)
                                return Value(declared, exact)
            if parent.type == "enhanced_for_statement" and scope == f(parent, "body"):
                if text(f(parent, "name")) == name:
                    return Value(self.model.java_type(f(parent, "type"), self.owner))
            if parent.type == "catch_clause":
                param = child(parent, "catch_formal_parameter")
                if param and text(f(param, "name")) == name:
                    catch_type = child(param, "catch_type")
                    if catch_type and len(catch_type.named_children) == 1:
                        return Value(self.model.java_type(catch_type.named_children[0], self.owner))
                    return Value()
            scope = parent
        for index, (param, declared, final) in enumerate(self.method.params):
            if name == param:
                return Value(declared, self.exact_arguments.get(index) if final else None)
        return None

    def identifier(self, name, site):
        local = self.local(name, site)
        if local is not None:
            return local
        own_field = self.field(self.owner.name, name)
        if own_field is not None:
            return own_field
        outer = self.owner.outer
        if self.owner.enclosing_method is not None:
            node = self.owner.enclosing_method
            key = f"{self.owner.source.path}:{f(node, 'name').start_byte}"
            method = self.model.methods.get(key)
            if method is not None and method is not self.method:
                captured = Frame(self.model, method).local(name, self.owner.node)
                if captured is not None:
                    return captured
        while outer:
            value = self.field(outer, name)
            if value is not None:
                return value
            outer_type = self.model.types.get(outer)
            outer = outer_type.outer if outer_type else None
        declared = self.model.qualify(name, self.owner)
        return Value(declared, type_reference=True)

    def value(self, node):
        if node is None:
            return Value()
        if node not in self.cached:
            self.cached[node] = self.infer(node)
        return self.cached[node]

    def infer(self, node):
        kind = node.type
        if kind == "identifier":
            value = self.identifier(text(node), node)
            return value
        if kind == "this":
            return Value(self.owner.name, self.exact_receiver)
        if kind == "super":
            superclass = child(self.owner.node, "superclass")
            target = self.model.java_type(superclass.named_children[0], self.owner) if superclass else None
            return Value(target)
        if kind == "object_creation_expression":
            declared = self.model.java_type(f(node, "type"), self.owner)
            exact = self.model.allocations.get((self.owner.source.path, node.start_byte), declared)
            return Value(declared, exact)
        if kind == "method_invocation":
            resolution, _ = self.resolve(node)
            if resolution:
                return Value(resolution.return_type)
            return Value()
        if kind == "field_access":
            receiver = f(node, "object")
            base = self.value(receiver).declared
            name = text(f(node, "field"))
            return self.field(base, name, allow_injection=receiver.type == "this") or Value()
        if kind == "parenthesized_expression":
            return self.value(node.named_children[0])
        if kind == "cast_expression":
            return Value(self.model.java_type(f(node, "type"), self.owner))
        if kind == "null_literal":
            return Value("<null>")
        if kind in {"true", "false"}:
            return Value("boolean")
        if kind in {"string_literal", "character_literal"}:
            return Value("java.lang.String" if kind == "string_literal" else "char")
        if kind in {"decimal_integer_literal", "hex_integer_literal", "octal_integer_literal",
                    "binary_integer_literal"}:
            return Value("long" if text(node).lower().endswith("l") else "int")
        if kind in {"decimal_floating_point_literal", "hex_floating_point_literal"}:
            return Value("float" if text(node).lower().endswith("f") else "double")
        return Value()

    def resolve(self, node):
        if node not in self.resolutions:
            self.resolutions[node] = self.resolve_call(node)
        return self.resolutions[node]

    def resolve_call(self, node):
        model = self.model
        receiver = f(node, "object")
        name = text(f(node, "name"))
        values = [self.value(item) for item in arguments(node)]
        arg_types = [value.declared for value in values]
        value = self.value(receiver) if receiver is not None else Value(
            self.owner.name, self.exact_receiver)
        declared, exact = value.declared, value.exact
        if declared is None:
            return None, "receiver_type_unknown"
        if receiver is None:
            # A nested instance can call a method on its lexically enclosing instance.
            outer = self.owner
            while not model.declarations(declared, name) and outer and outer.outer:
                declared, exact = outer.outer, None
                outer = model.types.get(declared)
        method, reason = model.select(declared, name, arg_types)
        if receiver is not None and receiver.type == "super" and reason == "argument_or_parameter_type_unknown":
            # Explicit superclass dispatch has no virtual override. Use the source declaration
            # only when there is one visible signature and all known argument types fit it.
            declarations = model.declarations(declared, name)
            if len(declarations) == 1:
                signature, candidate = next(iter(declarations.items()))
                if (candidate.owner.name == declared and len(signature) == len(arg_types) and None not in signature
                        and all(actual is None or model.compatible(expected, actual, boxing=True)
                                for expected, actual in zip(signature, arg_types))):
                    return Resolution(candidate, "unique_super_source_signature", None, values, [], candidate.returns), None
        if value.type_reference and (method is None or "static" not in method.flags):
            return None, "no_static_source_signature"
        if exact:
            selected, _ = model.select(exact, name, arg_types)
            anonymous_expression = receiver is not None and receiver.type == "object_creation_expression"
            if selected and (exact == declared or anonymous_expression or (
                    method and method_signature(selected) == method_signature(method))):
                return_type = method.returns if method else selected.returns
                return Resolution(selected, "exact_receiver", exact, values, [], return_type), None
        if value.injection and not self.owner.source.test and declared not in model.other_bindings:
            bindings = model.bindings.get(declared, ())
            if len(bindings) == 1:
                implementation, module, binding = bindings[0]
                selected, _ = model.select(implementation, name, arg_types)
                if (selected and declared in model.hierarchy(implementation)
                        and (method is None or method_signature(selected) == method_signature(method))):
                    owner, assignment = value.injection
                    proof = [model.location(model.types[owner], assignment),
                             model.location(module, binding)]
                    return_type = method.returns if method else None
                    return Resolution(selected, "production_injection_binding", implementation,
                                      values, proof, return_type), None
        if method:
            kind = "declared_signature"
            if (method.flags & {"static", "final", "private"}
                    or receiver is not None and receiver.type == "super"
                    or "final" in modifiers(method.owner.node)):
                kind = "direct_signature"
            return Resolution(method, kind, None, values, [], method.returns), None
        if declared not in model.types:
            return None, "receiver_source_missing"
        return None, reason

    def receiver_type(self, node):
        receiver = f(node, "object")
        return self.value(receiver).declared if receiver else self.owner.name


def method_signature(method):
    return tuple(declared for _, declared, _ in method.params)


def method_info(model, method):
    return {
        "id": method.id,
        "owner": method.owner.name,
        "name": method.name,
        "parameter_types": method_signature(method),
        "return_type": method.returns,
        "source": model.location(method.owner, f(method.node, "name")),
        "source_set": "test" if method.owner.source.test else "production",
    }


STOP = TYPE_NODES | {"class_body", "enum_body", "lambda_expression"}


def find_entries(model):
    entries = []
    for method in model.methods.values():
        owner = method.owner
        if method.body is None:
            continue
        ann = model.annotation_map(method.node, owner)
        class_ann = model.annotation_map(owner.node, owner)
        for namespace in sorted(JAX_RS):
            method_path = ann.get(namespace + ".Path")
            class_path = class_ann.get(namespace + ".Path")
            if "public" not in method.flags or not (method_path or class_path):
                continue
            for verb in sorted(HTTP):
                annotation = ann.get(f"{namespace}.{verb}")
                if annotation:
                    entries.append({
                        "kind": "http", "http_method": verb, "method_id": method.id,
                        "class_path_expression": text(f(class_path, "arguments")) if class_path else None,
                        "method_path_expression": text(f(method_path, "arguments")) if method_path else None,
                        "evidence": [model.location(owner, item)
                                     for item in (class_path, method_path, annotation) if item],
                    })
        for annotation in sorted(SUBSCRIBE & ann.keys()):
            if len(method.params) == 1 and "public" in method.flags:
                entries.append({
                    "kind": "event_bus", "method_id": method.id, "annotation": annotation,
                    "event_type": method.params[0][1],
                    "evidence": [model.location(owner, ann[annotation])],
                })
        for annotation in sorted(SPRING_MAPPINGS.keys() & ann.keys()):
            method_path = ann[annotation]
            class_path = class_ann.get(SPRING_REQUEST)
            entries.append({
                "kind": "http", "framework": "spring-mvc",
                "http_method": SPRING_MAPPINGS[annotation], "method_id": method.id,
                "class_path_expression": text(f(class_path, "arguments")) if class_path else None,
                "method_path_expression": text(f(method_path, "arguments")) if f(method_path, "arguments") else None,
                "evidence": [model.location(owner, item) for item in (class_path, method_path) if item],
            })
        frame = Frame(model, method)
        for node in nodes(method.body, STOP):
            if (node.type != "method_invocation" or text(f(node, "name")) != "createNotificationQueue"
                    or frame.receiver_type(node) != QUEUE):
                continue
            for argument in arguments(node):
                value = frame.value(argument)
                if value.declared != QUEUE + ".NotificationQueueHandler" or not value.exact:
                    continue
                handler = model.types.get(value.exact)
                for callback in handler.methods.get("handleReadyNotification", ()) if handler else ():
                    if method_signature(callback) == QUEUE_CALLBACK and callback.body is not None:
                        entries.append({
                            "kind": "notification_queue", "method_id": callback.id,
                            "exact_receiver": value.exact,
                            "evidence": [model.location(owner, node),
                                         model.location(handler, f(callback.node, "name"))],
                        })
    return entries


def state_key(method, receiver=None, exact_arguments=()):
    return method, receiver, tuple(exact_arguments)


def state_id(state):
    return hashlib.sha256(json.dumps(state).encode("utf-8")).hexdigest()


def trace(model, entries):
    pending = deque()
    for entry in entries:
        state = state_key(entry["method_id"], entry.get("exact_receiver"))
        entry["state_id"] = state_id(state)
        pending.append(state)
    traces = {}
    used_methods = {}
    while pending:
        state = pending.popleft()
        key = state_id(state)
        if key in traces:
            continue
        method_id, receiver, exact_arguments = state
        method = model.methods[method_id]
        used_methods[method_id] = method_info(model, method)
        frame = Frame(model, method, receiver, exact_arguments)
        calls = []
        for node in nodes(method.body, STOP):
            if node.type == "lambda_expression":
                for call in nodes(node, TYPE_NODES | {"class_body", "enum_body"}):
                    if call.type == "method_invocation":
                        calls.append(call_site(frame, call) | {"unresolved_reason": "deferred_lambda"})
                continue
            if node.type != "method_invocation":
                continue
            call = call_site(frame, node)
            result, reason = frame.resolve(node)
            if result:
                target = result.target
                used_methods[target.id] = method_info(model, target)
                call.update(target_method_id=target.id, resolution=result.kind)
                if result.evidence:
                    call["binding_evidence"] = result.evidence
                if target.body is None:
                    reason = "dispatch_body_unconfirmed"
                elif result.kind == "declared_signature" and model.implementations(
                        target.owner.name, target.name, [value.declared for value in result.arguments],
                        method.owner.source.test):
                    reason = "virtual_override_unconfirmed"
                else:
                    substitutions = tuple((index, value.exact)
                                          for index, value in enumerate(result.arguments)
                                          if value.exact and ".$anonymous@" in value.exact
                                          and target.params[index][2])
                    next_state = state_key(target.id, result.exact_receiver, substitutions)
                    call["target_state_id"] = state_id(next_state)
                    pending.append(next_state)
            if reason:
                call["unresolved_reason"] = reason
                candidates = model.implementations(
                    call["receiver_type"], call["name"], call["argument_types"], method.owner.source.test)
                if candidates:
                    for target in candidates:
                        used_methods[target.id] = method_info(model, target)
                    call["source_candidate_method_ids"] = [target.id for target in candidates]
            calls.append(call)
        traces[key] = {"method_id": method_id, "exact_receiver": receiver,
                       "exact_arguments": exact_arguments, "calls": calls}
    return {"entries": entries, "methods": used_methods, "states": traces}


def call_site(frame, node):
    args = arguments(node)
    local_arguments = [text(f(arg, "name")) for arg in args if arg.type == "method_invocation"
                       and f(arg, "object") is None and not arguments(arg)]
    return {
        "name": text(f(node, "name")),
        "receiver_type": frame.receiver_type(node),
        "argument_types": [frame.value(item).declared for item in args],
        "source": frame.model.location(frame.owner, f(node, "name")),
        **({"local_argument_calls": local_arguments} if local_arguments else {}),
    }


def read_sources(git, commit, model):
    parser = Parser(Language(tree_sitter_java.language()))
    tree = subprocess.check_output(git + ["ls-tree", "-rz", "--full-tree", commit])
    missing_evidence = []
    parse_errors = []
    module_files = Counter()
    with subprocess.Popen(git + ["cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as blobs:
        for entry in tree.split(b"\0")[:-1]:
            metadata, raw_path = entry.split(b"\t", 1)
            mode, _, oid = metadata.split()
            if not raw_path.endswith(b".java") or mode not in {b"100644", b"100755"}:
                continue
            path = raw_path.decode("utf-8", errors="surrogateescape")
            data = read_blob(blobs, oid)
            if not model.evidence.check(path, data):
                missing_evidence.append(path)
            root = parser.parse(data).root_node
            if root.has_error:
                parse_errors.append(path)
            model.add(path, root)
            module_files[model.sources[-1].module] += 1
        blobs.stdin.close()
        if blobs.wait():
            raise ValueError("git cat-file failed")
    extra = set(model.evidence.by_path) - {source.path for source in model.sources}
    if extra:
        raise ValueError(f"Indexed Java path absent from commit: {min(extra)}")
    return module_files, missing_evidence, parse_errors


def publish(output, payloads):
    output.mkdir(parents=True, exist_ok=True)
    with ExitStack() as cleanup:
        staged = []
        for name, payload in payloads.items():
            with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=output,
                                    prefix=f".{name}-", suffix=".tmp", delete=False) as stream:
                path = Path(stream.name)
                cleanup.callback(path.unlink, missing_ok=True)
                json.dump(payload, stream, indent=2)
                stream.write("\n")
            staged.append((path, output / name))
        for path, destination in staged:
            path.replace(destination)


def discover(repo, revision, index, output, *, embed_source_evidence=False):
    repo = repo.resolve(strict=True)
    git = ["git", "--no-replace-objects", "-c", f"safe.directory={repo.as_posix()}",
           "-C", str(repo)]
    root = Path(subprocess.check_output(git + ["rev-parse", "--show-toplevel"])
                .decode("utf-8").strip()).resolve()
    output = output.resolve()
    if output.is_relative_to(root):
        raise ValueError("Output must be outside the input repository")
    commit = subprocess.check_output(
        git + ["rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}"]
    ).decode("ascii").strip()
    evidence = Evidence(index, commit)
    model = JavaModel(evidence)
    module_files, missing, parse_errors = read_sources(git, commit, model)
    model.finish()
    model.build_subtypes()
    entries = find_entries(model)
    graph = trace(model, entries)
    reasons = Counter()
    resolved = Counter()
    for state in graph["states"].values():
        for call in state["calls"]:
            if "unresolved_reason" in call:
                reasons[call["unresolved_reason"]] += 1
            else:
                resolved[call["resolution"]] += 1
    report = {
        "commit": commit, "repository": evidence.repository,
        "runtime": {"python": sys.version.split()[0], "tree-sitter": version("tree-sitter"),
                    "tree-sitter-java": version("tree-sitter-java")},
        "java_files": sum(module_files.values()),
        "java_files_by_module": dict(sorted(module_files.items())),
        "missing_java_evidence": missing, "java_parse_errors": parse_errors,
        "ambiguous_type_names": sorted(model.duplicates),
        "entries": dict(Counter(entry["kind"] for entry in entries)),
        "entries_by_source_set": {
            role: dict(Counter(entry["kind"] for entry in entries
                               if graph["methods"][entry["method_id"]]["source_set"] == role))
            for role in ("production", "test")
        },
        "traced_states": len(graph["states"]),
        "resolved_calls": dict(sorted(resolved.items())),
        "unresolved_calls": dict(sorted(reasons.items())),
    }
    graph.update(commit=commit, repository=evidence.repository)
    if embed_source_evidence:
        graph["source_fragments"] = {
            row["fragment_id"]: row for rows in evidence.by_path.values() for row in rows
        }
    publish(output, {"flow-discovery.json": graph, "flow-discovery-report.json": report})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--source-index", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--embed-source-evidence", action="store_true",
                        help="Include indexed Java fragments so consumers can work without the index")
    args = parser.parse_args()
    try:
        report = discover(args.repo, args.commit, args.source_index, args.output_dir,
                          embed_source_evidence=args.embed_source_evidence)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Flow discovery failed: {error}\n")
    print(f"{report['commit']}: {report['java_files']} Java files, "
          f"{sum(report['entries'].values())} entries, {report['traced_states']} traced states")


if __name__ == "__main__":
    main()
