#!/usr/bin/env python3
"""HIP-1471 reference implementation: the WorkspaceBlueprint contract, executable.

This is the one machine statement of the rules HIP-1471 writes in prose. Every
runtime that plans or applies a blueprint (the local daemon, the cloud
provisioning plane, the desktop app) MUST produce the same answers as this file
on the fixtures in schemas/workspace-blueprint/v1/fixtures. It is pure: no
network, no clock, no randomness, no filesystem beyond the files it is given.

    python3 scripts/workspace_blueprint.py validate FILE...   # exit 1 on any error
    python3 scripts/workspace_blueprint.py digest FILE        # sha256:<hex> of the canonical form
    python3 scripts/workspace_blueprint.py canonical FILE     # the canonical bytes, to stdout
    python3 scripts/workspace_blueprint.py policy FILE        # effective policy for a {"layers": [...]} file
    python3 scripts/workspace_blueprint.py plan FILE          # the plan for a {"input": {...}} file
    python3 scripts/workspace_blueprint.py migrate FILE       # record migration for a migrate file
    python3 scripts/workspace_blueprint.py export DIR         # verify an unpacked export archive

Validation needs the `jsonschema` package (Draft 2020-12, version 4.18 or
newer). Everything else is the standard library.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import sys
import tarfile
import tempfile
import unicodedata
import urllib.parse
from typing import Any

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_DIR = os.path.join(ROOT, "schemas", "workspace-blueprint", "v1")
SCHEMA_FILES = ("workspace-blueprint", "policy-layers", "plan", "export")

# The newest contract minor this implementation understands. A blueprint whose
# metadata.contract names a newer minor is refused (WB009), never half-read.
CONTRACT_MAJOR = 1
CONTRACT_MINOR = 0

MAX_SAFE_INTEGER = 2**53 - 1

CODES = {
    "WB001": "the document does not match its JSON Schema",
    "WB002": "two entries in one section share an id",
    "WB003": "a reference names an entry that does not exist",
    "WB004": "deployment.default is not one of deployment.modes",
    "WB005": "a mode the blueprint declares cannot be honoured by what it contains",
    "WB006": "a string looks like a raw secret",
    "WB007": "the migrations for a record type do not form an unbroken chain",
    "WB008": "an agent's model does not have the generate role",
    "WB009": "metadata.contract is newer than this implementation",
    "WB010": "a setting's default does not have the setting's type",
    "WB011": "a string is not a well-formed NFC Unicode string",
    "WB012": "a number is not an integer token in the safe range",
    "WB013": "an object repeats a member name",
    "POL002": "a policy layer is out of order or repeated",
    "PLN001": "the plan asks for a mode the blueprint does not offer",
    "PLN002": "an answer names a setting the blueprint does not declare",
    "PLN003": "an answer does not have its setting's type",
    "PLN004": "a resolution names no conflict it can settle, or is neither local nor target",
    "EXP001": "an export archive does not match its manifest",
}


class BlueprintError(Exception):
    def __init__(self, code: str, where: str, msg: str) -> None:
        super().__init__(f"{code} {where}: {msg}")
        self.code, self.where, self.msg = code, where, msg


class Failed(Exception):
    """One or more BlueprintErrors, raised by operations that cannot proceed."""

    def __init__(self, errors: list[BlueprintError]) -> None:
        super().__init__("; ".join(str(e) for e in errors))
        self.errors = errors


# --------------------------------------------------------------------------
# Parsing (HIP-1471 section 3): judged on the text, so every runtime agrees
# --------------------------------------------------------------------------

class _NumberToken(float):
    """A JSON number written with a fraction or exponent. Never an integer here, even 1.0."""


def parse(text: str) -> tuple[Any, list[BlueprintError]]:
    """Parse JSON text. Duplicate member names (WB013) and fraction or exponent
    number tokens (WB012) are reported here, because no later stage can see them."""
    errs: list[BlueprintError] = []

    def pairs(items: list[tuple[str, Any]]) -> dict:
        out: dict = {}
        for k, v in items:
            if k in out:
                errs.append(BlueprintError("WB013", "/", f"member {k!r} appears twice"))
            out[k] = v
        return out

    def constant(c: str):
        errs.append(BlueprintError("WB012", "/", f"{c} is not a JSON number"))
        return None

    try:
        doc = json.loads(text, object_pairs_hook=pairs, parse_float=_NumberToken, parse_constant=constant)
    except json.JSONDecodeError as e:
        return None, [BlueprintError("WB001", "/", f"not JSON: {e.msg} at line {e.lineno} column {e.colno}")]
    return doc, errs


def load(path: str) -> tuple[Any, list[BlueprintError]]:
    with open(path, encoding="utf-8") as fh:
        return parse(fh.read())


def load_json(path: str) -> Any:
    doc, errs = load(path)
    if errs:
        raise Failed(errs)
    return doc


# --------------------------------------------------------------------------
# Canonical form and digest (HIP-1471 section 3)
# --------------------------------------------------------------------------

def _wellformed(s: str) -> bool:
    try:
        s.encode("utf-8")
    except UnicodeEncodeError:  # a lone surrogate
        return False
    return unicodedata.normalize("NFC", s) == s


def _check_value(v: Any, where: str, errs: list[BlueprintError]) -> None:
    """Integers only, safe range, well-formed NFC strings. These make RFC 8785 exact."""
    if isinstance(v, bool) or v is None:
        return
    if isinstance(v, float):
        errs.append(BlueprintError("WB012", where or "/", f"{float(v)!r} is not an integer token"))
    elif isinstance(v, int):
        if abs(v) > MAX_SAFE_INTEGER:
            errs.append(BlueprintError("WB012", where or "/", f"{v} is outside +/-(2^53-1)"))
    elif isinstance(v, str):
        if not _wellformed(v):
            errs.append(BlueprintError("WB011", where or "/", "string is not well-formed NFC"))
    elif isinstance(v, list):
        for i, x in enumerate(v):
            _check_value(x, f"{where}/{i}", errs)
    elif isinstance(v, dict):
        for k, x in v.items():
            if not _wellformed(k):
                errs.append(BlueprintError("WB011", f"{where}/{_ptr(k)}", "member name is not well-formed NFC"))
            _check_value(x, f"{where}/{_ptr(k)}", errs)


def _ptr(k: str) -> str:
    try:
        return k.replace("~", "~0").replace("/", "~1").encode("utf-8").decode("utf-8")
    except UnicodeEncodeError:
        return k.encode("utf-8", "backslashreplace").decode("ascii")


def canonical(v: Any) -> bytes:
    """RFC 8785 (JCS) for the integer-only, well-formed-NFC documents this contract allows."""
    errs: list[BlueprintError] = []
    _check_value(v, "", errs)
    if errs:
        raise Failed(errs)
    return _jcs(v).encode("utf-8")


def _jcs(v: Any) -> str:
    if v is None:
        return "null"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        # json.dumps with ensure_ascii=False escapes exactly what ECMAScript
        # JSON.stringify escapes for well-formed strings: " \ and U+0000..U+001F
        # (\b \f \n \r \t short forms, the rest as lowercase \u00xx).
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        return "[" + ",".join(_jcs(x) for x in v) + "]"
    if isinstance(v, dict):
        # JCS orders members by their names' UTF-16 code units, not code points.
        keys = sorted(v.keys(), key=lambda k: k.encode("utf-16-be"))
        return "{" + ",".join(json.dumps(k, ensure_ascii=False) + ":" + _jcs(v[k]) for k in keys) + "}"
    raise BlueprintError("WB001", "", f"unsupported JSON value {type(v).__name__}")


def digest(v: Any) -> str:
    return "sha256:" + hashlib.sha256(canonical(v)).hexdigest()


# --------------------------------------------------------------------------
# Schemas
# --------------------------------------------------------------------------

_validators: dict[str, Any] = {}


def _validator(name: str):
    if not _validators:
        import jsonschema
        from referencing import Registry, Resource

        resources = []
        loaded = {}
        for n in SCHEMA_FILES:
            with open(os.path.join(SCHEMA_DIR, f"{n}.schema.json"), encoding="utf-8") as fh:
                schema = json.load(fh)
            jsonschema.Draft202012Validator.check_schema(schema)
            loaded[n] = schema
            resources.append((schema["$id"], Resource.from_contents(schema)))
        registry = Registry().with_resources(resources)
        for n, schema in loaded.items():
            _validators[n] = jsonschema.Draft202012Validator(schema, registry=registry)
    return _validators[name]


def schema_errors(name: str, doc: Any) -> list[BlueprintError]:
    out = []
    for e in _validator(name).iter_errors(doc):
        where = "/" + "/".join(_ptr(str(p)) for p in e.absolute_path)
        out.append(BlueprintError("WB001", where, e.message))
    return out


# --------------------------------------------------------------------------
# Validation (HIP-1471 section 4)
# --------------------------------------------------------------------------

with open(os.path.join(SCHEMA_DIR, "secret-shapes.json"), encoding="utf-8") as _fh:
    SECRET_SHAPES = [re.compile(p["pattern"]) for p in json.load(_fh)["patterns"]]


def looks_secret(s: str) -> bool:
    return any(p.search(s) for p in SECRET_SHAPES)


SECTIONS_WITH_IDS = ("models", "apps", "skills", "agents", "triggers", "routines", "evaluations")
PLACEHOLDER = re.compile(r"\{\{(.*?)\}\}")
SETTING_PLACEHOLDER = re.compile(r"^settings\.([a-z][a-z0-9_]{0,62}(?:\.[a-z][a-z0-9_]{0,62}){0,3})$")
CRON_RANGES = ((0, 59), (0, 23), (1, 31), (1, 12), (0, 7))
NETWORK_GRANT = re.compile(r"^(connector|network):")


def _strings(v: Any, where: str):
    """Every string in a document, member names included, with its JSON Pointer."""
    if isinstance(v, str):
        yield where, v
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from _strings(x, f"{where}/{i}")
    elif isinstance(v, dict):
        for k, x in v.items():
            yield f"{where}/{_ptr(k)}", k
            yield from _strings(x, f"{where}/{_ptr(k)}")


def scan_secrets(doc: Any, errs: list[BlueprintError]) -> None:
    for where, s in _strings(doc, ""):
        if looks_secret(s):
            errs.append(BlueprintError("WB006", where or "/", "value has the shape of a credential"))


def _cron_ok(expr: str) -> bool:
    for field, (lo, hi) in zip(expr.split(" "), CRON_RANGES):
        for item in field.split(","):
            body, slash, step = item.partition("/")
            if slash and (not step.isdigit() or int(step) < 1):
                return False
            if body == "*":
                continue
            a, dash, b = body.partition("-")
            if not a.isdigit() or (dash and not b.isdigit()):
                return False
            first, last = int(a), int(b) if b else int(a)
            if not (lo <= first <= last <= hi):
                return False
    return True


def validate(doc: Any, parse_errors: list[BlueprintError] | None = None) -> list[BlueprintError]:
    """Every error, sorted by (code, where). An empty list means valid."""
    errs: list[BlueprintError] = list(parse_errors or [])
    if doc is None and errs:  # the text was not JSON
        return _sorted(errs)
    _check_value(doc, "", errs)
    if errs:  # malformed strings and numbers cannot be schema-checked reliably
        return _sorted(errs)
    errs.extend(schema_errors("workspace-blueprint", doc))
    scan_secrets(doc, errs)
    if errs:  # cross-reference rules assume the shape is right
        return _sorted(errs)
    _semantic(doc, errs)
    return _sorted(errs)


def validate_text(text: str) -> list[BlueprintError]:
    doc, errs = parse(text)
    return validate(doc, errs)


def _sorted(errs: list[BlueprintError]) -> list[BlueprintError]:
    seen, out = set(), []
    for e in sorted(errs, key=lambda e: (e.code, e.where, e.msg)):
        if (e.code, e.where, e.msg) not in seen:
            seen.add((e.code, e.where, e.msg))
            out.append(e)
    return out


def _unique(items, where_of, label, errs) -> dict:
    seen: dict = {}
    for i, (key, entry) in enumerate(items):
        if key in seen:
            errs.append(BlueprintError("WB002", where_of(i), f"{label} {key!r} repeats"))
        seen[key] = entry
    return seen


def _semantic(doc: dict, errs: list[BlueprintError]) -> None:
    import jsonschema

    meta = doc["metadata"]
    major, minor = (int(x) for x in meta["contract"].split("."))
    if major != CONTRACT_MAJOR or minor > CONTRACT_MINOR:
        errs.append(BlueprintError("WB009", "/metadata/contract",
                                   f"{meta['contract']} is newer than {CONTRACT_MAJOR}.{CONTRACT_MINOR}"))

    ids = {s: _unique([(e["id"], e) for e in doc.get(s, [])], lambda i, s=s: f"/{s}/{i}/id", s, errs)
           for s in SECTIONS_WITH_IDS}
    types = _unique([(e["type"], e) for e in doc.get("schemas", [])], lambda i: f"/schemas/{i}/type", "type", errs)
    settings = _unique([(e["key"], e) for e in doc.get("settings", [])], lambda i: f"/settings/{i}/key", "setting", errs)
    _unique([((e["app"], e["name"]), e) for e in doc.get("secrets", [])], lambda i: f"/secrets/{i}", "secret", errs)
    grants = set(doc.get("permissions", []))

    def ref(where: str, section: str, value: str) -> None:
        if value not in ids[section]:
            errs.append(BlueprintError("WB003", where, f"no {section} entry {value!r}"))

    def placeholders(where: str, text: str) -> None:
        for m in PLACEHOLDER.finditer(text):
            sm = SETTING_PLACEHOLDER.match(m.group(1))
            if sm is None:
                errs.append(BlueprintError("WB003", where, f"{m.group(0)!r} is not a {{{{settings.<key>}}}} placeholder"))
            elif sm.group(1) not in settings:
                errs.append(BlueprintError("WB003", where, f"no setting {sm.group(1)!r}"))

    for i, s in enumerate(doc.get("settings", [])):
        if "default" in s:
            want = {"string": str, "integer": int, "boolean": bool}[s["type"]]
            got = s["default"]
            if not isinstance(got, want) or (want is int and isinstance(got, bool)):
                errs.append(BlueprintError("WB010", f"/settings/{i}/default", f"is not a {s['type']}"))
    for i, s in enumerate(doc.get("secrets", [])):
        ref(f"/secrets/{i}/app", "apps", s["app"])

    dep = doc["deployment"]
    if dep["default"] not in dep["modes"]:
        errs.append(BlueprintError("WB004", "/deployment/default", f"{dep['default']!r} is not in modes"))

    for i, s in enumerate(doc.get("schemas", [])):
        try:
            jsonschema.Draft202012Validator.check_schema(s["schema"])
        except jsonschema.SchemaError as e:
            errs.append(BlueprintError("WB001", f"/schemas/{i}/schema", f"not a valid JSON Schema: {e.message}"))
    for i, a in enumerate(doc.get("agents", [])):
        ref(f"/agents/{i}/model", "models", a["model"])
        m = ids["models"].get(a["model"])
        if m is not None and m["role"] != "generate":
            errs.append(BlueprintError("WB008", f"/agents/{i}/model", f"{a['model']!r} has role {m['role']!r}"))
        for j, s in enumerate(a.get("skills", [])):
            ref(f"/agents/{i}/skills/{j}", "skills", s)
        if "instructions" in a:
            placeholders(f"/agents/{i}/instructions", a["instructions"])
    for i, t in enumerate(doc.get("triggers", [])):
        if t["kind"] == "record" and t["type"] not in types:
            errs.append(BlueprintError("WB003", f"/triggers/{i}/type", f"no schema {t['type']!r}"))
        if t["kind"] == "schedule" and not _cron_ok(t["cron"]):
            errs.append(BlueprintError("WB001", f"/triggers/{i}/cron", f"{t['cron']!r} has a field out of range"))
    for i, r in enumerate(doc.get("routines", [])):
        ref(f"/routines/{i}/agent", "agents", r["agent"])
        ref(f"/routines/{i}/trigger", "triggers", r["trigger"])
        placeholders(f"/routines/{i}/instructions", r["instructions"])
        for j, g in enumerate(r.get("permissions", [])):
            if g not in grants:
                errs.append(BlueprintError("WB003", f"/routines/{i}/permissions/{j}", f"{g!r} is not in permissions"))
    for i, e in enumerate(doc.get("evaluations", [])):
        ref(f"/evaluations/{i}/routine", "routines", e["routine"])
        _unique([(c["id"], c) for c in e["cases"]], lambda j, i=i: f"/evaluations/{i}/cases/{j}/id", "case", errs)
        for j, c in enumerate(e["cases"]):
            rec = c["expect"].get("record")
            if rec is not None and rec not in types:
                errs.append(BlueprintError("WB003", f"/evaluations/{i}/cases/{j}/expect/record", f"no schema {rec!r}"))
    ob = doc.get("onboarding")
    if ob is not None:
        ref("/onboarding/firstResult/routine", "routines", ob["firstResult"]["routine"])
        interview = ob.get("interview", [])
        _unique([(q["id"], q) for q in interview], lambda i: f"/onboarding/interview/{i}/id", "question", errs)
        for i, q in enumerate(interview):
            if q["setting"] not in settings:
                errs.append(BlueprintError("WB003", f"/onboarding/interview/{i}/setting", f"no setting {q['setting']!r}"))

    # WB007: per type, migrations are contiguous single steps that end at the schema's revision.
    by_type: dict[str, list[tuple[int, dict]]] = {}
    for i, m in enumerate(doc.get("migrations", [])):
        by_type.setdefault(m["type"], []).append((i, m))
    for t, ms in by_type.items():
        if t not in types:
            errs.append(BlueprintError("WB003", f"/migrations/{ms[0][0]}/type", f"no schema {t!r}"))
            continue
        rev = types[t]["revision"]
        ms.sort(key=lambda im: im[1]["from"])
        for i, m in ms:
            if m["to"] != m["from"] + 1:
                errs.append(BlueprintError("WB007", f"/migrations/{i}", "to must be from + 1"))
        froms = [m["from"] for _, m in ms]
        if len(set(froms)) != len(froms):
            errs.append(BlueprintError("WB007", f"/migrations/{ms[0][0]}", f"two migrations of {t!r} start at one revision"))
        elif ms[-1][1]["to"] != rev or froms != list(range(froms[0], froms[0] + len(froms))):
            errs.append(BlueprintError("WB007", f"/migrations/{ms[0][0]}",
                                       f"{t!r} migrations must run unbroken up to revision {rev}"))
    for t, s in types.items():
        if s["revision"] > 1 and t not in by_type:
            errs.append(BlueprintError("WB007", "/schemas", f"{t!r} is at revision {s['revision']} with no migrations"))

    # WB005: what each declared mode needs (HIP-1471 section 7).
    modes = set(dep["modes"])
    pol = doc.get("policy", {})
    for mode in sorted(modes & {"local", "sovereign"}):
        for i, m in enumerate(doc.get("models", [])):
            if "local" not in m["placements"]:
                errs.append(BlueprintError("WB005", f"/models/{i}/placements",
                                           f"mode {mode} is declared but this model has no local placement"))
        if pol.get("fallback") == "cloud":
            errs.append(BlueprintError("WB005", "/policy/fallback", f"mode {mode} is declared, fallback cannot be cloud"))
        if pol.get("telemetry") == "aggregate":
            errs.append(BlueprintError("WB005", "/policy/telemetry", f"mode {mode} cannot ship aggregate telemetry"))
    if "local" in modes and ob is not None:
        first = ids["routines"].get(ob["firstResult"]["routine"])
        if first is not None:
            for g in first.get("permissions", []):
                if NETWORK_GRANT.match(g):
                    errs.append(BlueprintError("WB005", "/onboarding/firstResult/routine",
                                               f"mode local is declared but the first result needs {g!r}"))


# --------------------------------------------------------------------------
# Policy precedence (HIP-1471 section 8)
# --------------------------------------------------------------------------

LAYER_ORDER = ("platform", "organization", "mode", "blueprint", "user")
TELEMETRY = ("off", "local", "aggregate")
SEND = ("draft", "confirm", "send")

# What choosing a mode adds as a layer. Fixed here so no runtime invents its own.
# `constrain: False` means the mode turns egress default to deny but contributes
# no host list of its own: the hosts are whatever every other layer allows.
MODE_LAYERS = {
    "local": {"policy": {"egress": {"default": "deny", "allow": []}, "fallback": "none", "telemetry": "local"},
              "constrain": True},
    "sovereign": {"policy": {"egress": {"default": "deny"}, "fallback": "none", "telemetry": "local"},
                  "constrain": False},
    "hybrid": {"policy": {"egress": {"default": "deny"}}, "constrain": False},
    "cloud": {"policy": {}, "constrain": False},
}

# What an effective field is until a layer that may open it does: the most restrictive value.
DEFAULTS = {"telemetry": "off", "fallback": "none", "sendMode": "draft"}

# Only these layers may open a field from its restrictive default. Every other
# layer (mode, blueprint, user) and every later opener can only narrow.
OPENERS = ("platform", "organization")

ORDERS = {
    "telemetry": lambda a, b: TELEMETRY.index(a) < TELEMETRY.index(b),
    "fallback": lambda a, b: a == "none" and b != "none",
    "sendMode": lambda a, b: SEND.index(a) < SEND.index(b),
}


def effective_policy(layers: list[dict]) -> dict:
    """Combine ordered layers (section 8). Only the first opener may move a field
    off its restrictive default; everything after it only narrows."""
    errs = schema_errors("policy-layers", {"layers": layers})
    if errs:
        raise Failed(errs)
    names = [l["layer"] for l in layers]
    if names != [n for n in LAYER_ORDER if n in names]:
        raise Failed([BlueprintError("POL002", "/layers", f"layers {names} are not a subsequence of {list(LAYER_ORDER)}")])

    value: dict[str, Any] = dict(DEFAULTS)
    src: dict[str, str] = {f: "default" for f in DEFAULTS}
    opened: set[str] = set()

    # Egress: closed (deny, no hosts) until an opener opens it. allow None means "any host".
    eg_default, allow = "deny", set()
    src["egress.default"] = src["egress.allow"] = "default"
    eg_opened = False
    retention = None
    caps: dict[str, int] = {}
    currency = None
    clash: list[str] = []

    for l in layers:
        name = l["layer"]
        p = l.get("policy", {})
        constrain = True
        if name == "mode":
            p = MODE_LAYERS[l["mode"]]["policy"]
            constrain = MODE_LAYERS[l["mode"]]["constrain"]
        for f, tighter in ORDERS.items():
            if f not in p:
                continue
            if name in OPENERS and f not in opened:
                opened.add(f)
                value[f], src[f] = p[f], name
            elif tighter(p[f], value[f]):
                value[f], src[f] = p[f], name
        eg = p.get("egress")
        if eg is not None:
            if name in OPENERS and not eg_opened:
                eg_opened = True
                if eg["default"] == "allow":
                    eg_default, allow = "allow", None
                else:
                    eg_default, allow = "deny", set(eg.get("allow", []))
                src["egress.default"] = src["egress.allow"] = name
            elif eg["default"] == "deny":
                if eg_default != "deny":
                    eg_default, src["egress.default"] = "deny", name
                if allow is None:
                    # Closing an opener's "any host" leaves no hosts: a later layer cannot name new ones.
                    allow, src["egress.allow"] = set(), name
                if constrain:
                    hosts = set(eg.get("allow", []))
                    narrowed = hosts if allow is None else allow & hosts
                    if allow is None or narrowed != allow:
                        src["egress.allow"] = name
                    allow = narrowed
        if "retentionDays" in p and (retention is None or p["retentionDays"] < retention):
            retention, src["retentionDays"] = p["retentionDays"], name
        b = l.get("budgets")
        if b is not None and any(f in b for f in ("monthlyMinor", "perRunMinor")):
            if currency is None:
                currency, src["budgets.currency"] = b["currency"], name
            if b["currency"] != currency:
                clash.append(name)
                continue
            for f in ("monthlyMinor", "perRunMinor"):
                if f in b and (f not in caps or b[f] < caps[f]):
                    caps[f], src[f"budgets.{f}"] = b[f], name

    egress: dict[str, Any] = {"default": eg_default}
    if eg_default == "deny":
        egress["allow"] = sorted(allow or set())
    else:
        src.pop("egress.allow")
    result: dict[str, Any] = {"egress": egress, **value}
    if retention is not None:
        result["retentionDays"] = retention
    if currency is not None:
        if clash:
            # Caps in two currencies cannot be compared, so nothing may be spent until they agree.
            caps = {"monthlyMinor": 0, "perRunMinor": 0}
            src["budgets.monthlyMinor"] = src["budgets.perRunMinor"] = "currency-conflict"
        result["budgets"] = {"currency": currency, **caps}
        if clash:
            result["budgets"]["currencyConflict"] = clash

    # Grants: the blueprint asks; the organization AND the user consent. A missing consenting layer consents to nothing.
    by_name = {l["layer"]: l for l in layers}
    if "blueprint" in by_name:
        asked = set(by_name["blueprint"]["permissions"])
        granted = asked
        for who in ("organization", "user"):
            granted = granted & set(by_name.get(who, {}).get("consent", []))
        result["permissions"] = {"granted": sorted(granted), "withheld": sorted(asked - granted)}
    result["sources"] = dict(sorted(src.items()))
    return result


# --------------------------------------------------------------------------
# Resources, the workspace document, and the upgrade merge (sections 5 and 10)
# --------------------------------------------------------------------------

# Apply order. Deletes and retires run in the reverse order.
APPLY_ORDER = ("deployment", "policy", "budgets", "permissions", "settings", "secrets", "schemas", "migrations",
               "models", "skills", "apps", "agents", "triggers", "routines", "evaluations", "onboarding")
SINGLETONS = ("deployment", "policy", "budgets", "onboarding")
LIST_KEY = {"schemas": lambda e: e["type"], "settings": lambda e: e["key"],
            "secrets": lambda e: f"{e['app']}/{e['name']}", "migrations": lambda e: f"{e['type']}/{e['from']}",
            **{s: (lambda e: e["id"]) for s in SECTIONS_WITH_IDS}}


def resources(doc: dict) -> dict[str, Any]:
    """A blueprint as a flat map of resource keys (section 5.1)."""
    out: dict[str, Any] = {}
    for s in SINGLETONS:
        if s in doc:
            out[s] = doc[s]
    for s, key in LIST_KEY.items():
        for e in doc.get(s, []):
            out[f"{s}/{key(e)}"] = e
    for g in doc.get("permissions", []):
        out[f"permissions/{g}"] = g
    return out


def _order(key: str) -> tuple[int, str]:
    return (APPLY_ORDER.index(key.split("/")[0]), key)


def document(res: dict[str, Any], target: dict) -> tuple[dict, dict[str, list[str]]]:
    """The inverse of resources(): a workspace document in canonical resource order,
    carrying the target's identity. Also returns, per list section, the key at each index."""
    doc: dict[str, Any] = {"apiVersion": target["apiVersion"], "kind": target["kind"],
                           "metadata": copy.deepcopy(target["metadata"])}
    index: dict[str, list[str]] = {}
    for k in sorted(res, key=_order):
        section = k.split("/")[0]
        if section in SINGLETONS:
            doc[section] = copy.deepcopy(res[k])
        else:
            doc.setdefault(section, []).append(copy.deepcopy(res[k]))
            index.setdefault(section, []).append(k)
    return doc, index


