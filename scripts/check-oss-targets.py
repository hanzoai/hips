#!/usr/bin/env python3
"""CI validator for oss-ecosystem-targets.json.

Enforces:
- Exact 99 repository-license-qualified OSS targets across 11 categories (9 per category)
- Valid 40-char git HEAD SHAs and point-in-time metadata fields
- Zero copyleft / SUL / restricted licenses or excluded repos inside the eligible list
- Canonical HIP-1418 application ownership with no legacy or duplicate mappings
- Explicit repository/open-core boundaries and unverified dependency, asset, and model scopes
- Archived upstreams remain historical references and are not shipping-qualified
- Derived activity and license-review totals reconcile to target records
- Exact 12 highest-priority communities with non-forecast disclaimer
- Exact 10 commercial research hypotheses and 13 excluded projects
- Evaluation weights sum to 1.00
"""

from __future__ import annotations

from collections import Counter
import json
import math
from pathlib import Path
import re

from ecosystem import (
    LICENSE_FILE_EVIDENCE,
    canonical_app_ids,
    canonical_apps,
    ownership,
)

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
        assert isinstance(v, (int, float)) and v > 0, (
            f"{context}: invalid weight {k}={v}"
        )
        total += float(v)
    assert math.isclose(total, 1.0, abs_tol=1e-9), (
        f"{context}: weights sum to {total}, expected 1.00"
    )


