#!/usr/bin/env python3
"""Validate ecosystem acquisition campaigns against the qualified upstream registry."""

from __future__ import annotations

import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from ecosystem import canonical_apps

ROOT = Path(__file__).resolve().parents[1]
CAMPAIGNS_PATH = ROOT / "ecosystem-campaigns.json"
REGISTRY_PATH = ROOT / "oss-ecosystem-targets.json"
APP_CATALOG_PATH = ROOT / "app-catalog.json"

P0_REPOS = {
    "openclaw/openclaw",
    "anomalyco/opencode",
    "ollama/ollama",
    "langchain-ai/langchain",
    "ggml-org/llama.cpp",
    "vllm-project/vllm",
    "tauri-apps/tauri",
    "astral-sh/uv",
    "excalidraw/excalidraw",
    "typst/typst",
    "duckdb/duckdb",
    "pola-rs/polars",
    "godotengine/godot",
    "bevyengine/bevy",
    "kubernetes/kubernetes",
    "pytorch/pytorch",
}
MECHANISMS = {
    "inference",
    "hosting",
    "native-application",
    "intelligence-overlay",
    "migration",
}
EVENTS = {"installation", "activation", "retention", "conversion"}
SHA40_RE = re.compile(r"^[a-f0-9]{40}$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


BLOCKED_HOSTS = {"example.com", "example.org", "localhost", "127.0.0.1"}
PLACEHOLDERS = {"xxxxxxxx", "placeholder", "todo", "tbd", "none"}


def require_identifier(value: object, context: str) -> None:
    assert isinstance(value, str) and re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9_.:-]{2,}", value
    ), f"{context}: invalid identifier"
    assert value.lower() not in PLACEHOLDERS, f"{context}: placeholder identifier"


def require_reference(value: object, context: str) -> None:
    assert isinstance(value, str), f"{context}: missing evidence"
    text = value.strip()
    assert len(text) >= 8 and text.lower() not in PLACEHOLDERS and set(text) != {"x"}, (
        f"{context}: placeholder evidence"
    )
    assert "://" not in text, (
        f"{context}: evidence must be a repository-relative receipt"
    )
    path = Path(text)
    assert not path.is_absolute() and ".." not in path.parts, (
        f"{context}: evidence path must be repository-relative"
    )
    assert (ROOT / path).exists(), f"{context}: evidence path does not exist: {text}"


def require_url(value: object, context: str) -> None:
    assert isinstance(value, str), f"{context}: missing URL"
    parsed = urlsplit(value)
    assert parsed.scheme == "https", f"{context}: URL must use HTTPS"
    assert parsed.hostname and parsed.hostname.lower() not in BLOCKED_HOSTS, (
        f"{context}: placeholder URL"
    )
    assert parsed.path not in {"", "/"}, f"{context}: URL has no path"


def require_url_receipt(value: object, url: str, revision: str, context: str) -> None:
    require_reference(value, f"{context} URL receipt")
    receipt = json.loads((ROOT / str(value)).read_text(encoding="utf-8"))
    assert receipt.get("schema_version") == "1.0.0", (
        f"{context}: invalid URL receipt schema"
    )
    assert receipt.get("subject") == url, f"{context}: URL receipt subject mismatch"
    assert receipt.get("revision") == revision, (
        f"{context}: URL receipt revision mismatch"
    )
    assert ISO_DATE_RE.fullmatch(str(receipt.get("verified_at", ""))), (
        f"{context}: URL receipt has no verification date"
    )
    assert (
        type(receipt.get("http_status")) is int and 200 <= receipt["http_status"] < 300
    ), f"{context}: URL receipt does not prove a successful response"


def readiness(campaign: dict) -> str:
    integrations = campaign["existing_integrations"]
    events = campaign["events"]
    operational = (
        campaign["support_verification"]["status"] == "verified"
        and any(i["status"] in {"tested", "live"} for i in integrations)
        and all(t["status"] == "done" for t in campaign["engineering_tasks"])
        and campaign["demonstration"]["status"] == "working"
        and campaign["installation"]["status"] == "working"
        and campaign["migration"]["status"] == "working"
        and campaign["landing_page"]["status"] == "live"
        and campaign["compatibility_monitor"]["status"] == "active"
        and all(e["status"] == "instrumented" for e in events.values())
    )
    return "operational" if operational else "planned"


