#!/usr/bin/env python3
"""CI validator for oss-ecosystem-targets.json.

Enforces:
- Exact 99 permissive OSS targets across 11 categories (9 per category)
- Valid 40-char git HEAD SHAs and live metadata fields
- Zero copyleft / SUL / restricted licenses or excluded repos inside eligible list
- All hanzo_apps references resolve against app-catalog.json
- Exact 12 highest-priority communities with non-forecast disclaimer
- Exact 10 commercial gaps and 13 excluded projects
- Evaluation weights sum to 1.00
"""
from __future__ import annotations

from collections import Counter
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "oss-ecosystem-targets.json"
APP_CATALOG_PATH = ROOT / "app-catalog.json"

EXPECTED_THESIS = (
    "Hanzo does not need to invent every category of software. "
    "It needs to become the unified intelligence, execution, distribution and "
    "commercial layer through which existing open-source software becomes "
    "dramatically more useful."
)

ELIGIBLE_LICENSES = {"MIT", "BSD-2-Clause", "BSD-3-Clause", "Apache-2.0"}
ALLOWED_STRATEGIES = {
    "upstream-contribution",
    "integration",
    "managed-hosting",
    "compatibility",
    "fork",
    "independent-clean-room",
}
ALLOWED_PRIORITY_TIERS = {"P0-community", "P1-core-engine", "P2-interop"}
EXPECTED_WEIGHT_KEYS = {
    "commercial_ai",
    "community",
    "technical_fit",
    "cross_product_leverage",
    "integration_feasibility",
}
EXPECTED_COMMERCIAL_GAPS = {
    "AI bookkeeping",
    "CRM",
    "ERP",
    "Payroll",
    "eSign",
    "Project management",
    "DAW",
    "Film",
    "DJ",
    "Health",
}
EXPECTED_EXCLUDED_PROJECTS = {
    "n8n",
    "Blender",
    "ComfyUI",
    "Audacity",
    "Krita",
    "Penpot",
    "ERPNext",
    "AppFlowy",
    "Cal.com",
    "Immich",
    "Plane",
    "Zed",
    "Open WebUI",
}
SHA40_RE = re.compile(r"^[a-f0-9]{40}$")
ISO_TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def check_weights(weights: object, context: str) -> None:
    assert isinstance(weights, dict), f"{context}: evaluation_weights must be a dict"
    assert set(weights.keys()) == EXPECTED_WEIGHT_KEYS, (
        f"{context}: unexpected weight keys {set(weights.keys())}"
    )
    total = 0.0
    for k, v in weights.items():
        assert isinstance(v, (int, float)) and v > 0, f"{context}: invalid weight {k}={v}"
        total += float(v)
    assert math.isclose(total, 1.0, abs_tol=1e-9), f"{context}: weights sum to {total}, expected 1.00"


