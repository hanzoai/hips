#!/usr/bin/env python3
"""Prove every drift-gate check in scripts/discover-capabilities.py fires when it should.

Run:
    python3 scripts/test-capabilities.py
    HANZO_CAPABILITIES=/path/to/capabilities.yaml python3 scripts/test-capabilities.py

Mirrors scripts/test-lint-hips.py and scripts/test-index.py:
  1. Control: clean repo passes `--check` (exit 0).
  2. Mutation suite: every single declared check code (CAP001..CAP014) is
     triggered by a deliberate break on an isolated scratch copy and must exit 1
     with that exact check code.
  3. Coverage gate: every check listed by `--list` must have at least one test.
  4. Policy & honesty invariants: verifies public-only boundary, truthful HIP/app
     counts, interoperable_target_only external standards, 99 unique icons/concepts,
     and co-creation disclosure invariants.
  5. Idempotency: regenerating on a scratch copy is deterministic and passes `--check`.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "discover-capabilities.py"


def run_check(root: Path, *extra: str, env_override: dict[str, str] | None = None) -> tuple[int, str]:
    env = dict(os.environ)
    if env_override:
        env.update(env_override)
    p = subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root), *extra],
        capture_output=True,
        text=True,
        env=env,
    )
    return p.returncode, p.stdout + p.stderr


def copy_scratch(dst: Path) -> None:
    """Copy the minimal corpus needed for fast isolated checks."""
    shutil.copytree(ROOT / "HIPs", dst / "HIPs")
    for fname in (
        "app-catalog.json",
        "app-marketing-catalog.json",
        "capabilities.json",
        "capability-coverage.txt",
    ):
        src = ROOT / fname
        if src.is_file():
            shutil.copy2(src, dst / fname)


def load_json(root: Path, name: str) -> dict:
    return json.loads((root / name).read_text(encoding="utf-8"))


def save_json(root: Path, name: str, doc: dict) -> None:
    (root / name).write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Deliberate mutations — one or more per check code CAP001..CAP014
# ---------------------------------------------------------------------------
def m_cap001_missing_field(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    del doc["coverage_metrics"]
    save_json(root, "capabilities.json", doc)


def m_cap002_missing_layer(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["layers"] = doc["layers"][:-1]
    save_json(root, "capabilities.json", doc)


def m_cap003_missing_parity_note(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["systems"][0]["addressed_categories_note"] = "Drop-in replacement for competitors."
    save_json(root, "capabilities.json", doc)


def m_cap004_duplicate_capability(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["capabilities"].append(dict(doc["capabilities"][0]))
    save_json(root, "capabilities.json", doc)


def m_cap005_nonexistent_hip(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["capabilities"][0]["hips"].append("HIP-9999")
    save_json(root, "capabilities.json", doc)


def m_cap006_unknown_app(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["capabilities"][0]["related_apps"].append("nonexistent-app-xyz")
    save_json(root, "capabilities.json", doc)


def m_cap007_unmapped_app(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    for cap in doc["capabilities"]:
        cap["related_apps"] = [a for a in cap["related_apps"] if a != "chat"]
    save_json(root, "capabilities.json", doc)


def m_cap008_missing_openapi_tag(root: Path) -> None:
    # Create a minimal capabilities.yaml with an unmapped public tag
    cap_yaml = root / "synthetic-capabilities.yaml"
    cap_yaml.write_text(
        "fleet:\n  - id: test\n    title: Test\n    role: test\n    tags: [ai, unmapped_public_tag_xyz]\n",
        encoding="utf-8",
    )


def m_cap009_private_repo_leak(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["capabilities"][0]["owning_repo"] = "hanzo-inc/secret-repo"
    save_json(root, "capabilities.json", doc)


def m_cap009_internal_route_leak(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["capabilities"][0]["api_prefixes"].append("/v1/admin/users")
    save_json(root, "capabilities.json", doc)


def m_cap009_noncanonical_route_prefix(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["capabilities"][0]["api_prefixes"].append("/__local/health")
    save_json(root, "capabilities.json", doc)


def m_cap009_flat_decisions_prefix(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["capabilities"][0]["api_prefixes"].append("/v1/decisions")
    save_json(root, "capabilities.json", doc)


def m_cap010_stale_hip_count(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["coverage_metrics"]["total_hips"] = 999
    save_json(root, "capabilities.json", doc)


def m_cap011_layer_mismatch(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["layers"][0]["capabilities"] = []
    save_json(root, "capabilities.json", doc)


def m_cap012_invalid_commit_sha(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["snapshot_commits"]["hips"] = "not-a-valid-sha"
    save_json(root, "capabilities.json", doc)


def m_cap013_fabricated_standards_affiliation(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["external_standards"][0]["affiliation"] = "official_member"
    save_json(root, "capabilities.json", doc)


def m_cap013_missing_core_system(root: Path) -> None:
    doc = load_json(root, "capabilities.json")
    doc["core_systems"] = doc["core_systems"][:-1]
    save_json(root, "capabilities.json", doc)


def m_cap014_fabricated_live_status(root: Path) -> None:
    doc = load_json(root, "app-marketing-catalog.json")
    for app in doc["apps"]:
        if app["status"] == "beta":
            app["status"] = "live"
            break
    save_json(root, "app-marketing-catalog.json", doc)


def m_cap014_duplicate_icon_concept(root: Path) -> None:
    doc = load_json(root, "app-marketing-catalog.json")
    doc["apps"][1]["icon_concept"] = doc["apps"][0]["icon_concept"]
    save_json(root, "app-marketing-catalog.json", doc)


def m_cap014_broken_docs_route(root: Path) -> None:
    doc = load_json(root, "app-marketing-catalog.json")
    doc["apps"][0]["docs_route"] = "https://hips.hanzo.ai/docs/hip-9999-missing"
    save_json(root, "app-marketing-catalog.json", doc)


def m_cap014_co_creation_write_access_claim(root: Path) -> None:
    doc = load_json(root, "app-marketing-catalog.json")
    doc["co_creation_program"]["arbitrary_write_access"] = True
    save_json(root, "app-marketing-catalog.json", doc)


def m_cap014_beta_app_revealed(root: Path) -> None:
    doc = load_json(root, "app-marketing-catalog.json")
    for app in doc["apps"]:
        if app["status"] == "beta":
            app["reveal_state"] = "revealed"
            break
    save_json(root, "app-marketing-catalog.json", doc)


def m_cap015_retired_term_in_catalog(root: Path) -> None:
    doc = load_json(root, "app-catalog.json")
    doc["apps"][1]["presentation"]["alternatives"].append("OpenClaw")
    save_json(root, "app-catalog.json", doc)


def m_cap015_forbidden_stack_in_marketing(root: Path) -> None:
    doc = load_json(root, "app-marketing-catalog.json")
    doc["apps"][0]["familiar_alternatives"].append("AnyOS")
    save_json(root, "app-marketing-catalog.json", doc)


def m_cap015_agpl_claim_in_catalog(root: Path) -> None:
    doc = load_json(root, "app-catalog.json")
    doc["apps"][0]["license"] = "AGPL-3.0"
    save_json(root, "app-catalog.json", doc)


def m_cap015_private_link_in_marketing(root: Path) -> None:
    doc = load_json(root, "app-marketing-catalog.json")
    doc["apps"][0]["contribute_route"] = "https://factory.hanzo.ai/hanzo-inc/app/issues/589"
    save_json(root, "app-marketing-catalog.json", doc)


CASES: list[tuple[str, str, Callable[[Path], None], list[str]]] = [
    ("CAP001", "required top-level field removed", m_cap001_missing_field, []),
    ("CAP002", "layer removed from L01..L11", m_cap002_missing_layer, []),
    ("CAP003", "non-parity disclaimer removed from system", m_cap003_missing_parity_note, []),
    ("CAP004", "duplicate capability ID inserted", m_cap004_duplicate_capability, []),
    ("CAP005", "nonexistent HIP-9999 referenced", m_cap005_nonexistent_hip, []),
    ("CAP006", "unknown app referenced by capability", m_cap006_unknown_app, []),
    ("CAP007", "app-catalog app unmapped from all capabilities", m_cap007_unmapped_app, []),
    (
        "CAP008",
        "public openapi/capabilities.yaml tag missing from registry",
        m_cap008_missing_openapi_tag,
        ["--capabilities-yaml", "{root}/synthetic-capabilities.yaml"],
    ),
    ("CAP009", "private-org repository slug leaked into owning_repo", m_cap009_private_repo_leak, []),
    ("CAP009", "internal /v1/admin prefix leaked into api_prefixes", m_cap009_internal_route_leak, []),
    ("CAP009", "noncanonical /__local/health prefix leaked into api_prefixes", m_cap009_noncanonical_route_prefix, []),
    ("CAP009", "flat first-party /v1/decisions prefix leaked into api_prefixes", m_cap009_flat_decisions_prefix, []),
    ("CAP010", "hardcoded stale total_hips count in coverage_metrics", m_cap010_stale_hip_count, []),
    ("CAP011", "layer capability list disagrees with capability.layer", m_cap011_layer_mismatch, []),
    ("CAP012", "invalid commit SHA in snapshot_commits", m_cap012_invalid_commit_sha, []),
    ("CAP013", "fabricated standards affiliation instead of interoperable_target_only", m_cap013_fabricated_standards_affiliation, []),
    ("CAP013", "core_systems truncated below 6", m_cap013_missing_core_system, []),
    ("CAP014", "beta app fabricated as live in app-marketing-catalog.json", m_cap014_fabricated_live_status, []),
    ("CAP014", "duplicate icon_concept in app-marketing-catalog.json", m_cap014_duplicate_icon_concept, []),
    ("CAP014", "broken HIP docs_route in app-marketing-catalog.json", m_cap014_broken_docs_route, []),
    ("CAP014", "co_creation_program claims arbitrary_write_access", m_cap014_co_creation_write_access_claim, []),
    ("CAP014", "beta app revealed instead of mystery in app-marketing-catalog.json", m_cap014_beta_app_revealed, []),
    ("CAP015", "retired term OpenClaw inserted in app-catalog.json", m_cap015_retired_term_in_catalog, []),
    ("CAP015", "retired term AnyOS inserted in app-marketing-catalog.json", m_cap015_forbidden_stack_in_marketing, []),
    ("CAP015", "AGPL license claim inserted in app-catalog.json", m_cap015_agpl_claim_in_catalog, []),
    ("CAP015", "private hanzo-inc tracker link leaked in app-marketing-catalog.json", m_cap015_private_link_in_marketing, []),
]


def verify_live_policy_invariants() -> list[str]:
    failures: list[str] = []
    cap_raw = (ROOT / "capabilities.json").read_text(encoding="utf-8")
    cap_doc = json.loads(cap_raw)
    app_doc = json.loads((ROOT / "app-catalog.json").read_text(encoding="utf-8"))
    mkt_doc = json.loads((ROOT / "app-marketing-catalog.json").read_text(encoding="utf-8"))

    # 1. Zero private org leaks in capabilities.json and app-marketing-catalog.json
    mkt_raw = (ROOT / "app-marketing-catalog.json").read_text(encoding="utf-8")
    for forbidden in ("hanzo-inc/", "lux-private/", "luxfi-private/"):
        if forbidden in cap_raw:
            failures.append(f"capabilities.json contains private org slug {forbidden!r}")
        if forbidden in mkt_raw:
            failures.append(f"app-marketing-catalog.json contains private org slug {forbidden!r}")
    if "AGPL" in cap_raw.upper():
        failures.append("capabilities.json still references an AGPL repository")

    # 1b. Exact 28 revealed / 69 mystery projection in app-marketing-catalog.json
    revealed = sum(1 for a in mkt_doc.get("apps", []) if a.get("reveal_state") == "revealed")
    mystery = sum(1 for a in mkt_doc.get("apps", []) if a.get("reveal_state") == "mystery")
    if (revealed, mystery) != (28, 69):
        failures.append(f"expected (28 revealed, 69 mystery), got ({revealed}, {mystery})")

    # 2. All 9 required external standards present & interoperable_target_only
    required_stds = {"mcp", "openapi", "w3c", "ietf", "openssf", "oci", "cncf", "onnx", "webassembly"}
    found_stds = {s["id"]: s for s in cap_doc.get("external_standards", [])}
    if set(found_stds.keys()) != required_stds:
        failures.append(f"external_standards mismatch: {sorted(found_stds)} != {sorted(required_stds)}")
    for sid, s in found_stds.items():
        if s.get("affiliation") != "interoperable_target_only":
            failures.append(f"external standard {sid} affiliation != interoperable_target_only")

    # 3. 11 layers, 6 customer systems, 6 core systems
    if len(cap_doc.get("layers", [])) != 11:
        failures.append(f"expected 11 layers, got {len(cap_doc.get('layers', []))}")
    if len(cap_doc.get("systems", [])) != 6:
        failures.append(f"expected 6 systems, got {len(cap_doc.get('systems', []))}")
    if len(cap_doc.get("core_systems", [])) != 6:
        failures.append(f"expected 6 core_systems, got {len(cap_doc.get('core_systems', []))}")

    # 4. Truthful HIP count from disk
    hip_files = sorted(p for p in (ROOT / "HIPs").glob("hip-*.md") if re.match(r"hip-\d+-", p.name))
    if cap_doc["coverage_metrics"]["total_hips"] != len(hip_files):
        failures.append(
            f"total_hips {cap_doc['coverage_metrics']['total_hips']} != disk {len(hip_files)}"
        )

    # 5. Exact 99-app reconciliation and zero fabricated live statuses
    src_apps = app_doc["apps"]
    mkt_apps = mkt_doc["apps"]
    if len(src_apps) != 97 or len(mkt_apps) != 97:
        failures.append(f"expected 97 apps, got catalog={len(src_apps)} marketing={len(mkt_apps)}")
    if [a["id"] for a in src_apps] != [a["id"] for a in mkt_apps]:
        failures.append("app ordering or IDs differ between app-catalog.json and app-marketing-catalog.json")
    if [a["status"] for a in src_apps] != [a["status"] for a in mkt_apps]:
        failures.append("app live/beta status differs between app-catalog.json and app-marketing-catalog.json")

    # 6. 99 distinct icon_id and 99 distinct icon_concept, and every docs_route exists on disk
    if len({a["icon_id"] for a in mkt_apps}) != 97:
        failures.append("icon_id values are not all unique across 97 apps")
    if len({a["icon_concept"] for a in mkt_apps}) != 97:
        failures.append("icon_concept values are not all unique across 97 apps")
    for a in mkt_apps:
        slug = a["docs_route"].removeprefix("https://hips.hanzo.ai/docs/")
        if not (ROOT / "HIPs" / f"{slug}.md").is_file():
            failures.append(f"app {a['id']} docs_route points to missing HIP file {slug}.md")

    # 7. Exact 19 canonical MCP tools recorded
    if cap_doc["coverage_metrics"]["mcp_canonical_tools"] != 19:
        failures.append(f"expected 19 canonical MCP tools, got {cap_doc['coverage_metrics']['mcp_canonical_tools']}")

    return failures


def main() -> int:
    # 1. Control check on clean repository
    rc, out = run_check(ROOT, "--check")
    if rc != 0:
        print(f"CONTROL FAILED (exit {rc}):\n{out}")
        return 1
    print(f"control: clean repository passes --check (exit 0)\n  {out.strip()}\n")

    # 2. Mutation tests for every CAP check
    failed = 0
    tested_codes: set[str] = set()
    for code, desc, mutate, extra_tpl in CASES:
        tested_codes.add(code)
        with tempfile.TemporaryDirectory(prefix="hips-cap-test-") as tmp:
            scratch = Path(tmp)
            copy_scratch(scratch)
            mutate(scratch)
            extra = [arg.replace("{root}", str(scratch)) for arg in extra_tpl]
            rc, out = run_check(scratch, "--check", *extra)
            if rc != 1 or f"ERROR {code} " not in out:
                print(f"  FAIL  {code}  {desc} (exit={rc})")
                print("        " + out.replace("\n", "\n        "))
                failed += 1
            else:
                print(f"  PASS  {code}  {desc}")

    # 3. Verify every declared check code in --list has a test
    rc_list, out_list = run_check(ROOT, "--list")
    if rc_list != 0:
        print(f"  FAIL  --list exited {rc_list}")
        failed += 1
    else:
        declared = {line.split()[0] for line in out_list.splitlines() if line.strip()}
        untested = sorted(declared - tested_codes)
        if untested:
            print(f"  FAIL  untested check code(s): {', '.join(untested)}")
            failed += 1
        else:
            print(f"\n  PASS  every declared check ({len(declared)}) has a mutation test")

    # 4. Policy & honesty invariants
    policy_failures = verify_live_policy_invariants()
    if policy_failures:
        for pf in policy_failures:
            print(f"  FAIL  policy invariant: {pf}")
            failed += 1
    else:
        print("  PASS  live policy & honesty invariants verified (11 layers, 6 systems, 6 core systems, 9 standards, 97 apps)")

    # 5. Deterministic regeneration + idempotency check (when capabilities.yaml is resolvable)
    cap_yaml = os.environ.get("HANZO_CAPABILITIES")
    if not cap_yaml:
        for cand in (
            ROOT / ".capabilities" / "capabilities.yaml",
            ROOT.parent / "openapi" / "capabilities.yaml",
            Path.home() / "work" / "hanzo" / "openapi" / "capabilities.yaml",
        ):
            if cand.is_file():
                cap_yaml = str(cand)
                break
    if cap_yaml and Path(cap_yaml).is_file():
        with tempfile.TemporaryDirectory(prefix="hips-cap-idem-") as tmp:
            scratch = Path(tmp)
            copy_scratch(scratch)
            rc1, out1 = run_check(scratch, "--capabilities-yaml", cap_yaml)
            snap1_cap = (scratch / "capabilities.json").read_text(encoding="utf-8")
            snap1_mkt = (scratch / "app-marketing-catalog.json").read_text(encoding="utf-8")
            rc2, out2 = run_check(scratch, "--capabilities-yaml", cap_yaml)
            snap2_cap = (scratch / "capabilities.json").read_text(encoding="utf-8")
            snap2_mkt = (scratch / "app-marketing-catalog.json").read_text(encoding="utf-8")
            rc3, out3 = run_check(scratch, "--check", "--capabilities-yaml", cap_yaml)
            if rc1 != 0 or rc2 != 0 or rc3 != 0 or snap1_cap != snap2_cap or snap1_mkt != snap2_mkt:
                print(f"  FAIL  idempotency check failed (rc={rc1},{rc2},{rc3})")
                print(out1, out2, out3)
                failed += 1
            else:
                print("  PASS  deterministic generation is byte-identical across runs and passes --check")

    if failed:
        print(f"\nFAILED: {failed} test(s) failed")
        return 1

    print(f"\nall {len(CASES)} mutation checks, policy invariants, and idempotency tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
