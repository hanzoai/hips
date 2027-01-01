#!/usr/bin/env python3
"""Prove editorial and evidence registries fail closed."""

from __future__ import annotations

from copy import deepcopy
import importlib.util
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sys.path.insert(0, str(ROOT / "scripts"))
checks = load_module(
    "check_editorial_registries", ROOT / "scripts/check_editorial_registries.py"
)
validate = checks.validate
reconciliation = load_module(
    "project_hip_reconciliation", ROOT / "scripts/project_hip_reconciliation.py"
)


class EditorialRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.docs = checks.load()

    def test_committed_registries_are_valid(self) -> None:
        validate(self.docs)

    def test_unknown_architecture_hip_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["standard"]["architecture"]["layers"][0]["hips"].append("9999")
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_master_architecture_must_remain_living(self) -> None:
        docs = deepcopy(self.docs)
        docs["standard"]["architecture"]["status"] = "implemented"
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_master_layer_names_are_canonical(self) -> None:
        docs = deepcopy(self.docs)
        docs["standard"]["architecture"]["layers"][0]["name"] = "Platform"
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_architecture_heading_is_detected(self) -> None:
        candidates = reconciliation.section_candidates(
            "## Canonical architecture\n", {}
        )
        self.assertTrue(candidates["architecture"])

    def test_hip_inventory_drift_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["hips"]["summary"]["hip_count"] = 9999
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_material_discrepancy_requires_tasks(self) -> None:
        docs = deepcopy(self.docs)
        docs["hips"]["material_discrepancies"][0]["task_plane"] = "email"
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_migration_drift_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["migration"]["records"][0]["canonical"] = "chat"
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_article_numbering_is_preserved(self) -> None:
        docs = deepcopy(self.docs)
        docs["editorial"]["articles"][0]["number"] = 2
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_editorial_portfolio_targets_reconcile(self) -> None:
        docs = deepcopy(self.docs)
        docs["editorial"]["portfolio"]["categories"][0]["target"] += 1
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_canonical_article_identity_is_required(self) -> None:
        docs = deepcopy(self.docs)
        docs["editorial"]["articles"][0]["title"] = None
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_launch_order_is_preserved(self) -> None:
        docs = deepcopy(self.docs)
        docs["editorial"]["launch_priority"][0]["article_number"] = 1
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_media_targets_reconcile(self) -> None:
        docs = deepcopy(self.docs)
        docs["editorial"]["media_targets"]["assets"][0]["target"] += 1
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_editorial_agent_roles_remain_proposed(self) -> None:
        docs = deepcopy(self.docs)
        docs["editorial"]["agent_roles"][0]["status"] = "assigned"
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_editorial_events_cannot_be_claimed_as_live(self) -> None:
        docs = deepcopy(self.docs)
        docs["editorial"]["editorial_events"][0]["emitted"] = True
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_evidence_plan_requires_canonical_article_number(self) -> None:
        docs = deepcopy(self.docs)
        docs["editorial"]["evidence_plans"][0]["article_number"] = None
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_unknown_claim_evidence_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["claims"]["claims"][0]["evidence_ids"] = ["missing-evidence"]
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_claim_without_evidence_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["claims"]["claims"][0]["evidence_ids"] = []
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_verified_evidence_requires_source_date_and_artifacts(self) -> None:
        docs = deepcopy(self.docs)
        docs["evidence"]["records"][0]["status"] = "verified"
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_verified_evidence_source_and_date_must_be_usable(self) -> None:
        docs = deepcopy(self.docs)
        evidence = docs["evidence"]["records"][0]
        evidence.update(
            status="verified",
            source="x",
            observed_at="x",
            artifacts=["standard.json"],
        )
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_public_claim_without_verified_evidence_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        claim = docs["claims"]["claims"][0]
        claim.update(
            public_status="approved",
            leadership_approval="approved",
            legal_review="cleared",
            as_of="2026-11-29",
        )
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_distribution_automation_without_approval_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        surface = docs["distribution"]["surfaces"][0]
        surface.update(
            status="qualified",
            automation="enabled",
            policy_receipt="approved",
            authorization_receipt="approved",
            leadership_approval="approved",
        )
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_published_surface_requires_receipt_and_approved_claims(self) -> None:
        docs = deepcopy(self.docs)
        docs["distribution"]["surfaces"][0]["status"] = "published"
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_publication_date_must_be_valid(self) -> None:
        docs = deepcopy(self.docs)
        surface = docs["distribution"]["surfaces"][0]
        surface.update(
            status="published",
            publication_receipt="standard.json",
            published_at="x",
        )
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_proposed_library_route_cannot_claim_deployment(self) -> None:
        docs = deepcopy(self.docs)
        docs["distribution"]["website_routes"][0]["status"] = "live"
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_community_entry_point_requires_canonical_article(self) -> None:
        docs = deepcopy(self.docs)
        docs["community"]["entry_points"][0]["article_numbers"] = [101]
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_community_contact_without_evidence_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["community"]["domains"][0]["status"] = "contacted"
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_traceability_cannot_skip_stages(self) -> None:
        docs = deepcopy(self.docs)
        docs["traceability"]["records"][0]["status"] = "operational"
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_traceability_references_must_resolve(self) -> None:
        docs = deepcopy(self.docs)
        docs["traceability"]["records"][0]["tests"] = ["not-a-real-reference"]
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_operational_trace_does_not_require_editorial_coverage(self) -> None:
        docs = deepcopy(self.docs)
        evidence = docs["evidence"]["records"][0]
        evidence.update(
            status="verified",
            source={"path": "standard.json"},
            observed_at="2026-11-29",
            artifacts=["standard.json"],
        )
        record = docs["traceability"]["records"][0]
        record.update(
            implementations=["hanzoai/hips"],
            contracts=["standard.json"],
            tests=["scripts/check_editorial_registries.py"],
            releases=["https://factory.hanzo.ai/hanzoai/hips/releases"],
            documentation=["HIPs/hip-0000-hanzo-ai-architecture-framework.md"],
            measurement=[evidence["id"]],
            conformance_receipt=evidence["id"],
            release_receipt=evidence["id"],
            publication_receipt=None,
            editorial_coverage="missing",
            status="operational",
        )
        validate(docs)

    def test_traceability_operational_requires_verified_receipts(self) -> None:
        docs = deepcopy(self.docs)
        record = docs["traceability"]["records"][0]
        record.update(
            implementations=["hanzoai/hips"],
            contracts=["standard.json"],
            tests=["scripts/check_editorial_registries.py"],
            releases=["https://factory.hanzo.ai/hanzoai/hips/releases"],
            documentation=["HIPs/hip-0000-hanzo-ai-architecture-framework.md"],
            articles=["article-001"],
            tutorials=["HIPs/hip-0000-hanzo-ai-architecture-framework.md"],
            distribution=["hanzo-ai"],
            publications=["https://factory.hanzo.ai/hanzoai/hips"],
            measurement=["evidence.hip-corpus"],
            conformance_receipt="missing-conformance",
            release_receipt="missing-release",
            publication_receipt="missing-publication",
            status="operational",
        )
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_unassigned_hip_category_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["hips"]["hips"][0]["category"] = None
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_unassigned_hip_architecture_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["hips"]["hips"][0]["architecture_layers"] = []
        docs["hips"]["hips"][0]["architecture_assignment"] = "unassigned"
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_invalid_top_level_as_of_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["claims"]["as_of"] = "not-a-date"
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_private_org_leak_in_public_registry_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["claims"]["policy"] += " See hanzo-inc/private-tracker."
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_missing_evidence_cannot_carry_artifacts(self) -> None:
        docs = deepcopy(self.docs)
        missing = next(r for r in docs["evidence"]["records"] if r["status"] == "missing")
        missing["artifacts"] = ["standard.json"]
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_non_draft_claim_requires_valid_as_of(self) -> None:
        docs = deepcopy(self.docs)
        reconciled = next(
            c for c in docs["claims"]["claims"] if c["verification_status"] != "draft"
        )
        reconciled["as_of"] = None
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_verified_claim_cannot_cite_unverified_evidence(self) -> None:
        docs = deepcopy(self.docs)
        claim = docs["claims"]["claims"][0]
        claim.update(verification_status="verified", as_of="2026-11-30")
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_unknown_claim_in_editorial_plan_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["editorial"]["evidence_plans"][0]["claim_ids"].append("claim.nonexistent")
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_unknown_evidence_in_editorial_plan_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["editorial"]["evidence_plans"][0]["evidence_ids"].append("evidence.nonexistent")
        with self.assertRaises(AssertionError):
            validate(docs)

    def test_unknown_claim_in_traceability_is_rejected(self) -> None:
        docs = deepcopy(self.docs)
        docs["traceability"]["records"][0]["claim_ids"].append("claim.nonexistent")
        with self.assertRaises(AssertionError):
            validate(docs)


if __name__ == "__main__":
    unittest.main(verbosity=2)