def main() -> int:
    assert REGISTRY_PATH.is_file(), f"Missing registry file: {REGISTRY_PATH}"
    assert APP_CATALOG_PATH.is_file(), f"Missing app catalog: {APP_CATALOG_PATH}"

    doc = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    app_catalog = json.loads(APP_CATALOG_PATH.read_text(encoding="utf-8"))
    valid_apps = {a["id"] for a in app_catalog["apps"]}

    assert doc.get("source_hip") == "HIP-1418", "source_hip must be HIP-1418"
    assert doc.get("thesis") == EXPECTED_THESIS, "thesis text mismatch"
    assert doc.get("total_targets") == 99, "total_targets must be 99"
    assert doc.get("categories_count") == 11, "categories_count must be 11"
    assert doc.get("targets_per_category") == 9, "targets_per_category must be 9"

    eval_criteria = doc.get("evaluation_criteria")
    assert isinstance(eval_criteria, dict), "missing evaluation_criteria"
    check_weights(eval_criteria.get("weights"), "evaluation_criteria")

    categories = doc.get("categories")
    assert isinstance(categories, list) and len(categories) == 11, "must have exactly 11 categories"
    assert [c["id"] for c in categories] == list(range(1, 12)), "category IDs must be 1..11"

    excluded = doc.get("excluded_projects")
    assert isinstance(excluded, list) and len(excluded) == 13, (
        f"expected 13 excluded_projects, got {len(excluded) if isinstance(excluded, list) else type(excluded)}"
    )
    excluded_names = {e["name"] for e in excluded}
    assert excluded_names == EXPECTED_EXCLUDED_PROJECTS, (
        f"excluded_projects mismatch: missing={EXPECTED_EXCLUDED_PROJECTS - excluded_names}, "
        f"extra={excluded_names - EXPECTED_EXCLUDED_PROJECTS}"
    )
    excluded_repos = set()
    for e in excluded:
        assert e.get("repo") and "/" in e["repo"], f"invalid excluded repo: {e}"
        excluded_repos.add(e["repo"].lower())
        if e.get("canonical_repo"):
            excluded_repos.add(e["canonical_repo"].lower())
        assert isinstance(e.get("exclusion_reason"), str) and len(e["exclusion_reason"]) >= 16, e
        alt_apps = e.get("hanzo_alternative_apps")
        assert isinstance(alt_apps, list) and alt_apps, f"missing hanzo_alternative_apps: {e['name']}"
        for app_id in alt_apps:
            assert app_id in valid_apps, f"excluded {e['name']} references unknown app '{app_id}'"

    gaps = doc.get("commercial_gaps")
    assert isinstance(gaps, list) and len(gaps) == 10, (
        f"expected 10 commercial_gaps, got {len(gaps) if isinstance(gaps, list) else type(gaps)}"
    )
    gap_names = {g["name"] for g in gaps}
    assert gap_names == EXPECTED_COMMERCIAL_GAPS, (
        f"commercial_gaps mismatch: missing={EXPECTED_COMMERCIAL_GAPS - gap_names}, "
        f"extra={gap_names - EXPECTED_COMMERCIAL_GAPS}"
    )
    for g in gaps:
        assert isinstance(g.get("rationale"), str) and len(g["rationale"]) >= 16, g
        gap_apps = g.get("hanzo_apps")
        assert isinstance(gap_apps, list), f"commercial_gap {g['name']} hanzo_apps must be list"
        for app_id in gap_apps:
            assert app_id in valid_apps, f"commercial_gap {g['name']} references unknown app '{app_id}'"

    targets = doc.get("targets")
    assert isinstance(targets, list) and len(targets) == 99, (
        f"expected 99 targets, got {len(targets) if isinstance(targets, list) else type(targets)}"
    )
    assert [t["number"] for t in targets] == list(range(1, 100)), "target numbers must be sequential 1..99"

    seen_repos = set()
    cat_counts = Counter()
    strat_counts = Counter()
    tier_counts = Counter()

    for t in targets:
        slug = t["repo"]
        slug_lower = slug.lower()
        canon_lower = (t.get("canonical_repo") or slug).lower()
        assert "/" in slug, f"invalid repo slug: {slug}"
        assert slug_lower not in seen_repos, f"duplicate target repo: {slug}"
        seen_repos.add(slug_lower)

        assert slug_lower not in excluded_repos and canon_lower not in excluded_repos, (
            f"excluded project found in eligible targets: {slug}"
        )

        cat = t["category"]
        assert isinstance(cat, int) and 1 <= cat <= 11, f"invalid category for {slug}: {cat}"
        cat_counts[cat] += 1

        lic = t.get("license_spdx")
        assert lic in ELIGIBLE_LICENSES, f"ineligible license for {slug}: {lic}"
        assert isinstance(t.get("license_notes"), str) and len(t["license_notes"].strip()) >= 12, (
            f"missing license_notes for {slug}"
        )

        assert isinstance(t.get("stars_live"), int) and t["stars_live"] >= 0, f"invalid stars_live: {slug}"
        assert isinstance(t.get("forks_live"), int) and t["forks_live"] >= 0, f"invalid forks_live: {slug}"
        assert isinstance(t.get("head_sha"), str) and SHA40_RE.match(t["head_sha"]), (
            f"invalid 40-char head_sha for {slug}: {t.get('head_sha')}"
        )
        assert isinstance(t.get("pushed_at"), str) and ISO_TS_RE.match(t["pushed_at"]), (
            f"invalid pushed_at for {slug}: {t.get('pushed_at')}"
        )
        assert isinstance(t.get("is_archived"), bool), f"is_archived must be bool: {slug}"

        strat = t.get("strategy")
        assert strat in ALLOWED_STRATEGIES, f"invalid strategy for {slug}: {strat}"
        strat_counts[strat] += 1

        tier = t.get("priority_tier")
        assert tier in ALLOWED_PRIORITY_TIERS, f"invalid priority_tier for {slug}: {tier}"
        tier_counts[tier] += 1

        apps = t.get("hanzo_apps")
        assert isinstance(apps, list) and len(apps) >= 1, f"target {slug} must map to >=1 hanzo_app"
        for app_id in apps:
            assert app_id in valid_apps, f"target {slug} references unknown app-catalog ID '{app_id}'"

        prims = t.get("hanzo_primitives")
        assert isinstance(prims, list) and len(prims) >= 1, f"target {slug} must map to >=1 hanzo_primitive"

        check_weights(t.get("evaluation_weights"), slug)

    assert sorted(cat_counts.values()) == [9] * 11, f"expected 9 targets per category, got {dict(cat_counts)}"
    assert strat_counts["fork"] <= 10, (
        f"anti-99-fork policy violated: {strat_counts['fork']} forks exceeds limit of 10"
    )

    hpc = doc.get("highest_priority_communities")
    assert isinstance(hpc, dict), "missing highest_priority_communities"
    disclaimer = hpc.get("disclaimer", "")
    assert isinstance(disclaimer, str) and "forecast" in disclaimer.lower(), (
        "highest_priority_communities must include non-forecast disclaimer"
    )
    communities = hpc.get("communities")
    assert isinstance(communities, list) and len(communities) == 12, (
        f"expected 12 highest_priority_communities, got {len(communities) if isinstance(communities, list) else type(communities)}"
    )
    for c in communities:
        assert c.get("repo", "").lower() in seen_repos, (
            f"highest_priority_community repo not in 99 targets: {c}"
        )

    print(
        f"99 OSS ecosystem targets verified (11 categories x 9, 40-char HEAD SHAs, "
        f"permissive licenses only, 0 excluded overlaps, all app-catalog IDs valid); "
        f"strategies={dict(strat_counts)}; tiers={dict(tier_counts)}; "
        f"12 priority communities, 10 commercial gaps, 13 excluded projects checked."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
