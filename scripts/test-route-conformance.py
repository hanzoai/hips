#!/usr/bin/env python3
"""Validate canonical /v1/<svc> route conformance structurally against registered services.

Run:
    python3 scripts/test-route-conformance.py            # control + mutation self-test
    python3 scripts/test-route-conformance.py --check    # validate repository only
    python3 scripts/test-route-conformance.py --list     # list check codes

Permanent CI enforcement standard (HIP-0119 & HIP-0128):
  - Inspects structured registered routes in `capabilities.json` (both
    `capabilities[].api_prefixes` and `surfaces.api.by_tag.*.prefixes`) and
    normative Markdown tables in HIP-0119 / HIP-0128 — NEVER blindly grepping
    prose, historical docs, or migration tests.
  - Enforces the canonical invariant `/v1/<registered-service>[/<operation>]`:
    every registered route prefix MUST belong to its owning registered service,
    unless it is an explicitly classified external-protocol/discovery adapter
    or in the frozen, shrink-only legacy migration ratchet.
  - Hard-bans forbidden nonconforming first-party prefixes (`/__local/*`,
    `/__cloud/*`, `/1/*`, `/api/*`, `/v1/identity/*`, `/v1/secrets/*`,
    flat `/v1/decisions`, `/v2/*`) and operational listener paths (`/healthz`,
    `/readyz`, `/metrics`, `/v1/health`, `/v1/healthz`, `/v1/readyz`).
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent

HIP_0119 = Path("HIPs") / "hip-0119-hanzo-service-conventions.md"
HIP_0128 = Path("HIPs") / "hip-0128-resource-surface-standard.md"

CHECKS: list[tuple[str, str]] = [
    ("RC001", "capabilities.json contains forbidden nonconforming route prefix"),
    ("RC002", "capabilities.json registers a route outside its owning registered /v1/<svc> namespace"),
    ("RC003", "capabilities.json exposes operational listener endpoint on product API surface"),
    ("RC004", "HIP-0119 or HIP-0128 is missing a required /v1/<svc> normative rule"),
    ("RC005", "HIP-0119 or HIP-0128 is missing an authoritative migration table row"),
    ("RC006", "HIP-0119 or HIP-0128 migration table declares a nonconforming canonical target"),
]

# Nonconforming first-party prefixes banned by HIP-0119 & HIP-0128 (zero exceptions).
FORBIDDEN_PREFIXES: tuple[str, ...] = (
    "/__local",
    "/__cloud",
    "/1",
    "/api",
    "/v1/identity",
    "/v1/secrets",
    "/v1/decisions",
    "/v2",
)

# Operational probes/scrapes that belong strictly on the ops listener (:9090).
OPERATIONAL_ENDPOINTS: tuple[str, ...] = (
    "/healthz",
    "/readyz",
    "/metrics",
    "/v1/health",
    "/v1/healthz",
    "/v1/readyz",
    "/v2/healthz",
)

# Explicitly classified external wire-protocol / discovery compatibility adapters.
# These are NOT competing canonical first-party contracts (see HIP-0119 §2).
EXTERNAL_PROTOCOL_ADAPTERS: dict[tuple[str, str], str] = {
    ("ai", "/v1/3d"): "AI creative media wire compatibility adapter",
    ("ai", "/v1/audio"): "OpenAI Audio API wire compatibility adapter",
    ("ai", "/v1/chat"): "OpenAI Chat Completions wire compatibility adapter",
    ("ai", "/v1/completions"): "OpenAI Completions wire compatibility adapter",
    ("ai", "/v1/embeddings"): "OpenAI Embeddings wire compatibility adapter",
    ("ai", "/v1/foley"): "AI creative media wire compatibility adapter",
    ("ai", "/v1/frame"): "AI creative media wire compatibility adapter",
    ("ai", "/v1/images"): "OpenAI Images API wire compatibility adapter",
    ("ai", "/v1/messages"): "Anthropic Messages API wire compatibility adapter",
    ("ai", "/v1/models"): "OpenAI Models API wire compatibility adapter",
    ("ai", "/v1/music"): "AI creative media wire compatibility adapter",
    ("ai", "/v1/rerank"): "Cohere/OpenAI Rerank wire compatibility adapter",
    ("ai", "/v1/responses"): "OpenAI Responses API wire compatibility adapter",
    ("ai", "/v1/threads"): "OpenAI Assistants Threads wire compatibility adapter",
    ("ai", "/v1/videos"): "AI creative media wire compatibility adapter",
    ("openapi", "/v1"): "OpenAPI root document discovery",
    ("openapi", "/v1/mcp"): "MCP Streamable HTTP protocol endpoint",
    ("openapi", "/v1/openapi.json"): "OpenAPI JSON discovery document",
    ("openapi", "/v1/{name}"): "OpenAPI per-service document discovery template",
    ("pubsub", "/JetStream"): "NATS JetStream protocol namespace",
    ("skills", "/.well-known/agent-skills"): "RFC 8615 well-known agent-skills discovery",
}

# Frozen shrink-only legacy snapshot ratchet for pre-existing cross-owner prefixes
# in capabilities.json pending upstream OpenAPI migration. May ONLY shrink, NEVER grow.
LEGACY_MIGRATION_RATCHET: frozenset[tuple[str, str]] = frozenset(
    {
        ("git", "/v1/runner"),
        ("platform", "/v1/build"),
        ("provider", "/v1/connection"),
        ("sandbox", "/v1/dev"),
        ("social", "/v1/channel"),
        ("social", "/v1/post"),
        ("train", "/v1/capabilities"),
    }
)

CANONICAL_SEGMENT_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
CANONICAL_PATH_RE = re.compile(r"^/v1/[a-z0-9][a-z0-9-]*(?:/[a-z0-9_{}-]+)*$")

AUTHORITATIVE_MIGRATION_ROWS: list[tuple[str, str]] = [
    ("/__local/health", "/v1/platform/health"),
    ("/__local/hanzod/*", "/v1/node/*"),
    ("/__local/engine/*", "/v1/ai/* for inference"),
    ("/__cloud/*", "/v1/<svc>/*"),
    ("/api/quote", "/v1/bridge/quote"),
    ("/v1/models", "/v1/ai/models"),
    ("/v1/chat/completions", "/v1/ai/chat/completions"),
    ("/v1/embeddings", "/v1/ai/embeddings"),
    ("/v1/decisions", "/v1/ai/decisions"),
    ("/v1/identity/*", "/v1/iam/*"),
    ("/v1/secrets/*", "/v1/kms/*"),
]

REQUIRED_NORMATIVE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("canonical /v1/<svc> namespace", re.compile(r"/v1/<svc>", re.I)),
    ("canonical /v1/<svc>/<resource> grammar", re.compile(r"/v1/<svc>/<resource>", re.I)),
    ("canonical /v1/<svc>/<resource>/<id> grammar", re.compile(r"/v1/<svc>/<resource>/<id>", re.I)),
    (
        "local + desktop + self-hosted + hosted parity",
        re.compile(r"local,\s+desktop,[\s\S]{0,80}?self-hosted[\s\S]{0,60}?hosted", re.I),
    ),
    ("native service registry generation", re.compile(r"native\s+service\s+registry", re.I)),
    ("ops listener /healthz", re.compile(r"/healthz")),
    ("ops listener /readyz", re.compile(r"/readyz")),
    ("ops listener /metrics", re.compile(r"/metrics")),
    ("explicit external protocol adapter rule", re.compile(r"external\s+protocol\s+adapter", re.I)),
    ("CI rejection of nonconforming routes", re.compile(r"CI\s+MUST\s+reject", re.I)),
]


def matches_prefix(route: str, prefix: str) -> bool:
    return route == prefix or route.startswith(prefix + "/")


def extract_migration_table(markdown: str) -> list[tuple[str, str]]:
    """Parse Markdown table rows under any 'Remove / migrate | Canonical target' header."""
    rows: list[tuple[str, str]] = []
    in_table = False
    for raw_line in markdown.splitlines():
        line = raw_line.strip()
        if not line.startswith("|"):
            if in_table:
                in_table = False
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        c0, c1 = cells[0], cells[1]
        if c0.lower() == "remove / migrate" and c1.lower() == "canonical target":
            in_table = True
            continue
        if in_table:
            if set(c0.replace("-", "").replace(":", "").strip()) == set() and "-" in c0:
                continue
            rows.append((c0.replace("`", ""), c1.replace("`", "")))
    return rows


def check_repo(root: Path) -> list[tuple[str, str, str]]:
    errors: list[tuple[str, str, str]] = []

    def err(code: str, where: str, msg: str) -> None:
        errors.append((code, where, msg))

    # 1. Structurally validate registered route prefixes in capabilities.json (RC001..RC003)
    cap_path = root / "capabilities.json"
    if not cap_path.is_file():
        err("RC001", "capabilities.json", "missing capabilities.json")
        return errors

    cap_doc = json.loads(cap_path.read_text(encoding="utf-8"))
    registered_services = {
        c["id"]
        for c in cap_doc.get("capabilities", [])
        if isinstance(c, dict) and isinstance(c.get("id"), str) and c["id"]
    }

    prefix_sources: list[tuple[str, str, list[str]]] = []
    for cap in cap_doc.get("capabilities", []):
        if isinstance(cap, dict):
            cid = str(cap.get("id", "?"))
            prefix_sources.append((cid, f"capabilities[{cid}].api_prefixes", cap.get("api_prefixes", [])))
    by_tag = cap_doc.get("surfaces", {}).get("api", {}).get("by_tag", {})
    if isinstance(by_tag, dict):
        for tag, stats in sorted(by_tag.items()):
            if isinstance(stats, dict):
                prefix_sources.append((tag, f"surfaces.api.by_tag[{tag}].prefixes", stats.get("prefixes", [])))

    for owner_svc, where, prefixes in prefix_sources:
        for prefix in prefixes:
            if not isinstance(prefix, str):
                err("RC002", where, f"non-string prefix {prefix!r}")
                continue
            if any(matches_prefix(prefix, op) for op in OPERATIONAL_ENDPOINTS):
                err("RC003", where, f"operational endpoint {prefix!r} MUST stay on ops listener")
                continue
            if any(matches_prefix(prefix, bad) for bad in FORBIDDEN_PREFIXES):
                err("RC001", where, f"forbidden nonconforming prefix {prefix!r}")
                continue

            if (owner_svc, prefix) in EXTERNAL_PROTOCOL_ADAPTERS:
                continue
            if (owner_svc, prefix) in LEGACY_MIGRATION_RATCHET:
                continue

            if not CANONICAL_PATH_RE.match(prefix):
                err("RC002", where, f"prefix {prefix!r} violates canonical /v1/<svc> grammar")
                continue

            segs = [s for s in prefix.split("/") if s]
            route_svc = segs[1]
            if not CANONICAL_SEGMENT_RE.match(route_svc) or route_svc not in registered_services:
                err(
                    "RC002",
                    where,
                    f"prefix {prefix!r} references unregistered service {route_svc!r}",
                )
            elif route_svc != owner_svc:
                err(
                    "RC002",
                    where,
                    f"prefix {prefix!r} owned by {route_svc!r} is registered under wrong service {owner_svc!r}",
                )

    # 2. Validate HIP-0119 and HIP-0128 normative clauses & migration tables (RC004..RC006)
    for rel_path in (HIP_0119, HIP_0128):
        fpath = root / rel_path
        label = str(rel_path)
        if not fpath.is_file():
            err("RC004", label, "missing normative HIP file")
            continue
        text = fpath.read_text(encoding="utf-8")

        for req_name, pat in REQUIRED_NORMATIVE_PATTERNS:
            if not pat.search(text):
                err("RC004", label, f"missing required normative clause: {req_name}")

        rows = extract_migration_table(text)
        row_map = {src: dst for src, dst in rows}
        for src, expected_dst in AUTHORITATIVE_MIGRATION_ROWS:
            actual_dst = row_map.get(src)
            if actual_dst is None:
                err("RC005", label, f"migration table missing row for {src!r}")
            elif actual_dst != expected_dst:
                err("RC006", label, f"migration target for {src!r} is {actual_dst!r}, expected {expected_dst!r}")

        for src, dst in rows:
            target_route = dst.split()[0]
            if any(matches_prefix(target_route, bad) for bad in FORBIDDEN_PREFIXES):
                err("RC006", label, f"migration row {src!r} points to forbidden target {target_route!r}")
            elif not target_route.startswith("/v1/"):
                err("RC006", label, f"migration row {src!r} points to non-/v1/<svc> target {target_route!r}")

    return errors


# ---------------------------------------------------------------------------
# Mutation self-tests proving every check code RC001..RC006 fails when broken
# ---------------------------------------------------------------------------


def copy_scratch(dst: Path) -> None:
    (dst / "HIPs").mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "capabilities.json", dst / "capabilities.json")
    shutil.copy2(ROOT / HIP_0119, dst / HIP_0119)
    shutil.copy2(ROOT / HIP_0128, dst / HIP_0128)


def _inject_cap_prefix(root: Path, cap_id: str, prefix: str) -> None:
    p = root / "capabilities.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    for cap in doc["capabilities"]:
        if cap["id"] == cap_id:
            cap["api_prefixes"].append(prefix)
            break
    p.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def _inject_surface_prefix(root: Path, tag: str, prefix: str) -> None:
    p = root / "capabilities.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    doc["surfaces"]["api"]["by_tag"][tag]["prefixes"].append(prefix)
    p.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def m_rc001_local(root: Path) -> None:
    _inject_cap_prefix(root, "platform", "/__local/health")


def m_rc001_cloud(root: Path) -> None:
    _inject_cap_prefix(root, "ai", "/__cloud/ai")


def m_rc001_v1_short(root: Path) -> None:
    _inject_cap_prefix(root, "ai", "/1/models")


def m_rc001_api(root: Path) -> None:
    _inject_cap_prefix(root, "commerce", "/api/quote")


def m_rc001_identity(root: Path) -> None:
    _inject_cap_prefix(root, "iam", "/v1/identity/users")


def m_rc001_secrets(root: Path) -> None:
    _inject_cap_prefix(root, "kms", "/v1/secrets/keys")


def m_rc001_decisions(root: Path) -> None:
    _inject_surface_prefix(root, "ai", "/v1/decisions")


def m_rc002_unversioned_route(root: Path) -> None:
    _inject_cap_prefix(root, "ai", "/custom-unversioned/route")


def m_rc002_unregistered_svc(root: Path) -> None:
    _inject_cap_prefix(root, "ai", "/v1/unregistered-svc")


def m_rc002_mismatched_owner(root: Path) -> None:
    _inject_cap_prefix(root, "iam", "/v1/kms")


def m_rc003_healthz(root: Path) -> None:
    _inject_cap_prefix(root, "platform", "/healthz")


def m_rc003_metrics(root: Path) -> None:
    _inject_cap_prefix(root, "platform", "/metrics")


def m_rc003_v1_health(root: Path) -> None:
    _inject_cap_prefix(root, "platform", "/v1/health")


def m_rc004_drop_parity_0119(root: Path) -> None:
    p = root / HIP_0119
    text = p.read_text(encoding="utf-8")
    p.write_text(
        re.sub(r"local,\s+desktop,[\s\S]{0,80}?self-hosted[\s\S]{0,60}?hosted", "hosted only", text, flags=re.I),
        encoding="utf-8",
    )


def m_rc004_drop_ci_0128(root: Path) -> None:
    p = root / HIP_0128
    text = p.read_text(encoding="utf-8")
    p.write_text(re.sub(r"CI\s+MUST\s+reject", "reviewers may notice", text, flags=re.I), encoding="utf-8")


def m_rc005_drop_migration_row(root: Path) -> None:
    p = root / HIP_0119
    lines = [
        ln
        for ln in p.read_text(encoding="utf-8").splitlines()
        if "/api/quote" not in ln or not ln.strip().startswith("|")
    ]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")


def m_rc006_corrupt_migration_target(root: Path) -> None:
    p = root / HIP_0128
    text = p.read_text(encoding="utf-8").replace(
        "| `/v1/secrets/*`        | `/v1/kms/*`               |",
        "| `/v1/secrets/*`        | `/api/secrets/*`          |",
    )
    p.write_text(text, encoding="utf-8")


CASES: list[tuple[str, str, Callable[[Path], None]]] = [
    ("RC001", "forbidden /__local/health injected into capabilities.json", m_rc001_local),
    ("RC001", "forbidden /__cloud/ai injected into capabilities.json", m_rc001_cloud),
    ("RC001", "forbidden /1/models injected into capabilities.json", m_rc001_v1_short),
    ("RC001", "forbidden /api/quote injected into capabilities.json", m_rc001_api),
    ("RC001", "forbidden /v1/identity/users injected into capabilities.json", m_rc001_identity),
    ("RC001", "forbidden /v1/secrets/keys injected into capabilities.json", m_rc001_secrets),
    ("RC001", "flat first-party /v1/decisions injected into surfaces.api.by_tag", m_rc001_decisions),
    ("RC002", "unversioned /custom-unversioned/route injected into capabilities.json", m_rc002_unversioned_route),
    ("RC002", "unregistered /v1/unregistered-svc injected into capabilities.json", m_rc002_unregistered_svc),
    ("RC002", "wrong owner /v1/kms registered under iam in capabilities.json", m_rc002_mismatched_owner),
    ("RC003", "operational /healthz injected into capabilities.json", m_rc003_healthz),
    ("RC003", "operational /metrics injected into capabilities.json", m_rc003_metrics),
    ("RC003", "flat /v1/health injected into capabilities.json", m_rc003_v1_health),
    ("RC004", "deployment parity rule removed from HIP-0119", m_rc004_drop_parity_0119),
    ("RC004", "CI route rejection requirement removed from HIP-0128", m_rc004_drop_ci_0128),
    ("RC005", "authoritative /api/quote migration row removed from HIP-0119", m_rc005_drop_migration_row),
    ("RC006", "canonical /v1/kms/* target corrupted to /api/secrets/* in HIP-0128", m_rc006_corrupt_migration_target),
]


def main(argv: list[str]) -> int:
    if "--list" in argv:
        for code, desc in CHECKS:
            print(f"{code}  {desc}")
        return 0

    root = ROOT
    if "--root" in argv:
        root = Path(argv[argv.index("--root") + 1]).resolve()

    if "--check" in argv:
        errors = check_repo(root)
        for code, where, msg in errors:
            print(f"ERROR {code}  {where}: {msg}")
        if errors:
            return 1
        print("route conformance verified: capabilities.json, HIP-0119, and HIP-0128 conform strictly to /v1/<svc>")
        return 0

    # Full control + mutation self-test
    control_errors = check_repo(root)
    if control_errors:
        print("CONTROL FAILED:")
        for code, where, msg in control_errors:
            print(f"  ERROR {code}  {where}: {msg}")
        return 1
    print("control: clean repository passes route conformance (exit 0)\n")

    failed = 0
    tested_codes: set[str] = set()
    for code, desc, mutate in CASES:
        tested_codes.add(code)
        with tempfile.TemporaryDirectory(prefix="hips-route-test-") as tmp:
            scratch = Path(tmp)
            copy_scratch(scratch)
            mutate(scratch)
            errs = check_repo(scratch)
            if any(c == code for c, _, _ in errs):
                print(f"  PASS  {code}  {desc}")
            else:
                print(f"  FAIL  {code}  {desc} (got {errs!r})")
                failed += 1

    declared = {c for c, _ in CHECKS}
    untested = sorted(declared - tested_codes)
    if untested:
        print(f"  FAIL  untested check code(s): {', '.join(untested)}")
        failed += 1
    else:
        print(f"\n  PASS  every declared check ({len(declared)}) has a mutation test")

    if failed:
        print(f"\nFAILED: {failed} test(s) failed")
        return 1

    print(f"\nall {len(CASES)} route conformance mutation checks and control verification passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