def validate(doc: dict, app_catalog: dict) -> None:
    contract = ownership(app_catalog)
    valid_apps = canonical_app_ids(app_catalog)

    assert doc.get("schema_version") == "1.1.0", "unsupported ecosystem registry schema"
    assert doc.get("source_hip") == "HIP-1418", "source_hip must be HIP-1418"
    assert doc.get("policy", {}).get("application_ownership") == contract, (
        "ecosystem application ownership differs from app-catalog.json"
    )
    assert doc.get("thesis") == EXPECTED_THESIS, "thesis text mismatch"
    assert doc.get("total_targets") == 99, "total_targets must be 99"
    assert doc.get("categories_count") == 11, "categories_count must be 11"
    assert doc.get("targets_per_category") == 9, "targets_per_category must be 9"

    eval_criteria = doc.get("evaluation_criteria")
    assert isinstance(eval_criteria, dict), "missing evaluation_criteria"
    check_weights(eval_criteria.get("weights"), "evaluation_criteria")

    categories = doc.get("categories")
    assert isinstance(categories, list) and len(categories) == 11, (
        "must have exactly 11 categories"
    )
    assert [c["id"] for c in categories] == list(range(1, 12)), (
        "category IDs must be 1..11"
    )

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
        assert (
            isinstance(e.get("exclusion_reason"), str)
            and len(e["exclusion_reason"]) >= 16
        ), e
        alt_apps = e.get("hanzo_alternative_apps")
        assert isinstance(alt_apps, list) and alt_apps, (
            f"missing hanzo_alternative_apps: {e['name']}"
        )
        assert canonical_apps(alt_apps, app_catalog) == alt_apps, (
            f"excluded {e['name']} uses noncanonical or duplicate app IDs"
        )
        for app_id in alt_apps:
            assert app_id in valid_apps, (
                f"excluded {e['name']} references unknown app '{app_id}'"
            )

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
        assert isinstance(gap_apps, list), (
            f"commercial_gap {g['name']} hanzo_apps must be list"
        )
        assert canonical_apps(gap_apps, app_catalog) == gap_apps, (
            f"commercial_gap {g['name']} uses noncanonical or duplicate app IDs"
        )
        assert g.get("evidence_status") == "research-required", (
            f"commercial_gap {g['name']} must remain a research hypothesis"
        )
        assert g["rationale"].startswith("Research hypothesis:"), (
            f"commercial_gap {g['name']} must label its rationale as a research hypothesis"
        )
        for app_id in gap_apps:
            assert app_id in valid_apps, (
                f"commercial_gap {g['name']} references unknown app '{app_id}'"
            )

    targets = doc.get("targets")
    assert isinstance(targets, list) and len(targets) == 99, (
        f"expected 99 targets, got {len(targets) if isinstance(targets, list) else type(targets)}"
    )
    assert [t["number"] for t in targets] == list(range(1, 100)), (
        "target numbers must be sequential 1..99"
    )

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
        assert isinstance(cat, int) and 1 <= cat <= 11, (
            f"invalid category for {slug}: {cat}"
        )
        cat_counts[cat] += 1

        lic = t.get("license_spdx")
        assert lic in ELIGIBLE_LICENSES, f"ineligible license for {slug}: {lic}"
        assert (
            isinstance(t.get("license_notes"), str)
            and len(t["license_notes"].strip()) >= 12
        ), f"missing license_notes for {slug}"
        boundary = t.get("license_boundary")
        assert isinstance(boundary, dict), f"missing license_boundary for {slug}"
        assert boundary.get("classification") in {
            "permissive-repository",
            "open-core",
        }, f"invalid license boundary classification for {slug}"
        assert boundary.get("repository_evidence") in {
            "github-spdx",
            "head-license-file",
        }, f"missing repository license evidence for {slug}"
        github_license = t.get("github_license_spdx")
        if github_license in ELIGIBLE_LICENSES:
            assert lic == github_license, (
                f"declared license differs from GitHub SPDX for {slug}"
            )
            assert boundary["repository_evidence"] == "github-spdx", (
                f"license evidence source mismatch for {slug}"
            )
        else:
            assert github_license == "NOASSERTION", (
                f"unexpected GitHub license for {slug}: {github_license}"
            )
            assert boundary["repository_evidence"] == "head-license-file", (
                f"NOASSERTION requires HEAD license-file evidence for {slug}"
            )
        license_file = boundary.get("license_file")
        if github_license == "NOASSERTION":
            assert isinstance(license_file, dict), (
                f"missing pinned license-file receipt for {slug}"
            )
            assert slug in LICENSE_FILE_EVIDENCE, (
                f"missing verified license-file evidence for {slug}"
            )
            expected_file = {
                **LICENSE_FILE_EVIDENCE[slug],
                "url": f"https://github.com/{slug}/blob/{t['head_sha']}/{LICENSE_FILE_EVIDENCE[slug]['path']}",
                "verified_at": "2026-11-29",
            }
            assert license_file == expected_file, (
                f"license-file receipt drift for {slug}"
            )
            assert re.fullmatch(r"[a-f0-9]{64}", license_file.get("sha256", "")), (
                f"invalid license-file digest for {slug}"
            )
            assert license_file.get("verified_at") == "2026-11-29", (
                f"missing license-file verification date for {slug}"
            )
            expected_url = (
                f"https://github.com/{slug}/blob/{t['head_sha']}/{license_file['path']}"
            )
            assert license_file.get("url") == expected_url, (
                f"license-file URL is not pinned for {slug}"
            )
        else:
            assert license_file is None, f"unexpected license-file receipt for {slug}"
        assert isinstance(boundary.get("excluded_paths"), list), (
            f"missing excluded_paths for {slug}"
        )
        assert isinstance(boundary.get("package_review"), list), (
            f"missing package_review for {slug}"
        )
        assert isinstance(boundary.get("service_review"), list), (
            f"missing service_review for {slug}"
        )
        assert isinstance(boundary.get("manual_review_required"), bool), (
            f"missing manual review flag for {slug}"
        )
        for scope in ("transitive_dependencies", "assets", "model_weights"):
            assert boundary.get(scope) == "unverified", (
                f"repository-only schema cannot promote {scope} for {slug}"
            )
        inferred_open_core = (
            bool(t.get("open_core_signals"))
            or "OPEN-CORE" in t["license_notes"].upper()
            or bool(boundary["package_review"])
            or bool(boundary["service_review"])
        )
        assert (boundary["classification"] == "open-core") == inferred_open_core, (
            f"open-core classification does not match evidence for {slug}"
        )
        inferred_manual_review = (
            t.get("github_license_spdx") == "NOASSERTION" or inferred_open_core
        )
        assert boundary["manual_review_required"] == inferred_manual_review, (
            f"manual license review flag does not match evidence for {slug}"
        )

        assert isinstance(t.get("stars_live"), int) and t["stars_live"] >= 0, (
            f"invalid stars_live: {slug}"
        )
        assert isinstance(t.get("forks_live"), int) and t["forks_live"] >= 0, (
            f"invalid forks_live: {slug}"
        )
        assert isinstance(t.get("head_sha"), str) and SHA40_RE.match(t["head_sha"]), (
            f"invalid 40-char head_sha for {slug}: {t.get('head_sha')}"
        )
        assert isinstance(t.get("pushed_at"), str) and ISO_TS_RE.match(
            t["pushed_at"]
        ), f"invalid pushed_at for {slug}: {t.get('pushed_at')}"
        assert isinstance(t.get("is_archived"), bool), (
            f"is_archived must be bool: {slug}"
        )
        assert t.get("qualification_status") in {
            "repository-only",
            "historical-reference",
        }, f"invalid qualification_status for {slug}"
        assert isinstance(t.get("shipping_qualified"), bool), (
            f"shipping_qualified must be bool: {slug}"
        )
        assert t["shipping_qualified"] is False, (
            f"repository-only schema cannot mark {slug} shipping-qualified"
        )
        assert t.get("dependency_status") in {
            "candidate",
            "do-not-depend",
            "historical-only",
        }, f"invalid dependency_status for {slug}"
        if t["is_archived"]:
            assert t["qualification_status"] == "historical-reference", (
                f"archived upstream must remain historical-only: {slug}"
            )
            assert t["shipping_qualified"] is False, (
                f"archived upstream cannot be shipping-qualified: {slug}"
            )
            assert t["dependency_status"] == "historical-only", (
                f"archived upstream must be historical-only: {slug}"
            )
        else:
            assert t["qualification_status"] == "repository-only", (
                f"active target exceeds repository-only qualification: {slug}"
            )
            expected_dependency = (
                "do-not-depend"
                if t["strategy"] == "independent-clean-room"
                else "candidate"
            )
            assert t["dependency_status"] == expected_dependency, (
                f"dependency status does not match strategy for {slug}"
            )
        fork = t.get("existing_hanzo_fork")
        assert fork is None or re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", fork), (
            f"existing_hanzo_fork must be a repo slug or null: {slug}"
        )

        strat = t.get("strategy")
        assert strat in ALLOWED_STRATEGIES, f"invalid strategy for {slug}: {strat}"
        strat_counts[strat] += 1

        tier = t.get("priority_tier")
        assert tier in ALLOWED_PRIORITY_TIERS, (
            f"invalid priority_tier for {slug}: {tier}"
        )
        tier_counts[tier] += 1

        hosting = t.get("hosting_qualification")
        if strat == "managed-hosting":
            assert isinstance(hosting, dict), (
                f"managed-hosting target lacks qualification: {slug}"
            )
            assert hosting.get("status") in {
                "unqualified",
                "qualifying",
                "qualified",
            }, f"invalid hosting qualification status for {slug}"
            hosting_gates = (
                "iam",
                "tenant_isolation",
                "storage_persistence",
                "backup_restore",
                "license_boundary",
                "metering",
                "operational_acceptance",
            )
            for gate in hosting_gates:
                assert hosting.get(gate) in {"unverified", "qualified"}, (
                    f"invalid hosting gate {gate} for {slug}"
                )
            if hosting["status"] == "qualified":
                assert all(hosting[gate] == "qualified" for gate in hosting_gates), (
                    f"hosting qualified with incomplete gates for {slug}"
                )
                assert (
                    isinstance(hosting.get("acceptance_receipt"), str)
                    and hosting["acceptance_receipt"]
                ), f"hosting qualified without acceptance receipt for {slug}"
            else:
                assert hosting.get("acceptance_receipt") is None, (
                    f"unqualified hosting target cannot carry acceptance receipt: {slug}"
                )
        else:
            assert hosting is None, (
                f"non-hosting target carries hosting qualification: {slug}"
            )

        apps = t.get("hanzo_apps")
        assert isinstance(apps, list) and len(apps) >= 1, (
            f"target {slug} must map to >=1 hanzo_app"
        )
        assert canonical_apps(apps, app_catalog) == apps, (
            f"target {slug} uses noncanonical or duplicate app IDs"
        )
        for app_id in apps:
            assert app_id in valid_apps, (
                f"target {slug} references unknown app-catalog ID '{app_id}'"
            )

        prims = t.get("hanzo_primitives")
        assert isinstance(prims, list) and len(prims) >= 1, (
            f"target {slug} must map to >=1 hanzo_primitive"
        )

        check_weights(t.get("evaluation_weights"), slug)

    assert sorted(cat_counts.values()) == [9] * 11, (
        f"expected 9 targets per category, got {dict(cat_counts)}"
    )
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

    boundaries = [
        t for t in targets if t["license_boundary"]["classification"] == "open-core"
    ]
    manual_reviews = [
        t for t in targets if t["license_boundary"]["manual_review_required"]
    ]
    expected_summary = {
        "scope": "Point-in-time upstream activity signals; not Hanzo users, unique people, adoption, or revenue.",
        "stars_total": sum(t["stars_live"] for t in targets),
        "forks_total": sum(t["forks_live"] for t in targets),
        "license_distribution": dict(
            sorted(Counter(t["license_spdx"] for t in targets).items())
        ),
        "strategy_distribution": dict(sorted(strat_counts.items())),
        "priority_distribution": dict(sorted(tier_counts.items())),
        "language_distribution": dict(
            sorted(Counter(t["primary_language"] for t in targets).items())
        ),
        "rust_projects": sum(t["primary_language"] == "Rust" for t in targets),
        "open_core_boundary_count": len(boundaries),
        "manual_license_review_count": len(manual_reviews),
        "manual_license_review_repos": sorted(t["repo"] for t in manual_reviews),
        "archived_count": sum(t["is_archived"] for t in targets),
        "superseded_upstream_count": sum(
            t["dependency_status"] == "do-not-depend" for t in targets
        ),
        "managed_hosting_candidates": sum(
            t["strategy"] == "managed-hosting" for t in targets
        ),
        "managed_hosting_qualified_count": sum(
            t["hosting_qualification"] is not None
            and t["hosting_qualification"]["status"] == "qualified"
            for t in targets
        ),
        "shipping_qualified_count": sum(t["shipping_qualified"] for t in targets),
    }
    assert doc.get("summary") == expected_summary, (
        "registry summary does not reconcile to target records"
    )

    print(
        f"99 OSS ecosystem targets verified (11 categories x 9, 40-char HEAD SHAs, "
        f"repository license evidence only, 0 excluded overlaps, canonical app IDs); "
        f"strategies={dict(strat_counts)}; tiers={dict(tier_counts)}; "
        f"open_core_boundaries={len(boundaries)}; manual_license_reviews={len(manual_reviews)}; "
        f"archived={expected_summary['archived_count']}; "
        f"superseded={expected_summary['superseded_upstream_count']}; "
        f"managed_hosting={expected_summary['managed_hosting_qualified_count']}/"
        f"{expected_summary['managed_hosting_candidates']} qualified; "
        f"shipping_qualified={expected_summary['shipping_qualified_count']}; "
        f"12 priority communities, 10 research hypotheses, 13 excluded projects checked."
    )


def main() -> int:
    assert REGISTRY_PATH.is_file(), f"Missing registry file: {REGISTRY_PATH}"
    assert APP_CATALOG_PATH.is_file(), f"Missing app catalog: {APP_CATALOG_PATH}"
    doc = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    app_catalog = json.loads(APP_CATALOG_PATH.read_text(encoding="utf-8"))
    validate(doc, app_catalog)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