MISSING = object()


def merge(base: dict, local: dict, target: dict, resolutions: dict[str, str] | None = None) -> dict:
    """Three-way merge of resource maps (section 10). base: what the installed version shipped.
    local: what the workspace holds now. target: the new version. resolutions: {"<resource>#<field>": "local"|"target"}."""
    resolutions = dict(resolutions or {})
    wrong = [k for k, v in sorted(resolutions.items()) if v not in ("local", "target")]
    if wrong:
        raise Failed([BlueprintError("PLN004", f"/resolutions/{_ptr(k)}", "must be local or target") for k in wrong])
    used: set[str] = set()
    keys = sorted(set(base) | set(local) | set(target), key=_order)
    result: dict[str, Any] = {}
    conflicts: list[dict] = []

    def choose(k: str, field: str) -> str | None:
        r = resolutions.get(f"{k}#{field}")
        if r is not None:
            used.add(f"{k}#{field}")
        return r

    for k in keys:
        b, l, t = base.get(k, MISSING), local.get(k, MISSING), target.get(k, MISSING)
        if l == t:
            if l is not MISSING:
                result[k] = l
            continue
        if l == b:  # untouched locally: upstream wins, including its deletion
            if t is not MISSING:
                result[k] = t
            continue
        if t == b:  # untouched upstream: the local edit (or local deletion) stands
            if l is not MISSING:
                result[k] = l
            continue
        if isinstance(b, dict) and isinstance(l, dict) and isinstance(t, dict):
            merged, fields = _merge_fields(b, l, t)
            for f in fields:
                pick = choose(k, f)
                if pick == "target":
                    if f in t:
                        merged[f] = t[f]
                    else:
                        merged.pop(f, None)
                elif pick != "local":
                    conflicts.append({"resource": k, "field": f, "reason": "changed on both sides"})
            result[k] = merged
            continue
        pick = choose(k, "*")
        winner = t if pick == "target" else l
        if pick is None:
            conflicts.append({"resource": k, "field": "*", "reason": "changed on both sides"})
        if winner is not MISSING:
            result[k] = winner  # an unresolved conflict holds the local value
    unused = sorted(set(resolutions) - used)

    actions = _actions(local, result)
    return {"actions": actions, "conflicts": conflicts,
            "result": {k: result[k] for k in sorted(result, key=_order)}, "unused": unused}