def validate_campaign(campaign: dict, target: dict, catalog: dict) -> None:
    campaign_id = campaign.get("id")
    assert isinstance(campaign_id, str) and re.fullmatch(r"[a-z0-9-]+", campaign_id), (
        campaign
    )
    context = campaign_id
    assert campaign["status"] == readiness(campaign), (
        f"{context}: status exceeds evidence"
    )

    upstream = campaign.get("upstream")
    assert isinstance(upstream, dict), f"{context}: missing upstream"
    assert upstream.get("name") == target["name"], f"{context}: upstream name mismatch"
    assert upstream.get("repo") == target["repo"], f"{context}: upstream repo mismatch"
    assert upstream.get("revision") == target["head_sha"], (
        f"{context}: upstream revision is not pinned"
    )
    assert SHA40_RE.fullmatch(upstream["revision"]), (
        f"{context}: invalid upstream revision"
    )
    assert upstream.get("license_spdx") == target["license_spdx"], (
        f"{context}: license mismatch"
    )
    assert upstream.get("github_license_spdx") == target["github_license_spdx"], (
        f"{context}: GitHub license mismatch"
    )
    assert upstream.get("license_boundary") == target["license_boundary"], (
        f"{context}: license boundary differs from qualified registry"
    )
    assert upstream.get("qualification_status") == target["qualification_status"], (
        f"{context}: qualification status differs from registry"
    )
    assert upstream.get("dependency_status") == target["dependency_status"], (
        f"{context}: dependency status differs from registry"
    )
    assert upstream.get("strategy") == target["strategy"], (
        f"{context}: strategy mismatch"
    )
    assert target["qualification_status"] != "historical-reference", (
        f"{context}: archived upstream cannot have an active acquisition campaign"
    )

    apps = campaign.get("hanzo_apps")
    assert isinstance(apps, list) and apps, f"{context}: missing product mappings"
    assert canonical_apps(apps, catalog) == apps, (
        f"{context}: noncanonical product mapping"
    )
    assert apps == target["hanzo_apps"], (
        f"{context}: product mappings differ from target registry"
    )
    assert campaign.get("acquisition_product"), (
        f"{context}: missing acquisition product"
    )
    assert campaign.get("commercial_conversion"), (
        f"{context}: missing commercial conversion"
    )

    support = campaign.get("support_verification")
    assert isinstance(support, dict), f"{context}: missing support verification"
    assert support.get("status") in {"unverified", "verified"}, (
        f"{context}: invalid support status"
    )
    if support["status"] == "verified":
        require_reference(support.get("evidence"), f"{context} support verification")

    integrations = campaign.get("existing_integrations")
    assert isinstance(integrations, list), (
        f"{context}: missing integration evidence list"
    )
    for integration in integrations:
        assert integration.get("status") in {"code", "tested", "documented", "live"}, (
            f"{context}: invalid integration status"
        )
        require_reference(integration.get("evidence"), f"{context} integration")
        assert integration.get("revision") == upstream["revision"], (
            f"{context}: integration evidence is not bound to the pinned revision"
        )
        if integration["status"] in {"tested", "live"}:
            require_reference(
                integration.get("test_receipt"), f"{context} integration test"
            )
        if integration["status"] == "live":
            require_url(integration.get("url"), f"{context} live integration")
            require_url_receipt(
                integration.get("url_receipt"),
                integration["url"],
                upstream["revision"],
                f"{context} live integration",
            )

    tasks = campaign.get("engineering_tasks")
    assert isinstance(tasks, list) and len(tasks) >= 3, (
        f"{context}: missing engineering tasks"
    )
    task_ids = set()
    completed_task_ids = set()
    for task in tasks:
        task_id = task.get("id")
        assert isinstance(task_id, str), f"{context}: task ID must be a string"
        assert task_id.startswith(campaign_id + "-"), (
            f"{context}: invalid task ID {task_id}"
        )
        assert task_id not in task_ids, f"{context}: duplicate task ID {task_id}"
        task_ids.add(task_id)
        assert task.get("title"), f"{context}: task without title"
        assert task.get("status") in {"todo", "in_progress", "blocked", "done"}, (
            f"{context}: invalid task status"
        )
        assert task.get("task_plane") == "tasks", f"{context}: work must use Tasks"
        if task["status"] == "done":
            require_identifier(task.get("task_id"), f"{context} completed task")
            assert task["task_id"] not in completed_task_ids, (
                f"{context}: duplicate completed Tasks item {task['task_id']}"
            )
            completed_task_ids.add(task["task_id"])
            require_reference(task.get("evidence"), f"{context} completed task")

    engagement = campaign.get("engagement")
    assert isinstance(engagement, dict), f"{context}: missing engagement record"
    assert engagement.get("maintainer_status") in {
        "unassigned",
        "contacted",
        "engaged",
    }, f"{context}: invalid maintainer status"
    assert engagement.get("community_status") in {
        "not-contacted",
        "contacted",
        "engaged",
    }, f"{context}: invalid community status"
    if (
        engagement["maintainer_status"] != "unassigned"
        or engagement["community_status"] != "not-contacted"
    ):
        require_reference(engagement.get("evidence"), f"{context} engagement")

    channels = campaign.get("acquisition_channels")
    assert isinstance(channels, list) and len(channels) >= 2, (
        f"{context}: missing acquisition channels"
    )

    demonstration = campaign.get("demonstration")
    assert demonstration.get("status") in {"missing", "planned", "working"}, (
        f"{context}: invalid demonstration status"
    )
    if demonstration["status"] in {"planned", "working"}:
        acceptance = demonstration.get("acceptance")
        assert isinstance(acceptance, list) and acceptance, (
            f"{context}: missing demo acceptance"
        )
    if demonstration["status"] == "working":
        require_url(demonstration.get("url"), f"{context} demo")
        require_url_receipt(
            demonstration.get("url_receipt"),
            demonstration["url"],
            upstream["revision"],
            f"{context} demo",
        )
        require_reference(demonstration.get("test_receipt"), f"{context} demo test")
        assert demonstration.get("revision") == upstream["revision"], (
            f"{context}: demo revision mismatch"
        )

    installation = campaign.get("installation")
    assert installation.get("status") in {"missing", "planned", "working"}, (
        f"{context}: invalid installation status"
    )
    if installation["status"] in {"planned", "working"}:
        acceptance = installation.get("acceptance")
        assert isinstance(acceptance, list) and acceptance, (
            f"{context}: missing install acceptance"
        )
    if installation["status"] == "working":
        require_reference(installation.get("path"), f"{context} installation")
        require_reference(
            installation.get("test_receipt"), f"{context} installation test"
        )

    migration = campaign.get("migration")
    assert migration.get("status") in {"missing", "planned", "working"}, (
        f"{context}: invalid migration status"
    )
    if migration["status"] in {"planned", "working"}:
        acceptance = migration.get("acceptance")
        assert isinstance(acceptance, list) and acceptance, (
            f"{context}: missing migration acceptance"
        )
    if migration["status"] == "working":
        require_reference(migration.get("path"), f"{context} migration")
        require_reference(migration.get("test_receipt"), f"{context} migration test")

    landing = campaign.get("landing_page")
    assert landing.get("status") in {"missing", "planned", "live"}, (
        f"{context}: invalid landing status"
    )
    if landing["status"] in {"planned", "live"}:
        assert landing.get("path") == f"/ecosystem/{campaign_id}", (
            f"{context}: invalid landing path"
        )
    if landing["status"] == "live":
        require_url(landing.get("url"), f"{context} landing page")
        require_url_receipt(
            landing.get("url_receipt"),
            landing["url"],
            upstream["revision"],
            f"{context} landing page",
        )
        require_identifier(
            landing.get("commerce_product_id"), f"{context} Commerce product"
        )
        require_reference(landing.get("receipt"), f"{context} landing receipt")

    monitor = campaign.get("compatibility_monitor")
    assert monitor.get("status") in {"missing", "planned", "active"}, (
        f"{context}: invalid monitor status"
    )
    assert monitor.get("failure_task_plane") == "tasks", (
        f"{context}: failures must create Tasks work"
    )
    assert monitor.get("upstream_revision") == upstream["revision"], (
        f"{context}: monitor revision mismatch"
    )
    if monitor["status"] == "active":
        require_reference(monitor.get("workflow"), f"{context} compatibility workflow")
        require_reference(
            monitor.get("last_receipt"), f"{context} compatibility receipt"
        )

    events = campaign.get("events")
    assert isinstance(events, dict) and set(events) == EVENTS, (
        f"{context}: invalid event set"
    )
    for event_name, event in events.items():
        assert event.get("name") == f"ecosystem.{campaign_id}.{event_name}", (
            f"{context}: invalid {event_name} event name"
        )
        assert event.get("status") in {"uninstrumented", "instrumented"}, (
            f"{context}: invalid {event_name} event status"
        )
        assert event.get("criteria"), f"{context}: missing {event_name} criteria"
        if event["status"] == "instrumented":
            require_reference(
                event.get("schema_receipt"), f"{context} {event_name} schema"
            )


