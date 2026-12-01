"""Shared application-ownership rules for ecosystem registries."""

from __future__ import annotations

import re
from typing import Any, Iterable

FORBIDDEN_CATALOG_PATTERNS: tuple[tuple[str, re.Pattern[str], str], ...] = (
    ("OpenClaw", re.compile(r"\bOpenClaw\b", re.I), "retired competitor term; canonical product is hanzo.bot"),
    ("OpenCode", re.compile(r"\bOpenCode\b", re.I), "retired competitor term; canonical product is Hanzo Dev"),
    ("Ollama", re.compile(r"\bOllama\b", re.I), "retired stack term; inference is native to hanzoai/engine"),
    ("DuckDB", re.compile(r"\bDuckDB\b", re.I), "retired stack term; canonical stack uses DataFusion/Polars/Arrow and ClickHouse"),
    ("Medusa", re.compile(r"\bMedusa\b", re.I), "Medusa is Hanzo Commerce, not a third-party alternative"),
    ("AnyOS", re.compile(r"\bAnyOS\b", re.I), "retired runtime name; canonical name is Hanzo OS"),
    ("subnet", re.compile(r"\bsubnet\b", re.I), "forbidden chain vocabulary; canonical term is chain"),
    ("AGPL", re.compile(r"\bAGPL(?:-[0-9.]+)?\b", re.I), "AGPL foundations are disallowed in the catalog (HIP-1418 §3)"),
    ("GPL", re.compile(r"\bGPL(?:-[0-9.]+)?\b", re.I), "GPL foundations are disallowed in the catalog (HIP-1418 §3)"),
)
PRIVATE_ORG_PATTERN = re.compile(
    r"\b(?:hanzo-inc|lux-private|luxfi-private)/[A-Za-z0-9_.-]+"
)


def find_forbidden_catalog_terms(
    value: Any,
    *,
    allow_private_org: bool = False,
    path: str = "",
) -> list[tuple[str, str, str]]:
    """Scan a catalog or public projection object for retired/forbidden terms or private-org leaks."""
    hits: list[tuple[str, str, str]] = []
    if isinstance(value, dict):
        for key, item in value.items():
            child = f"{path}.{key}" if path else str(key)
            hits.extend(
                find_forbidden_catalog_terms(
                    item, allow_private_org=allow_private_org, path=child
                )
            )
    elif isinstance(value, list):
        for idx, item in enumerate(value):
            child = f"{path}[{idx}]"
            hits.extend(
                find_forbidden_catalog_terms(
                    item, allow_private_org=allow_private_org, path=child
                )
            )
    elif isinstance(value, str):
        for label, pattern, reason in FORBIDDEN_CATALOG_PATTERNS:
            if pattern.search(value):
                hits.append((path or "<root>", label, reason))
        if not allow_private_org:
            match = PRIVATE_ORG_PATTERN.search(value)
            if match:
                hits.append(
                    (
                        path or "<root>",
                        match.group(0),
                        "private-org repository reference must not leak into public projections (PL002)",
                    )
                )
    return hits