def _actions(local: dict, result: dict) -> list[dict]:
    """The ordered action list that turns the workspace's resources into the result (section 9.2)."""
    actions = []
    for k in sorted(set(local) | set(result), key=_order):
        before, after = local.get(k, MISSING), result.get(k, MISSING)
        if before is MISSING:
            actions.append({"op": "create", "resource": k})
        elif after is MISSING:
            # Record types are never dropped: their records outlive the blueprint.
            actions.append({"op": "retire" if k.startswith("schemas/") else "delete", "resource": k})
        elif before != after:
            a = {"op": "update", "resource": k}
            if k.startswith("schemas/") and after["revision"] > before["revision"]:
                a["migrate"] = {"from": before["revision"], "to": after["revision"]}
            actions.append(a)
    forward = [a for a in actions if a["op"] in ("create", "update")]
    backward = sorted((a for a in actions if a["op"] in ("delete", "retire")), key=lambda a: _order(a["resource"]),
                      reverse=True)
    return forward + backward


# Fields whose value is a set of names: both sides' additions and removals combine.
SET_FIELDS = ("permissions", "skills", "tools")


def _merge_fields(b: dict, l: dict, t: dict) -> tuple[dict, list[str]]:
    """One level deep: a field's value is compared whole, except SET_FIELDS, merged as sets."""
    out, conflicts = {}, []
    for f in sorted(set(b) | set(l) | set(t)):
        bv, lv, tv = b.get(f, MISSING), l.get(f, MISSING), t.get(f, MISSING)
        if lv == tv:
            v = lv
        elif lv == bv:
            v = tv
        elif tv == bv:
            v = lv
        elif f in SET_FIELDS and all(x is MISSING or isinstance(x, list) for x in (bv, lv, tv)):
            bs, ls, ts = (set() if x is MISSING else set(x) for x in (bv, lv, tv))
            v = sorted((ts - (bs - ls)) | (ls - bs))
        else:
            conflicts.append(f)
            v = lv
        if v is not MISSING:
            out[f] = v
    return out, conflicts


