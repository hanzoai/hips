#!/usr/bin/env python3
"""Validate the specification, evidence, claims, editorial, and distribution graph."""

from __future__ import annotations

from datetime import date, datetime
import json
from pathlib import Path
import re

from ecosystem import PRIVATE_ORG_PATTERN
from project_hip_reconciliation import build as build_hip_reconciliation
from project_migration_catalog import build as build_migration_catalog

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "standard": "standard.json",
    "hips": "hip-reconciliation.json",
    "migration": "migration-catalog.json",
    "editorial": "editorial-catalog.json",
    "evidence": "evidence-catalog.json",
    "claims": "claims-catalog.json",
    "distribution": "distribution-catalog.json",
    "community": "community-catalog.json",
    "traceability": "traceability-catalog.json",
}
EVIDENCE_STATUS = {
    "missing",
    "partial",
    "user-provided",
    "registry-reconciled",
    "verified",
    "independently-reproduced",
    "superseded",
}
CLAIM_VERIFICATION = {
    "draft",
    "internally-reconciled",
    "verified",
    "independently-reproduced",
    "rejected",
}
TRACE_STAGES = (
    "invariant",
    "hips",
    "implementations",
    "contracts",
    "tests",
    "releases",
    "documentation",
    "articles",
    "tutorials",
    "distribution",
    "publications",
    "measurement",
)


def load() -> dict[str, dict]:
    return {
        name: json.loads((ROOT / path).read_text(encoding="utf-8"))
        for name, path in FILES.items()
    }


def unique(records: list[dict], context: str, key: str = "id") -> set[str]:
    ids = [record.get(key) for record in records]
    assert all(isinstance(value, str) and value for value in ids), (
        f"{context}: missing ID"
    )
    assert len(ids) == len(set(ids)), f"{context}: duplicate ID"
    return set(ids)


def valid_timestamp(value: object) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    text = value.strip()
    try:
        date.fromisoformat(text)
        return True
    except ValueError:
        try:
            datetime.fromisoformat(text.replace("Z", "+00:00"))
            return True
        except ValueError:
            return False


def valid_source(value: object) -> bool:
    if isinstance(value, dict):
        refs = []
        if isinstance(value.get("path"), str):
            refs.append(value["path"])
        if isinstance(value.get("paths"), list):
            refs.extend(item for item in value["paths"] if isinstance(item, str))
        if isinstance(value.get("url"), str):
            refs.append(value["url"])
        if not refs:
            return False
        return any(
            (ref.startswith("https://") if "://" in ref else (ROOT / ref).exists())
            for ref in refs
        )
    if not isinstance(value, str) or len(value.strip()) < 8:
        return False
    return value.startswith("https://") if "://" in value else (ROOT / value).exists()


