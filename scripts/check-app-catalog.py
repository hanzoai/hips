#!/usr/bin/env python3
"""Validate the initial Hanzo AI application catalog and release claims."""
import json
from collections import Counter
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
doc = json.loads((root / "app-catalog.json").read_text())
apps = doc["apps"]
assert doc["initial_count"] == len(apps) == 99, "initial catalog must contain 99 apps"
assert [a["number"] for a in apps] == list(range(1, 100)), "nonsequential numbering"
assert len({a["id"] for a in apps}) == len({a["hip"] for a in apps}) == 99, "duplicate app ID or HIP"
assert sorted(Counter(a["suite"] for a in apps).values()) == [9] * 11, "suite count"
for app in apps:
    assert re.fullmatch(r"[a-z0-9-]+", app["id"]), app
    assert re.fullmatch(r"HIP-\d{4}", app["hip"]), app
    assert len(list((root / "HIPs").glob("hip-" + app["hip"][4:] + "-*.md"))) == 1, app
    assert app["source"] and app["license"], app
    assert app["status"] in {"unverified", "planned", "preview", "beta", "available"}, app
    if app["status"] in {"preview", "beta", "available"}:
        receipt = app.get("release_receipt")
        assert isinstance(receipt, dict), f"missing release receipt: {app['id']}"
        for key in ("source_commit", "artifact_digest", "targets", "test_results", "license_review", "documentation", "launch_target"):
            assert receipt.get(key), f"missing {key}: {app['id']}"
        assert re.fullmatch(r"sha256:[a-f0-9]{64}", receipt["artifact_digest"]), app
assert doc["brand"] == "Hanzo AI"
print("99 unique application IDs, HIPs and source mappings verified; release receipt structure checked.")