# --------------------------------------------------------------------------
# Plan (section 9.2) and the apply key (section 5.2)
# --------------------------------------------------------------------------

def _validation_conflicts(doc: dict, index: dict[str, list[str]]) -> list[dict]:
    out = []
    for e in validate(doc):
        parts = e.where.split("/")
        section = parts[1] if len(parts) > 1 else ""
        if section in index and len(parts) > 2 and parts[2].isdigit():
            resource = index[section][int(parts[2])]
        else:
            resource = section or "*"
        out.append({"resource": resource, "field": e.code, "reason": e.msg})
    return out


def _schema_conflicts(local: dict, result: dict) -> list[dict]:
    """A record type's schema changes only with a higher revision, or its records would not be migrated."""
    out = []
    for k, after in result.items():
        before = local.get(k)
        if not k.startswith("schemas/") or before is None:
            continue
        if after["revision"] < before["revision"]:
            out.append({"resource": k, "field": "revision", "reason": "revision went down"})
        elif after["schema"] != before["schema"] and after["revision"] == before["revision"]:
            out.append({"resource": k, "field": "revision", "reason": "schema changed without a revision increase"})
    return out


def plan(inp: dict) -> dict:
    target = inp["blueprint"]
    errs = validate(target)
    if errs:
        raise Failed(errs)
    ws = inp["workspace"]
    if ws["revision"] > 0:
        for part in ("installed", "document"):
            errs += [BlueprintError(e.code, f"/workspace/{part}{e.where}", e.msg) for e in validate(ws[part])]
        if errs:
            raise Failed(errs)
    mode = inp["mode"]
    if mode not in target["deployment"]["modes"]:
        raise Failed([BlueprintError("PLN001", "/mode", f"{mode!r} is not in deployment.modes")])
    given = [l["layer"] for l in inp.get("layers", [])]
    allowed = ("platform", "organization", "user")
    if given != [n for n in allowed if n in given]:
        raise Failed([BlueprintError("POL002", "/layers", f"input layers {given} are not a subsequence of {list(allowed)}")])

    # Answers: every declared setting, answered or defaulted.
    declared = {s["key"]: s for s in target.get("settings", [])}
    answers: dict[str, Any] = {}
    bad = []
    for k, v in sorted(inp.get("answers", {}).items()):
        s = declared.get(k)
        if s is None:
            bad.append(BlueprintError("PLN002", f"/answers/{_ptr(k)}", f"no setting {k!r}"))
            continue
        want = {"string": str, "integer": int, "boolean": bool}[s["type"]]
        if (not isinstance(v, want) or (want is int and isinstance(v, bool))
                or (want is int and abs(v) > MAX_SAFE_INTEGER) or (want is str and not _wellformed(v))):
            bad.append(BlueprintError("PLN003", f"/answers/{_ptr(k)}", f"is not a {s['type']} this contract can hold"))
            continue
        answers[k] = v
    if bad:
        raise Failed(bad)
    for k, s in sorted(declared.items()):
        if k not in answers and "default" in s:
            answers[k] = s["default"]
    scan: list[BlueprintError] = []
    scan_secrets(answers, scan)
    if scan:
        raise Failed(scan)

    base, local = ({}, {}) if ws["revision"] == 0 else (resources(ws["installed"]), resources(ws["document"]))
    tgt = resources(target)
    resolutions = inp.get("resolutions", {})
    m = merge(base, local, tgt, resolutions)
    result = m["result"]
    doc, index = document(result, target)
    found = _validation_conflicts(doc, index)
    # A "<resource>#*": "target" resolution settles a validation conflict on that resource by
    # taking target's version of it (removing it if target has none). Nothing else can. Settling
    # one can expose another (a removed routine leaves its evaluation dangling), so repeat until
    # nothing more applies.
    pending = list(m["unused"])
    while True:
        applied = []
        for key in pending:
            res, _, field = key.rpartition("#")
            if field == "*" and resolutions[key] == "target" and any(c["resource"] == res for c in found):
                if res in tgt:
                    result[res] = tgt[res]
                else:
                    result.pop(res, None)
                applied.append(key)
        if not applied:
            break
        pending = [k for k in pending if k not in applied]
        doc, index = document(result, target)
        found = _validation_conflicts(doc, index)
    unused = pending
    if unused:
        raise Failed([BlueprintError("PLN004", f"/resolutions/{_ptr(u)}", "settles no conflict of this plan") for u in unused])
    result = {k: result[k] for k in sorted(result, key=_order)}
    doc, index = document(result, target)
    conflicts = m["conflicts"] + _schema_conflicts(local, result) + _validation_conflicts(doc, index)

    layers = [l for l in inp.get("layers", []) if l["layer"] in ("platform", "organization")]
    layers.append({"layer": "mode", "mode": mode})
    bp_layer: dict[str, Any] = {"layer": "blueprint", "permissions": doc.get("permissions", [])}
    for f in ("policy", "budgets"):
        if f in doc:
            bp_layer[f] = doc[f]
    layers.append(bp_layer)
    user = [l for l in inp.get("layers", []) if l["layer"] == "user"]
    layers += user
    policy = effective_policy(layers)

    # The consent screen asks the user for exactly the grants the organization allows and the user has not given.
    user_consent = set(user[0]["consent"]) if user else set()
    org = [l for l in layers if l["layer"] == "organization"]
    org_consent = set(org[0]["consent"]) if org else set()
    consent = sorted((set(doc.get("permissions", [])) & org_consent) - user_consent)

    withheld = set(policy["permissions"]["withheld"])
    present = set(inp.get("secrets", []))
    missing_secrets = {(s["app"], s["name"]) for s in doc.get("secrets", [])
                       if s["required"] and f"{s['app']}/{s['name']}" not in present}
    eg = policy["egress"]
    closed = eg["default"] == "deny" and not eg["allow"]
    disabled = []
    for r in doc.get("routines", []):
        grants = r.get("permissions", [])
        reasons = [f"withheld:{g}" for g in grants if g in withheld]
        if closed:
            reasons += [f"egress-closed:{g}" for g in grants if NETWORK_GRANT.match(g)]
        elif eg["default"] == "deny":
            reasons += [f"egress:{g[8:]}" for g in grants if g.startswith("network:") and g[8:] not in eg["allow"]]
        apps = {g.split(":", 1)[1] for g in grants if g.startswith(("read:", "write:"))}
        reasons += [f"secret:{a}/{n}" for a, n in sorted(missing_secrets) if a in apps]
        for reason in reasons:
            disabled.append({"routine": r["id"], "reason": reason})

    downloads = []
    if mode != "cloud":
        for mdl in sorted(doc.get("models", []), key=lambda x: x["id"]):
            loc = mdl["placements"].get("local")
            if loc is not None:
                d = {"model": mdl["id"], "weights": loc["weights"], "digest": loc["digest"], "sizeBytes": loc["sizeBytes"]}
                if "file" in loc:
                    d["file"] = loc["file"]
                downloads.append(d)

    out = {
        "apiVersion": "workspace.hanzo.ai/v1",
        "kind": "WorkspacePlan",
        "base": ws["revision"],
        "blueprint": {"publisher": target["metadata"]["publisher"], "name": target["metadata"]["name"],
                      "version": target["metadata"]["version"], "digest": digest(target)},
        "document": {"digest": digest(doc), "value": doc},
        "mode": mode,
        "answers": answers,
        "policy": policy,
        "downloads": downloads,
        "actions": _actions(local, result),
        "conflicts": conflicts,
        "consent": consent,
        "disabled": disabled,
        "applicable": not conflicts,
    }
    errs = schema_errors("plan", out)
    if errs:  # the reference implementation emitting a malformed plan is a bug in this file
        raise Failed(errs)
    return out