def validate(doc: dict, registry: dict, catalog: dict) -> None:
    assert doc.get("schema_version") == "1.0.0", "unsupported campaign registry schema"
    assert doc.get("source_hip") == "HIP-1418", "campaign source_hip must be HIP-1418"
    source = doc.get("source_registry")
    assert source == {
        "path": "oss-ecosystem-targets.json",
        "schema_version": "1.1.0",
    }, "campaign registry must identify its qualified source"
    assert set(doc.get("acquisition_mechanisms", [])) == MECHANISMS, (
        "campaign registry must expose all five acquisition mechanisms"
    )
    contract = doc.get("delivery_contract")
    assert isinstance(contract, dict) and contract.get("failure_handling") == (
        "Every failed compatibility or acceptance run creates idempotent remediation work in Tasks."
    ), "missing delivery failure contract"
    assert len(contract.get("required_stages", [])) >= 9, (
        "missing campaign delivery stages"
    )
    event_contract = doc.get("event_contract")
    assert isinstance(event_contract, dict), "missing acquisition event contract"
    assert set(event_contract.get("required_properties", [])) == {
        "campaign_id",
        "upstream_repo",
        "upstream_revision",
        "hanzo_app_id",
        "principal_id",
        "occurred_at",
    }, "acquisition events must bind campaign, revision, product, principal, and time"
    assert set(event_contract.get("prohibited_properties", [])) >= {
        "email",
        "api_key",
        "token",
        "secret",
        "mnemonic",
        "private_key",
    }, "acquisition events must prohibit credentials and direct personal identifiers"
    evidence_contract = doc.get("evidence_contract")
    assert isinstance(evidence_contract, dict), "missing evidence receipt contract"
    assert set(evidence_contract.get("url_receipt_fields", [])) == {
        "schema_version",
        "subject",
        "revision",
        "verified_at",
        "http_status",
    }, "URL receipts must bind URL, revision, verification date, and HTTP result"
    non_claims = doc.get("non_claims")
    assert isinstance(non_claims, list) and len(non_claims) >= 4, (
        "missing non-claim boundaries"
    )

    targets = {
        t["repo"]: t
        for t in registry["targets"]
        if t["priority_tier"] == "P0-community"
    }
    assert set(targets) == P0_REPOS, "qualified P0 community set changed"
    campaigns = doc.get("campaigns")
    assert isinstance(campaigns, list) and len(campaigns) == 16, (
        "must have exactly 16 P0 campaigns"
    )
    repos = [c["upstream"]["repo"] for c in campaigns]
    assert len(set(repos)) == 16 and set(repos) == P0_REPOS, (
        "P0 campaigns must cover each target once"
    )
    assert len({c["id"] for c in campaigns}) == 16, "duplicate campaign IDs"
    for campaign in campaigns:
        validate_campaign(campaign, targets[campaign["upstream"]["repo"]], catalog)

    operational = sum(c["status"] == "operational" for c in campaigns)
    print(
        f"16 P0 ecosystem campaigns verified ({operational} operational, {16 - operational} planned); "
        "pinned revisions, license boundaries, canonical products, Tasks work, demos, installation, "
        "migration, Commerce pages, monitoring, and conversion events checked."
    )


def main() -> int:
    doc = json.loads(CAMPAIGNS_PATH.read_text(encoding="utf-8"))
    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    catalog = json.loads(APP_CATALOG_PATH.read_text(encoding="utf-8"))
    validate(doc, registry, catalog)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
