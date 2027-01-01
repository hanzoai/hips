#!/usr/bin/env python3
"""Prove ecosystem ownership, qualification, and campaign evidence gates fail closed."""

from __future__ import annotations

from copy import deepcopy
import importlib.util
import json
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


ecosystem = load_module("ecosystem", ROOT / "scripts/ecosystem.py")
sys.modules["ecosystem"] = ecosystem
canonical_apps = ecosystem.canonical_apps
campaign_checks = load_module(
    "check_ecosystem_campaigns", ROOT / "scripts/check_ecosystem_campaigns.py"
)
validate_campaigns = campaign_checks.validate
validate_campaign = campaign_checks.validate_campaign
validate_registry = load_module(
    "check_oss_targets", ROOT / "scripts/check-oss-targets.py"
).validate


def complete_campaign(campaign: dict, complete_tasks: bool = True) -> None:
    revision = campaign["upstream"]["revision"]
    landing_url = f"https://github.com/{campaign['upstream']['repo']}/tree/{revision}"
    url_receipt = "scripts/test-fixtures/ecosystem-url-receipt.json"
    receipt = "scripts/test-ecosystem.py"
    campaign["support_verification"] = {
        "status": "verified",
        "evidence": "HIPs/hip-1418-hanzo-ai-application-catalog.md",
    }
    campaign["existing_integrations"] = [
        {
            "status": "tested",
            "evidence": "ecosystem-campaigns.json",
            "revision": revision,
            "test_receipt": receipt,
        }
    ]
    campaign["demonstration"].update(
        status="working",
        url=landing_url,
        url_receipt=url_receipt,
        revision=revision,
        test_receipt=receipt,
    )
    campaign["installation"].update(
        status="working",
        path="scripts/check_ecosystem_campaigns.py",
        test_receipt=receipt,
    )
    campaign["migration"].update(
        status="working",
        path="scripts/check_ecosystem_campaigns.py",
        test_receipt=receipt,
    )
    campaign["landing_page"].update(
        status="live",
        url=landing_url,
        url_receipt=url_receipt,
        commerce_product_id="prod_opencode",
        receipt=receipt,
    )
    campaign["compatibility_monitor"].update(
        status="active",
        workflow=".hanzo/workflows/ci.yml",
        last_receipt=receipt,
    )
    for event in campaign["events"].values():
        event.update(status="instrumented", schema_receipt=receipt)
    if complete_tasks:
        for index, task in enumerate(campaign["engineering_tasks"], start=1):
            task.update(
                status="done",
                task_id=f"TASKS-{index:03d}",
                evidence=receipt,
            )
    campaign["status"] = "operational"


class EcosystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = json.loads((ROOT / "app-catalog.json").read_text())
        cls.registry = json.loads((ROOT / "oss-ecosystem-targets.json").read_text())
        cls.campaigns = json.loads((ROOT / "ecosystem-campaigns.json").read_text())

    def test_committed_registries_are_valid(self) -> None:
        validate_registry(self.registry, self.catalog)
        validate_campaigns(self.campaigns, self.registry, self.catalog)

    def test_aliases_resolve_and_deduplicate(self) -> None:
        self.assertEqual(
            canonical_apps(
                ["agents", "bot", "jobs", "auto", "assets"], self.catalog
            ),
            ["bot", "tasks", "flow", "library"],
        )

    def test_retired_alias_is_exempt(self) -> None:
        # "sign" was retired 2026-11-30 (catalog #78 Hanzo Sign removed, AGPL
        # quarantine) but its alias is kept so the "eSign replaces Sign"
        # compatibility mapping in HIP-1418 §1.1 keeps working:
        # canonical_app_ids() must not reject the retired alias, and
        # canonical_apps() must still resolve it to "esign".
        self.assertNotIn("sign", {app["id"] for app in self.catalog["apps"]})
        ecosystem.canonical_app_ids(self.catalog)
        self.assertEqual(canonical_apps(["sign"], self.catalog), ["esign"])

    def test_unknown_application_is_rejected(self) -> None:
        with self.assertRaises(AssertionError):
            canonical_apps(["not-a-hanzo-app"], self.catalog)

    def test_ownership_rule_change_is_rejected(self) -> None:
        catalog = deepcopy(self.catalog)
        catalog["ownership"]["rules"]["tasks"] = "Another execution plane is allowed."
        with self.assertRaises(AssertionError):
            validate_registry(self.registry, catalog)

    def test_alias_target_drift_is_rejected(self) -> None:
        catalog = deepcopy(self.catalog)
        catalog["ownership"]["aliases"]["agents"]["canonical_id"] = "chat"
        with self.assertRaises(AssertionError):
            validate_registry(self.registry, catalog)

    def test_additional_canonical_id_drift_is_rejected(self) -> None:
        catalog = deepcopy(self.catalog)
        catalog["ownership"]["additional_canonical_ids"].append("libary")
        with self.assertRaises(AssertionError):
            validate_registry(self.registry, catalog)

    def test_legacy_target_mapping_is_rejected(self) -> None:
        registry = deepcopy(self.registry)
        registry["targets"][0]["hanzo_apps"].append("agents")
        with self.assertRaises(AssertionError):
            validate_registry(registry, self.catalog)

    def test_duplicate_canonical_owner_is_rejected(self) -> None:
        registry = deepcopy(self.registry)
        registry["targets"][0]["hanzo_apps"].append("bot")
        with self.assertRaises(AssertionError):
            validate_registry(registry, self.catalog)

    def test_archived_target_cannot_be_shipping_qualified(self) -> None:
        registry = deepcopy(self.registry)
        archived = next(t for t in registry["targets"] if t["is_archived"])
        archived["shipping_qualified"] = True
        with self.assertRaises(AssertionError):
            validate_registry(registry, self.catalog)

    def test_active_target_cannot_be_shipping_qualified(self) -> None:
        registry = deepcopy(self.registry)
        registry["targets"][0]["shipping_qualified"] = True
        with self.assertRaises(AssertionError):
            validate_registry(registry, self.catalog)

    def test_repository_scope_cannot_be_promoted_without_receipts(self) -> None:
        registry = deepcopy(self.registry)
        registry["targets"][0]["license_boundary"]["transitive_dependencies"] = (
            "qualified"
        )
        with self.assertRaises(AssertionError):
            validate_registry(registry, self.catalog)

    def test_unqualified_dependency_claim_is_rejected(self) -> None:
        registry = deepcopy(self.registry)
        registry["targets"][0]["license_boundary"]["transitive_dependencies"] = (
            "unknown"
        )
        with self.assertRaises(AssertionError):
            validate_registry(registry, self.catalog)

    def test_summary_drift_is_rejected(self) -> None:
        registry = deepcopy(self.registry)
        registry["summary"]["stars_total"] += 1
        with self.assertRaises(AssertionError):
            validate_registry(registry, self.catalog)

    def test_license_file_digest_drift_is_rejected(self) -> None:
        registry = deepcopy(self.registry)
        pytorch = next(t for t in registry["targets"] if t["repo"] == "pytorch/pytorch")
        pytorch["license_boundary"]["license_file"]["sha256"] = "0" * 64
        with self.assertRaises(AssertionError):
            validate_registry(registry, self.catalog)

    def test_superseded_upstream_cannot_become_a_dependency(self) -> None:
        registry = deepcopy(self.registry)
        postal = next(
            t for t in registry["targets"] if t["repo"] == "postalserver/postal"
        )
        postal["dependency_status"] = "candidate"
        with self.assertRaises(AssertionError):
            validate_registry(registry, self.catalog)

    def test_managed_hosting_cannot_be_qualified_without_acceptance(self) -> None:
        registry = deepcopy(self.registry)
        hosted = next(
            t for t in registry["targets"] if t["strategy"] == "managed-hosting"
        )
        hosted["hosting_qualification"]["status"] = "qualified"
        with self.assertRaises(AssertionError):
            validate_registry(registry, self.catalog)

    def test_commercial_gap_must_remain_a_hypothesis(self) -> None:
        registry = deepcopy(self.registry)
        registry["commercial_gaps"][0]["rationale"] = (
            "No eligible implementation exists."
        )
        with self.assertRaises(AssertionError):
            validate_registry(registry, self.catalog)

    def test_campaign_revision_drift_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        campaigns["campaigns"][0]["upstream"]["revision"] = "0" * 40
        with self.assertRaises(AssertionError):
            validate_campaigns(campaigns, self.registry, self.catalog)

    def test_campaign_license_boundary_drift_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        boundary = campaigns["campaigns"][0]["upstream"]["license_boundary"]
        boundary["transitive_dependencies"] = "qualified"
        with self.assertRaises(AssertionError):
            validate_campaigns(campaigns, self.registry, self.catalog)

    def test_operational_status_without_evidence_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        campaigns["campaigns"][0]["status"] = "operational"
        with self.assertRaises(AssertionError):
            validate_campaigns(campaigns, self.registry, self.catalog)

    def test_missing_conversion_event_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        del campaigns["campaigns"][0]["events"]["conversion"]
        with self.assertRaises(AssertionError):
            validate_campaigns(campaigns, self.registry, self.catalog)

    def test_instrumented_event_without_schema_receipt_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        campaigns["campaigns"][0]["events"]["activation"]["status"] = "instrumented"
        with self.assertRaises(AssertionError):
            validate_campaigns(campaigns, self.registry, self.catalog)

    def test_working_demo_without_test_receipt_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        demo = campaigns["campaigns"][0]["demonstration"]
        demo.update(
            status="working",
            url="https://github.com/openclaw/openclaw/tree/943da73f9b0c4c2191eb466b913883033ea5d381",
            url_receipt="scripts/test-fixtures/ecosystem-url-receipt.json",
            revision=campaigns["campaigns"][0]["upstream"]["revision"],
        )
        with self.assertRaises(AssertionError):
            validate_campaigns(campaigns, self.registry, self.catalog)

    def test_completed_task_without_evidence_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        campaigns["campaigns"][0]["engineering_tasks"][0]["status"] = "done"
        with self.assertRaises(AssertionError):
            validate_campaigns(campaigns, self.registry, self.catalog)

    def test_complete_evidence_can_promote_a_campaign(self) -> None:
        campaigns = deepcopy(self.campaigns)
        campaign = campaigns["campaigns"][0]
        complete_campaign(campaign)
        target = next(
            t
            for t in self.registry["targets"]
            if t["repo"] == campaign["upstream"]["repo"]
        )
        validate_campaign(campaign, target, self.catalog)

    def test_operational_campaign_with_unfinished_tasks_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        campaign = campaigns["campaigns"][0]
        complete_campaign(campaign, complete_tasks=False)
        target = next(
            t
            for t in self.registry["targets"]
            if t["repo"] == campaign["upstream"]["repo"]
        )
        with self.assertRaises(AssertionError):
            validate_campaign(campaign, target, self.catalog)

    def test_duplicate_completed_task_ids_are_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        campaign = campaigns["campaigns"][0]
        complete_campaign(campaign)
        campaign["engineering_tasks"][1]["task_id"] = campaign["engineering_tasks"][0][
            "task_id"
        ]
        target = next(
            t
            for t in self.registry["targets"]
            if t["repo"] == campaign["upstream"]["repo"]
        )
        with self.assertRaises(AssertionError):
            validate_campaign(campaign, target, self.catalog)

    def test_placeholder_evidence_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        campaign = campaigns["campaigns"][0]
        campaign["support_verification"] = {
            "status": "verified",
            "evidence": "xxxxxxxx",
        }
        target = next(
            t
            for t in self.registry["targets"]
            if t["repo"] == campaign["upstream"]["repo"]
        )
        with self.assertRaises(AssertionError):
            validate_campaign(campaign, target, self.catalog)

    def test_nonexistent_receipt_path_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        campaign = campaigns["campaigns"][0]
        campaign["demonstration"].update(
            status="working",
            url="https://github.com/openclaw/openclaw/tree/943da73f9b0c4c2191eb466b913883033ea5d381",
            url_receipt="scripts/test-fixtures/ecosystem-url-receipt.json",
            revision=campaign["upstream"]["revision"],
            test_receipt="missing/receipt.json",
        )
        target = next(
            t
            for t in self.registry["targets"]
            if t["repo"] == campaign["upstream"]["repo"]
        )
        with self.assertRaises(AssertionError):
            validate_campaign(campaign, target, self.catalog)

    def test_placeholder_demo_url_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        campaign = campaigns["campaigns"][0]
        campaign["demonstration"].update(
            status="working",
            url="https://example.com/demo",
            revision=campaign["upstream"]["revision"],
            test_receipt="scripts/test-ecosystem.py",
        )
        target = next(
            t
            for t in self.registry["targets"]
            if t["repo"] == campaign["upstream"]["repo"]
        )
        with self.assertRaises(AssertionError):
            validate_campaign(campaign, target, self.catalog)

    def test_url_without_verified_receipt_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        campaign = campaigns["campaigns"][0]
        complete_campaign(campaign)
        campaign["demonstration"]["url_receipt"] = None
        target = next(
            t
            for t in self.registry["targets"]
            if t["repo"] == campaign["upstream"]["repo"]
        )
        with self.assertRaises(AssertionError):
            validate_campaign(campaign, target, self.catalog)

    def test_url_receipt_subject_drift_is_rejected(self) -> None:
        campaigns = deepcopy(self.campaigns)
        campaign = campaigns["campaigns"][0]
        complete_campaign(campaign)
        campaign["demonstration"]["url"] = "https://factory.hanzo.ai/hanzoai/hips"
        target = next(
            t
            for t in self.registry["targets"]
            if t["repo"] == campaign["upstream"]["repo"]
        )
        with self.assertRaises(AssertionError):
            validate_campaign(campaign, target, self.catalog)

    def test_forbidden_catalog_terms_fail_closed(self) -> None:
        for bad in ("OpenClaw", "OpenCode", "Ollama", "DuckDB", "Medusa", "AnyOS", "subnet", "AGPL-3.0", "GPL-3.0"):
            hits = ecosystem.find_forbidden_catalog_terms({"alternatives": [bad]}, allow_private_org=True)
            self.assertTrue(hits, f"expected {bad!r} to be flagged")
        leak = ecosystem.find_forbidden_catalog_terms(
            {"issue": "https://factory.hanzo.ai/hanzo-inc/app/issues/589"},
            allow_private_org=False,
        )
        self.assertTrue(leak, "expected hanzo-inc/ leak to be flagged in public projections")
        self.assertEqual(
            ecosystem.find_forbidden_catalog_terms(self.catalog, allow_private_org=True),
            [],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