def apply_key(workspace: str, plan_digest: str, attempt: int) -> str:
    """Section 5.2. attempt starts at 1 and increases after an apply of this plan ends failed or rolled-back."""
    return digest({"workspace": workspace, "plan": plan_digest, "attempt": attempt})


def rollback_key(workspace: str, revision: int, base: int, attempt: int) -> str:
    """Section 5.2. Computable before the call: the revision rolled back to, from the current one."""
    return digest({"workspace": workspace, "rollback": revision, "base": base, "attempt": attempt})


def external_id(workspace: str, resource_key: str) -> str:
    """Section 5.1. The organization is percent-encoded (RFC 3986 unreserved kept), so the id splits at its first two colons."""
    return "wb:" + urllib.parse.quote(workspace, safe="-._~") + ":" + resource_key


# --------------------------------------------------------------------------
# Record migration (section 11)
# --------------------------------------------------------------------------

def migrate(records: list[dict], migrations: list[dict], type_: str, from_rev: int, to_rev: int) -> list[dict]:
    steps = {m["from"]: m for m in migrations if m["type"] == type_}
    out = [dict(r) for r in records]
    for rev in range(from_rev, to_rev):
        if rev not in steps:
            raise Failed([BlueprintError("WB007", "/migrations", f"no migration of {type_!r} from revision {rev}")])
        for op in steps[rev]["operations"]:
            for r in out:
                if op["op"] == "add":
                    r.setdefault(op["field"], op["default"])
                elif op["op"] == "rename":
                    if op["from"] in r:
                        if op["to"] in r:
                            raise Failed([BlueprintError("WB007", "/records", f"rename onto existing field {op['to']!r}")])
                        r[op["to"]] = r.pop(op["from"])
                elif op["op"] == "drop":
                    r.pop(op["field"], None)
    return out