def validate(docs: dict[str, dict]) -> None:
    for name in ("editorial", "evidence", "claims", "distribution", "traceability"):
        assert valid_timestamp(docs[name].get("as_of")), (
            f"{name}: missing or invalid top-level as_of date"
        )
    for name in (
        "standard",
        "migration",
        "editorial",
        "evidence",
        "claims",
        "distribution",
        "community",
        "traceability",
    ):
        serialized = json.dumps(docs[name], ensure_ascii=False)
        leak = PRIVATE_ORG_PATTERN.search(serialized)
        assert leak is None, (
            f"{name}: private-org reference leaked into public registry ({leak.group(0)})"
        )

    standard = docs["standard"]
    architecture = standard.get("architecture")
    assert (
        isinstance(architecture, dict) and architecture.get("master_hip") == "0000"
    ), "standard.json must extend HIP-0000 as the master architecture"
    assert standard.get("schema_version") == "2.0.0", (
        "unsupported standard manifest schema"
    )
    assert architecture.get("status") == "living-map", (
        "master architecture must remain a living map"
    )
    layers = architecture.get("layers")
    assert isinstance(layers, list) and len(layers) == 8, (
        "master architecture must have eight layers"
    )
    expected_layers = {
        "hanzo": "hanzo — Open Intelligence",
        "hanzo-os": "hanzo os",
        "application-environment": "Application environment",
        "economic-production": "Economic production",
        "knowledge": "Knowledge",
        "intelligence": "Intelligence",
        "execution": "Execution",
        "coordination": "Coordination",
    }
    layer_ids = {layer["id"] for layer in layers}
    assert layer_ids == set(expected_layers), "master architecture layer IDs changed"
    assert all(layer.get("name") == expected_layers[layer["id"]] for layer in layers), (
        "master architecture layer names changed"
    )
    assert all(
        isinstance(item, str) and item
        for item in architecture.get("dependency_direction", [])
    ), "architecture dependency invariants must be strings"
    assert architecture.get("maturity_rule") == (
        "HIP status, runtime implementation fields, conformance tests, release artifacts and deployment receipts are separate evidence classes."
    ), "architecture maturity rule changed"

    hips = docs["hips"]
    assert hips == build_hip_reconciliation(ROOT), (
        "HIP reconciliation does not match the corpus"
    )
    hip_ids = {record["hip"] for record in hips["hips"]}
    assert len(hip_ids) == hips["summary"]["hip_count"] == len(hips["hips"]), (
        "HIP inventory count mismatch"
    )
    for layer in layers:
        for hip in layer["hips"]:
            assert f"HIP-{str(hip).zfill(4)}" in hip_ids, (
                f"architecture references unknown {hip}"
            )
    for record in hips["hips"]:
        assert record.get("category"), f"{record['hip']}: unassigned category"
        assert record["architecture_layers"], (
            f"{record['hip']}: unassigned architecture layer"
        )
        assert record["architecture_assignment"] != "unassigned", (
            f"{record['hip']}: architecture_assignment must not be unassigned"
        )
        assert set(record["architecture_layers"]) <= layer_ids, (
            f"{record['hip']}: unknown architecture layer"
        )
        assert record["review"]["status"] == "unassessed", (
            f"{record['hip']}: mechanical inventory cannot claim completed content review"
        )
        assert record["review"]["applicability"] == "unassessed", (
            f"{record['hip']}: applicability requires content review"
        )
    assert hips["summary"]["category"].get("unassigned", 0) == 0, (
        "HIP reconciliation must have 0 unassigned categories"
    )
    assert hips["summary"]["architecture_assignment"].get("unassigned", 0) == 0, (
        "HIP reconciliation must have 0 unassigned architecture layers"
    )
    discrepancies = hips.get("material_discrepancies")
    assert isinstance(discrepancies, list) and discrepancies, (
        "missing material discrepancy register"
    )
    unique(discrepancies, "material discrepancies")
    for issue in discrepancies:
        assert issue.get("status") in {"todo", "in_progress", "blocked", "done"}, (
            f"{issue['id']}: invalid issue status"
        )
        assert issue.get("task_plane") == "tasks", (
            f"{issue['id']}: issue must use Tasks"
        )
        assert issue.get("evidence"), f"{issue['id']}: missing evidence"
        for path in issue["evidence"]:
            assert (ROOT / path).exists(), (
                f"{issue['id']}: missing evidence path {path}"
            )

    assert docs["migration"] == build_migration_catalog(ROOT), (
        "migration catalog drifted from app-catalog.json"
    )

    editorial = docs["editorial"]
    assert editorial.get("schema_version") == "1.0.0", (
        "unsupported editorial catalog schema"
    )
    assert editorial.get("status") == "canonical-outline", (
        "editorial catalog must preserve the provided canonical outline"
    )
    assert editorial.get("source_status") == "user-provided", (
        "editorial catalog must identify the user-provided source"
    )
    assert set(editorial.get("roles", {})) == {
        "Mark",
        "Doc",
        "Dev",
        "Science",
        "Cyber",
        "Law",
        "Design",
        "Growth",
    }, "editorial roles are incomplete"
    gates = editorial.get("publication_gates")
    assert isinstance(gates, list) and len(gates) >= 6, "missing publication gates"
    portfolio = editorial.get("portfolio")
    assert (
        isinstance(portfolio, dict) and portfolio.get("status") == "long-term-target"
    ), "editorial portfolio must remain a long-term target"
    categories = portfolio.get("categories")
    assert isinstance(categories, list) and categories, (
        "missing editorial portfolio categories"
    )
    unique(categories, "editorial portfolio categories")
    assert (
        sum(category["target"] for category in categories)
        == portfolio.get("total")
        == 10000
    ), "editorial portfolio targets must reconcile to 10,000"
    lifecycle = editorial.get("content_lifecycle")
    assert isinstance(lifecycle, dict), "missing content lifecycle projection"
    assert lifecycle.get("states") == [
        "draft",
        "in_review",
        "approved",
        "queued",
        "published",
        "archived",
    ], "editorial lifecycle must reuse the content state machine"
    assert lifecycle.get("distribution_edge") == "published", (
        "editorial distribution must use the published edge"
    )
    assert lifecycle.get("editorial_event_status") == "proposed", (
        "editorial events cannot be claimed as implemented"
    )
    events = editorial.get("editorial_events")
    assert isinstance(events, list) and len(events) == 18, (
        "missing proposed editorial event taxonomy"
    )
    unique(events, "editorial events", key="name")
    for event in events:
        assert event.get("status") == "proposed" and event.get("emitted") is False, (
            f"{event.get('name')}: editorial events remain proposed"
        )
    articles = editorial.get("articles")
    assert isinstance(articles, list) and len(articles) == 100, (
        "canonical editorial catalog must preserve 100 article numbers"
    )
    article_ids = unique(articles, "editorial articles")
    assert [article["number"] for article in articles] == list(range(1, 101)), (
        "article numbering must remain 1..100"
    )
    volumes = editorial.get("volumes")
    assert isinstance(volumes, list) and len(volumes) == 10, (
        "editorial catalog must preserve ten volume numbers"
    )
    volume_ids = unique(volumes, "editorial volumes")
    assert [volume["number"] for volume in volumes] == list(range(1, 11)), (
        "volume numbering must remain 1..10"
    )
    assert all(
        volume.get("name") and volume.get("status") == "defined" for volume in volumes
    ), "canonical volume identity is incomplete"
    articles_by_number = {article["number"]: article for article in articles}
    for article in articles:
        assert article.get("volume_id") in volume_ids, (
            f"{article['id']}: unknown volume"
        )
        assert article.get("title") and article.get("slug"), (
            f"{article['id']}: canonical article identity is incomplete"
        )
        assert article.get("source") == "user-provided-manifesto", (
            f"{article['id']}: missing canonical source"
        )
        assert article.get("manuscript_status") == "not-written", (
            f"{article['id']}: editorial brief cannot imply a completed manuscript"
        )
        assert article.get("status") == "evidence-required", (
            f"{article['id']}: article must remain evidence-required"
        )
    launch = editorial.get("launch_priority")
    assert isinstance(launch, list) and len(launch) == 20, (
        "missing first-20 launch order"
    )
    assert [item["rank"] for item in launch] == list(range(1, 21)), (
        "launch ranks must remain 1..20"
    )
    expected_launch = [
        10,
        2,
        3,
        61,
        62,
        52,
        43,
        44,
        42,
        50,
        31,
        11,
        21,
        22,
        64,
        66,
        56,
        36,
        99,
        100,
    ]
    assert [item["article_number"] for item in launch] == expected_launch, (
        "launch order changed"
    )
    assert all(item.get("purpose") for item in launch), "launch item lacks purpose"
    plans = editorial.get("evidence_plans")
    assert isinstance(plans, list) and len(plans) == 12, (
        "editorial catalog must contain twelve evidence plans"
    )
    unique(plans, "editorial evidence plans")
    assert [plan["sequence"] for plan in plans] == list(range(1, 13)), (
        "evidence plan sequence must remain 1..12"
    )
    assert [plan["article_number"] for plan in plans] == expected_launch[:12], (
        "evidence plans must follow the first twelve launch priorities"
    )
    for plan in plans:
        article = articles_by_number[plan["article_number"]]
        assert plan.get("subject") == article["title"], (
            f"{plan['id']}: subject mismatch"
        )
        assert plan.get("status") == "evidence-required", (
            f"{plan['id']}: invalid plan status"
        )
        assert set(plan.get("hips", [])) <= hip_ids, (
            f"{plan['id']}: unknown HIP reference"
        )
        assert plan.get("required_evidence"), f"{plan['id']}: missing evidence plan"
    media = editorial.get("media_targets")
    assert isinstance(media, dict) and media.get("status") == "planning-target", (
        "media targets must remain planning targets"
    )
    unique(media.get("assets", []), "media assets")
    assert (
        sum(asset["target"] for asset in media["assets"]) == media.get("total") == 2100
    ), "media targets must reconcile to 2,100"
    agent_roles = editorial.get("agent_roles")
    assert isinstance(agent_roles, list) and len(agent_roles) == 11, (
        "missing proposed agent roles"
    )
    unique(agent_roles, "editorial agent roles")
    assert all(role.get("status") == "proposed" for role in agent_roles), (
        "editorial agent roles cannot be claimed as assigned"
    )
    conversions = editorial.get("conversion_paths")
    assert isinstance(conversions, list) and len(conversions) == 14, (
        "missing conversion paths"
    )
    unique(conversions, "conversion paths", key="reader")
    clusters = editorial.get("discovery_clusters")
    assert isinstance(clusters, list) and len(clusters) == 13, (
        "missing discovery clusters"
    )
    unique(clusters, "discovery clusters")
    assert all(cluster.get("terms") for cluster in clusters), (
        "discovery cluster lacks terms"
    )

    evidence = docs["evidence"]
    evidence_ids = unique(evidence["records"], "evidence records")
    for record in evidence["records"]:
        assert record.get("status") in EVIDENCE_STATUS, (
            f"{record['id']}: invalid evidence status"
        )
        assert record.get("methodology") and record.get("required_artifacts"), (
            f"{record['id']}: incomplete evidence plan"
        )
        if record["status"] == "missing":
            assert not record.get("artifacts"), (
                f"{record['id']}: missing evidence cannot carry fabricated artifacts"
            )
        if record["status"] in {
            "partial",
            "registry-reconciled",
            "verified",
            "independently-reproduced",
        }:
            assert valid_timestamp(record.get("observed_at")), (
                f"{record['id']}: {record['status']} evidence has no valid observed_at date"
            )
        if record["status"] in {"verified", "independently-reproduced"}:
            assert valid_source(record.get("source")), (
                f"{record['id']}: verified evidence has no usable source"
            )
            assert valid_timestamp(record.get("observed_at")), (
                f"{record['id']}: verified evidence has no valid date"
            )
            artifacts = record.get("artifacts")
            assert isinstance(artifacts, list) and artifacts, (
                f"{record['id']}: verified evidence has no artifact receipts"
            )
            assert all(
                isinstance(item, str) and len(item.strip()) >= 8 for item in artifacts
            ), f"{record['id']}: invalid artifact receipt"
            for artifact in artifacts:
                if "://" in artifact:
                    assert artifact.startswith("https://"), (
                        f"{record['id']}: insecure artifact receipt"
                    )
                else:
                    assert (ROOT / artifact).exists(), (
                        f"{record['id']}: missing artifact receipt {artifact}"
                    )

    claims = docs["claims"]
    claim_ids = unique(claims["claims"], "claims")
    for record in evidence["records"]:
        assert set(record.get("claim_ids", [])) <= claim_ids, (
            f"{record['id']}: unknown claim reference"
        )
    evidence_by_id = {record["id"]: record for record in evidence["records"]}
    for claim in claims["claims"]:
        assert claim.get("verification_status") in CLAIM_VERIFICATION, (
            f"{claim['id']}: invalid verification status"
        )
        assert claim.get("public_status") in {"not-approved", "approved", "revoked"}, (
            f"{claim['id']}: invalid public status"
        )
        assert claim.get("evidence_ids"), f"{claim['id']}: claim has no evidence plan"
        assert set(claim["evidence_ids"]) <= evidence_ids, (
            f"{claim['id']}: unknown evidence reference"
        )
        if claim["verification_status"] != "draft":
            assert valid_timestamp(claim.get("as_of")), (
                f"{claim['id']}: non-draft claim must carry a valid as_of date"
            )
        if claim["verification_status"] in {"verified", "independently-reproduced"}:
            assert all(
                evidence_by_id[item]["status"]
                in {"verified", "independently-reproduced"}
                for item in claim["evidence_ids"]
            ), f"{claim['id']}: verified claim cannot cite unverified evidence"
        if claim["public_status"] == "approved":
            assert claim["verification_status"] in {
                "verified",
                "independently-reproduced",
            }, f"{claim['id']}: public approval requires verified evidence"
            assert claim.get("leadership_approval") == "approved", (
                f"{claim['id']}: missing leadership approval"
            )
            assert claim.get("legal_review") in {"cleared", "not-required"}, (
                f"{claim['id']}: legal review not cleared"
            )
            assert valid_timestamp(claim.get("as_of")), (
                f"{claim['id']}: approved claim has no valid date"
            )
            assert all(
                evidence_by_id[item]["status"]
                in {"verified", "independently-reproduced"}
                for item in claim["evidence_ids"]
            ), f"{claim['id']}: approved claim references incomplete evidence"

    for plan in plans:
        plan_claims = plan.get("claim_ids")
        assert isinstance(plan_claims, list) and set(plan_claims) <= claim_ids, (
            f"{plan['id']}: unknown or malformed claim_ids in editorial evidence plan"
        )
        plan_evidence = plan.get("evidence_ids")
        assert isinstance(plan_evidence, list) and set(plan_evidence) <= evidence_ids, (
            f"{plan['id']}: unknown or malformed evidence_ids in editorial evidence plan"
        )
    for article in articles:
        if "claim_ids" in article:
            art_claims = article["claim_ids"]
            assert isinstance(art_claims, list) and set(art_claims) <= claim_ids, (
                f"{article['id']}: unknown claim_ids in editorial article"
            )

    distribution = docs["distribution"]
    unique(distribution["surfaces"], "distribution surfaces")
    claims_by_id = {claim["id"]: claim for claim in claims["claims"]}
    for surface in distribution["surfaces"]:
        assert surface.get("status") in {
            "inventory-required",
            "qualified",
            "published",
            "retired",
        }, f"{surface['id']}: invalid surface status"
        assert surface.get("automation") in {"disabled", "enabled"}, (
            f"{surface['id']}: invalid automation state"
        )
        assert isinstance(surface.get("claims_required"), bool), (
            f"{surface['id']}: missing claims policy"
        )
        surface_claims = surface.get("claim_ids")
        assert isinstance(surface_claims, list) and set(surface_claims) <= claim_ids, (
            f"{surface['id']}: unknown claim reference"
        )
        if surface["status"] == "published":
            assert surface.get("publication_receipt") and surface.get("published_at"), (
                f"{surface['id']}: published surface lacks receipt"
            )
            assert valid_timestamp(surface["published_at"]), (
                f"{surface['id']}: invalid publication date"
            )
            receipt = surface["publication_receipt"]
            if "://" in receipt:
                assert receipt.startswith("https://"), (
                    f"{surface['id']}: insecure publication receipt"
                )
            else:
                assert (ROOT / receipt).exists(), (
                    f"{surface['id']}: missing publication receipt {receipt}"
                )
        if surface["claims_required"] and surface["status"] in {
            "qualified",
            "published",
        }:
            assert surface_claims, f"{surface['id']}: surface has no approved claims"
            assert all(
                claims_by_id[item]["public_status"] == "approved"
                for item in surface_claims
            ), f"{surface['id']}: surface references unapproved claims"
        if surface["automation"] == "enabled":
            assert surface["status"] in {"qualified", "published"}, (
                f"{surface['id']}: automation requires a qualified surface"
            )
            for field in (
                "policy_receipt",
                "authorization_receipt",
                "leadership_approval",
            ):
                assert surface.get(field) == "approved", (
                    f"{surface['id']}: automation lacks {field}"
                )

    website_routes = distribution.get("website_routes")
    assert isinstance(website_routes, list) and len(website_routes) == 12, (
        "missing proposed Intelligence Library routes"
    )
    unique(website_routes, "website routes")
    for route in website_routes:
        assert route.get("path", "").startswith("/") and route.get("purpose"), (
            f"{route['id']}: incomplete route"
        )
        assert (
            route.get("status") == "proposed"
            and route.get("deployment_receipt") is None
        ), f"{route['id']}: proposed route cannot claim deployment"

    community = docs["community"]
    unique(community["domains"], "community domains")
    for domain in community["domains"]:
        assert domain.get("status") in {
            "target-only",
            "qualified",
            "contacted",
            "engaged",
        }, f"{domain['id']}: invalid community status"
        if domain["status"] in {"contacted", "engaged"}:
            assert domain.get("evidence"), f"{domain['id']}: contact requires evidence"
    entry_points = community.get("entry_points")
    assert isinstance(entry_points, list) and len(entry_points) == 55, (
        "missing community-specific article entry points"
    )
    unique(entry_points, "community entry points", key="community")
    for entry in entry_points:
        assert entry.get("cares_about") and entry.get("article_numbers"), (
            f"{entry['id']}: incomplete community entry point"
        )
        assert all(
            number in articles_by_number for number in entry["article_numbers"]
        ), f"{entry['id']}: unknown article reference"
        assert (
            entry.get("status") == "target-only"
            and entry.get("outreach") == "not-started"
        ), f"{entry['id']}: community targeting cannot imply outreach"

    traceability = docs["traceability"]
    assert traceability.get("stages") == list(TRACE_STAGES), (
        "traceability stage contract changed"
    )
    unique(traceability["records"], "traceability records")
    for record in traceability["records"]:
        assert record.get("layer") in layer_ids, (
            f"{record['id']}: unknown architecture layer"
        )
        assert set(record.get("hips", [])) <= hip_ids, (
            f"{record['id']}: unknown HIP reference"
        )
        record_claims = record.get("claim_ids")
        assert isinstance(record_claims, list) and set(record_claims) <= claim_ids, (
            f"{record['id']}: unknown or malformed claim_ids reference"
        )
        assert record.get("invariant"), f"{record['id']}: missing invariant"
        for stage in TRACE_STAGES[1:]:
            assert isinstance(record.get(stage), list), (
                f"{record['id']}: missing {stage} stage"
            )
        for repo in record["implementations"]:
            assert re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo), (
                f"{record['id']}: invalid implementation repository {repo!r}"
            )
        for stage in (
            "contracts",
            "tests",
            "releases",
            "documentation",
            "tutorials",
            "publications",
        ):
            for reference in record[stage]:
                assert isinstance(reference, str) and len(reference.strip()) >= 8, (
                    f"{record['id']}: invalid {stage} reference"
                )
                if "://" in reference:
                    assert reference.startswith("https://"), (
                        f"{record['id']}: insecure {stage} reference"
                    )
                else:
                    assert (ROOT / reference).exists(), (
                        f"{record['id']}: missing {stage} reference {reference}"
                    )
        assert set(record["distribution"]) <= {
            surface["id"] for surface in distribution["surfaces"]
        }, f"{record['id']}: unknown distribution surface"
        assert set(record["articles"]) <= article_ids, (
            f"{record['id']}: unknown editorial article"
        )
        assert set(record["measurement"]) <= evidence_ids, (
            f"{record['id']}: unknown measurement evidence"
        )
        receipts = [
            record.get("conformance_receipt"),
            record.get("release_receipt"),
            record.get("publication_receipt"),
        ]
        if record.get("status") == "planned":
            assert all(receipt is None for receipt in receipts), (
                f"{record['id']}: planned trace cannot carry operational receipts"
            )
        core_stages = (
            "hips",
            "implementations",
            "contracts",
            "tests",
            "releases",
            "documentation",
            "measurement",
        )
        editorial_stages = ("articles", "tutorials", "distribution", "publications")
        operational_receipts = receipts[:2]
        operational = all(record[stage] for stage in core_stages) and all(
            receipt in evidence_ids
            and evidence_by_id[receipt]["status"]
            in {"verified", "independently-reproduced"}
            for receipt in operational_receipts
        )
        if record["publications"]:
            assert receipts[2] in evidence_ids and evidence_by_id[receipts[2]][
                "status"
            ] in {"verified", "independently-reproduced"}, (
                f"{record['id']}: publications require verified publication evidence"
            )
        editorial_count = sum(bool(record[stage]) for stage in editorial_stages)
        editorial_coverage = (
            "missing"
            if editorial_count == 0
            else "complete"
            if editorial_count == len(editorial_stages)
            else "partial"
        )
        assert record.get("editorial_coverage") == editorial_coverage, (
            f"{record['id']}: editorial coverage does not match references"
        )
        if editorial_coverage == "complete":
            articles_by_id = {article["id"]: article for article in articles}
            assert all(
                articles_by_id[item].get("title")
                and articles_by_id[item].get("slug")
                and articles_by_id[item].get("source")
                for item in record["articles"]
            ), (
                f"{record['id']}: complete editorial trace cannot use placeholder article identities"
            )
        assert record.get("status") == ("operational" if operational else "planned"), (
            f"{record['id']}: traceability status exceeds evidence"
        )


def main() -> int:
    validate(load())
    print(
        "specification, editorial, evidence, claims, migration, distribution, community, and traceability registries verified"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