EXPECTED_RULES = {
    "tasks": "Tasks is the sole durable execution plane.",
    "flow": "Flow owns workflow composition and automation.",
    "bot": "Bot is the application; agents are runtime primitives.",
    "library": "Library replaces Assets.",
    "crm": "CRM incorporates Sales and Fundraise.",
    "commerce": "Commerce includes ecommerce, POS and billing.",
    "hr": "HR incorporates recruitment.",
    "esign": "eSign replaces Sign while preserving compatibility.",
}
EXPECTED_ALIASES = {
    "agents": {"canonical_id": "bot", "disposition": "runtime-primitive"},
    "jobs": {"canonical_id": "tasks", "disposition": "execution-plane"},
    "auto": {"canonical_id": "flow", "disposition": "workflow"},
    "assets": {"canonical_id": "library", "disposition": "rename"},
    "scheduler": {"canonical_id": "flow", "disposition": "scheduled-workflow"},
    "pos": {"canonical_id": "commerce", "disposition": "capability"},
    "ecommerce": {"canonical_id": "commerce", "disposition": "capability"},
    "billing": {"canonical_id": "commerce", "disposition": "capability"},
    "campaigns": {"canonical_id": "marketing", "disposition": "product-consolidation"},
    "recruit": {"canonical_id": "hr", "disposition": "product-consolidation"},
    "sales": {"canonical_id": "crm", "disposition": "product-consolidation"},
    "fundraise": {"canonical_id": "crm", "disposition": "product-consolidation"},
    "sign": {"canonical_id": "esign", "disposition": "rename"},
}
EXPECTED_ADDITIONAL_IDS = {"library", "esign"}
# Legacy IDs whose catalog entries were retired but whose alias entries are
# kept so the compatibility mapping still resolves: "sign" was retired
# 2026-11-30 when catalog #78 Hanzo Sign was removed (AGPL quarantine;
# replacement hanzoai/opensign). HIP-1418 §1.1 still promises the
# "eSign replaces Sign" compatibility mapping, so the alias stays and
# canonical_app_ids() exempts retired aliases the same way it exempts
# "ecommerce" (a capability alias, never a catalog app).
RETIRED_ALIASES = {"sign"}
EXPECTED_COMPATIBILITY = (
    "Legacy catalog IDs and routes remain valid until a separately reviewed catalog migration. "
    "New ecosystem mappings MUST use canonical IDs."
)
LICENSE_FILE_EVIDENCE = {
    "gotify/server": {
        "path": "LICENSE",
        "sha256": "82b75f7d50d903a2071a69a37591fe034d064cf419ddf67112bd583ae6d9602c",
    },
    "buildship-ai/rowy": {
        "path": "LICENSE",
        "sha256": "1927cecd1ac1146ebabf8704150a67307ec30aa6847b314521470e155a165330",
    },
    "pytorch/pytorch": {
        "path": "LICENSE",
        "sha256": "bd018feef8825e88181c84eb7e3aa4eafb8f08a20d9fd6ef948569610c4a3e43",
    },
    "sympy/sympy": {
        "path": "LICENSE",
        "sha256": "7dd70629ccb62e03d679f6be35822c37bd34840ee841554a87d54b5af51443b5",
    },
    "maplibre/maplibre-gl-js": {
        "path": "LICENSE.txt",
        "sha256": "ee5fc05a0677eaf69601d2c7db0d9ecd6cc27c3abc1d0733bc9ed34707cf8ef2",
    },
    "chatwoot/chatwoot": {
        "path": "LICENSE",
        "sha256": "602d38a808315f221a5e72e2e90e40cb9300f09aa4b317a6a8f1a0c7a3d2175d",
    },
    "medusajs/medusa": {
        "path": "LICENSE",
        "sha256": "cf67cc556c17e0b00dc0c74a3d71db8dec9aae98af747a2503803a640fba9bb5",
    },
    "strapi/strapi": {
        "path": "LICENSE",
        "sha256": "b651f49834c5726917e473ceab038d25e1115041374b615ff5d1688e7403d36d",
    },
}


def ownership(catalog: dict[str, Any]) -> dict[str, Any]:
    value = catalog.get("ownership")
    assert isinstance(value, dict), "app-catalog.json: missing ownership contract"
    assert value.get("schema_version") == "1.0.0", "unsupported ownership schema"
    assert value.get("status") == "canonical-mapping-overlay", (
        "unexpected ownership status"
    )
    assert value.get("rules") == EXPECTED_RULES, "application ownership rules changed"
    assert value.get("aliases") == EXPECTED_ALIASES, "application alias map changed"
    additional = value.get("additional_canonical_ids")
    assert isinstance(additional, list) and len(additional) == len(set(additional)), (
        "additional_canonical_ids must be a unique list"
    )
    assert set(additional) == EXPECTED_ADDITIONAL_IDS, (
        "canonical application ID set changed"
    )
    assert value.get("compatibility") == EXPECTED_COMPATIBILITY, (
        "application compatibility contract changed"
    )
    return value


def canonical_app_ids(catalog: dict[str, Any]) -> set[str]:
    contract = ownership(catalog)
    current = {app["id"] for app in catalog["apps"]}
    aliases = contract["aliases"]
    additional = set(contract["additional_canonical_ids"])
    valid = (current - set(aliases)) | additional
    for legacy, rule in aliases.items():
        assert (
            legacy in current or legacy == "ecommerce" or legacy in RETIRED_ALIASES
        ), f"unknown legacy app ID: {legacy}"
        assert rule["canonical_id"] in valid, (
            f"alias {legacy} targets unknown app ID: {rule['canonical_id']}"
        )
    return valid


def canonical_apps(values: Iterable[str], catalog: dict[str, Any]) -> list[str]:
    aliases = ownership(catalog)["aliases"]
    valid = canonical_app_ids(catalog)
    result: list[str] = []
    for value in values:
        assert isinstance(value, str), f"application ID must be a string: {value!r}"
        seen: set[str] = set()
        current = value
        while current in aliases:
            assert current not in seen, f"application alias cycle at {current}"
            seen.add(current)
            current = aliases[current]["canonical_id"]
        assert current in valid, f"unknown canonical application ID: {current}"
        if current not in result:
            result.append(current)
    return result