# --------------------------------------------------------------------------
# Export (section 13)
# --------------------------------------------------------------------------

def verify_export(path: str) -> list[BlueprintError]:
    """Check an export archive (a POSIX tar file, or the directory it unpacks to) against its manifest."""
    if os.path.isdir(path):
        return _verify_export_dir(path)
    with tempfile.TemporaryDirectory() as tmp:
        try:
            with tarfile.open(path, mode="r:") as tar:
                for member in tar.getmembers():
                    name = member.name
                    if (not (member.isfile() or member.isdir()) or name.startswith("/")
                            or ".." in name.split("/") or "\\" in name):
                        return [BlueprintError("EXP001", "/", f"archive member {name!r} is not a plain relative file")]
                tar.extractall(tmp, filter="data")
        except tarfile.TarError as e:
            return [BlueprintError("EXP001", "/", f"not a tar archive: {e}")]
        return _verify_export_dir(tmp)


def _verify_export_dir(root: str) -> list[BlueprintError]:
    errs: list[BlueprintError] = []
    if not os.path.isfile(os.path.join(root, "manifest.json")):
        return [BlueprintError("EXP001", "/", "the archive has no manifest.json")]
    manifest, perrs = load(os.path.join(root, "manifest.json"))
    errs += perrs + schema_errors("export", manifest)
    if errs:
        return _sorted(errs)
    docs = {}
    for part in ("blueprint", "document"):
        if not os.path.isfile(os.path.join(root, manifest[part]["path"])):
            return _sorted(errs + [BlueprintError("EXP001", f"/{part}/path", "is not in the archive")])
        doc, perrs = load(os.path.join(root, manifest[part]["path"]))
        errs += perrs + validate(doc)
        docs[part] = doc
        if not perrs and digest(doc) != manifest[part]["digest"]:
            errs.append(BlueprintError("EXP001", f"/{part}/digest", "does not match the file"))
    if docs["document"].get("secrets", []) != manifest["secrets"]:
        errs.append(BlueprintError("EXP001", "/secrets", "declarations differ from the workspace document"))
    revisions = {s["type"]: s["revision"] for s in docs["document"].get("schemas", [])}
    for i, r in enumerate(manifest["records"]):
        if r["path"] != f"records/{r['type']}.jsonl":
            errs.append(BlueprintError("EXP001", f"/records/{i}/path", "is not records/<type>.jsonl for its type"))
            continue
        if not os.path.isfile(os.path.join(root, r["path"])):
            errs.append(BlueprintError("EXP001", f"/records/{i}/path", "is not in the archive"))
            continue
        with open(os.path.join(root, r["path"]), "rb") as fh:
            data = fh.read()
        if "sha256:" + hashlib.sha256(data).hexdigest() != r["digest"]:
            errs.append(BlueprintError("EXP001", f"/records/{i}/digest", "does not match the file bytes"))
        lines = [ln for ln in data.decode("utf-8").split("\n") if ln]
        if len(lines) != r["count"]:
            errs.append(BlueprintError("EXP001", f"/records/{i}/count", f"file has {len(lines)} records"))
        if revisions.get(r["type"]) != r["revision"]:
            errs.append(BlueprintError("EXP001", f"/records/{i}/revision", "differs from the document's schema revision"))
        for ln in lines:
            rec, perrs = parse(ln)
            errs += perrs
            scan_secrets(rec, errs)
    scan_secrets(manifest, errs)
    return _sorted(errs)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: list[str]) -> int:
    cmds = ("validate", "digest", "canonical", "policy", "plan", "migrate", "export")
    if len(argv) < 2 or argv[0] not in cmds:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    cmd, files = argv[0], argv[1:]
    try:
        if cmd == "validate":
            bad = 0
            for f in files:
                with open(f, encoding="utf-8") as fh:
                    errs = validate_text(fh.read())
                for e in errs:
                    print(f"{f}: {e.code} {e.where}: {e.msg}")
                bad += bool(errs)
                if not errs:
                    print(f"{f}: valid")
            return 1 if bad else 0
        if cmd == "export":
            errs = verify_export(files[0])
            for e in errs:
                print(f"{e.code} {e.where}: {e.msg}")
            return 1 if errs else 0
        doc = load_json(files[0])
        if cmd == "digest":
            print(digest(doc))
        elif cmd == "canonical":
            sys.stdout.buffer.write(canonical(doc))
        elif cmd == "policy":
            print(json.dumps(effective_policy(doc["layers"]), indent=2))
        elif cmd == "plan":
            print(json.dumps(plan(doc["input"]), indent=2))
        elif cmd == "migrate":
            print(json.dumps(migrate(doc["records"], doc["migrations"], doc["type"], doc["from"], doc["to"]), indent=2))
    except Failed as f:
        for e in f.errors:
            print(f"{e.code} {e.where}: {e.msg}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
