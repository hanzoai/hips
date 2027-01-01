#!/usr/bin/env python3
"""Validate the initial Hanzo AI application catalog, canonical routes, and release claims."""
import json
from collections import Counter
from pathlib import Path
import re

from ecosystem import find_forbidden_catalog_terms, ownership

root = Path(__file__).resolve().parents[1]
doc = json.loads((root / "app-catalog.json").read_text())
apps = doc["apps"]

assert doc["brand"] == "Hanzo AI", "brand must be Hanzo AI"
assert doc["schema_version"] == "1.2.0", "unsupported app catalog schema"
assert doc["initial_count"] == len(apps) == 97, "initial catalog must contain 97 apps"
# Numbers 78 (sign) and 80 (captable) retired 2026-11-30 (AGPL quarantine);
# retired numbers are never reused.
assert [a["number"] for a in apps] == [n for n in range(1, 100) if n not in (78, 80)], "nonsequential numbering"
assert len({a["id"] for a in apps}) == len({a["hip"] for a in apps}) == 97, "duplicate app ID or HIP"
assert sorted(Counter(a["suite"] for a in apps).values()) == [7] + [9] * 10, "suite count"
ownership(doc)
forbidden_hits = find_forbidden_catalog_terms(doc, allow_private_org=True)
assert not forbidden_hits, f"forbidden catalog terms: {forbidden_hits[:5]}"

founders = doc.get("founders")
assert isinstance(founders, dict), "missing founders metadata"
assert founders.get("price_usd") == 99, "founders price_usd must be 99"
assert founders.get("billing") == "one-time", "founders billing must be one-time"
assert founders.get("status") in {"proposed", "active"}, f"invalid founders status: {founders.get('status')}"
beta_program = founders.get("beta_program")
assert isinstance(beta_program, dict), "missing founders.beta_program"
assert beta_program.get("initial_picks") == 3, "beta_program.initial_picks must be 3"
assert beta_program.get("daily_unlock_rate") == 1, "beta_program.daily_unlock_rate must be 1"
assert beta_program.get("controlled_admission") is True, "beta_program.controlled_admission must be true"

live_count = 0
beta_count = 0

for app in apps:
    app_id = app["id"]
    num = app["number"]
    assert re.fullmatch(r"[a-z0-9-]+", app_id), app
    assert re.fullmatch(r"HIP-\d{4}", app["hip"]), app
    assert len(list((root / "HIPs").glob("hip-" + app["hip"][4:] + "-*.md"))) == 1, app
    assert app["source"] and app["license"], app
    assert isinstance(app.get("summary"), str) and len(app["summary"].strip()) >= 12, f"missing summary: {app_id}"
    assert app.get("route") == f"/{app_id}", f"invalid route: {app_id}"
    assert app.get("site_url") == f"https://hanzo.ai/{app_id}", f"invalid site_url: {app_id}"
    assert app.get("app_url") == f"https://hanzo.app/{app_id}", f"invalid app_url: {app_id}"
    assert app.get("issue") == f"https://factory.hanzo.ai/hanzo-inc/app/issues/{588 + num}", f"invalid issue: {app_id}"
    assert app.get("tier") in {"free", "founders"}, f"invalid tier: {app_id}"
    assert app["status"] in {"live", "beta", "unverified", "planned", "preview", "available"}, app

    beta_meta = app.get("beta")
    assert isinstance(beta_meta, dict) and isinstance(beta_meta.get("eligible"), bool), f"missing beta metadata: {app_id}"

    if app["status"] == "live":
        live_count += 1
        assert beta_meta["eligible"] is False, f"live app must not be beta eligible: {app_id}"
        assert isinstance(app.get("live_route"), str) and app["live_route"], f"missing live_route: {app_id}"
        ver = app.get("verification")
        assert isinstance(ver, dict), f"missing verification receipt: {app_id}"
        for key in ("surface", "source_repo", "source_commit", "entry_point"):
            assert ver.get(key), f"missing verification.{key}: {app_id}"
        assert re.fullmatch(r"[a-f0-9]{40}", ver["source_commit"]), f"invalid commit SHA: {app_id}"
    elif app["status"] == "beta":
        beta_count += 1
        assert beta_meta["eligible"] is True, f"beta app must be beta eligible: {app_id}"
        assert beta_meta.get("flag") == f"beta.{app_id}", f"invalid beta flag: {app_id}"
        assert beta_meta.get("request_route") == "/beta", f"invalid beta request_route: {app_id}"
    elif app["status"] in {"preview", "available"}:
        receipt = app.get("release_receipt")
        assert isinstance(receipt, dict), f"missing release receipt: {app_id}"
        for key in ("source_commit", "artifact_digest", "targets", "test_results", "license_review", "documentation", "launch_target"):
            assert receipt.get(key), f"missing {key}: {app_id}"
        assert re.fullmatch(r"sha256:[a-f0-9]{64}", receipt["artifact_digest"]), app

avail = doc.get("availability")
assert isinstance(avail, dict), "availability must be a verified summary object"
assert avail.get("live_count") == live_count, f"availability.live_count mismatch: {avail.get('live_count')} != {live_count}"
assert avail.get("beta_count") == beta_count, f"availability.beta_count mismatch: {avail.get('beta_count')} != {beta_count}"
assert live_count + beta_count == 97, f"expected 97 classified apps, got {live_count} live + {beta_count} beta"

print(
    f"97 unique application IDs, HIPs, canonical routes, and issues verified "
    f"({live_count} live, {beta_count} beta); founders & beta_program schema checked."
)

# Presentation is a target, not a release receipt.
icons = set()
glyphs = set()
for app in apps:
    p = app["presentation"]
    assert p["icon_id"] == "hanzo-app-" + app["id"]
    assert p["icon_id"] not in icons and p["icon_glyph"] not in glyphs
    icons.add(p["icon_id"])
    glyphs.add(p["icon_glyph"])
    assert p["tagline"] and p["description"] and p["alternatives"]
    assert p["icon_status"] in {"proposed", "qualified"}
    assert p["comparison_status"] == "category-reference"
    assert app["runtime"]["backend_capability_candidates"]
    assert app["runtime"]["verification"] in {"unverified", "qualified"}
assert doc["directory"]["canonical_url"] == "https://hanzo.app/apps"
assert doc["contribution"]["default"] == "disabled"
print("97 unique presentation IDs and glyph directions; local backend candidates and opt-in contribution policy checked.")
