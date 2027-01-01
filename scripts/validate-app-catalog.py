#!/usr/bin/env python3
"""Validate app-catalog.json as the ONE registry contract.

HIP-1418 section 5 makes catalog CI reject non-97 counts, duplicate IDs or
canonical HIP assignments, missing HIP links, and availability without receipts.
This is that gate. It reads the catalog and fails closed on a broken contract;
license and lifecycle questions it cannot answer are reported as findings, not
silently passed as green.

    python3 scripts/validate-app-catalog.py                 # repo root catalog
    python3 scripts/validate-app-catalog.py --catalog FILE  # another revision
    python3 scripts/validate-app-catalog.py --json          # machine-readable

Exit 0: contract holds. Exit 1: at least one ERROR. Findings are advisory and
require a human/HIP decision; the gate never promotes a finding into a claim.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from ecosystem import find_forbidden_catalog_terms, ownership

VALID_STATUS = {"live", "beta"}
ISSUE_BASE = 589
EXPECTED_COUNT = 97
# Numbers 78 (sign) and 80 (captable) retired 2026-11-30: AGPL foundations
# quarantined (hanzoai/esign-v2, hanzoai/captable-v1, private + archived);
# replacements hanzoai/opensign (MIT), hanzoai/opencap (Apache-2.0).
# Retired numbers are never reused; surviving entries keep their numbers
# (and therefore their issue URLs, derived as 588 + number).
RETIRED_NUMBERS = {78, 80}
LIVE_RECEIPT_KEYS = ("surface", "source_repo", "source_commit", "entry_point")
ADMITTED_LICENSES = {"apache-2.0", "mit", "apache-2.0 or mit", "mit or apache-2.0"}
DISALLOWED_LICENSES = ("bsd", "lgpl", "gpl", "mpl", "isc")


def validate(catalog: dict, root: Path, require_hip_files: bool = False) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    findings: list[str] = []

    if catalog.get("schema_version") != "1.2.0":
        errors.append("unsupported app-catalog schema_version")
    try:
        ownership(catalog)
    except AssertionError as exc:
        errors.append(f"invalid application ownership: {exc}")

    apps = catalog.get("apps")
    if not isinstance(apps, list):
        return ["catalog has no apps array"], findings

    initial = catalog.get("initial_count")
    if initial != EXPECTED_COUNT:
        errors.append(f"initial_count={initial!r}, expected {EXPECTED_COUNT}")
    if len(apps) != EXPECTED_COUNT:
        errors.append(f"{len(apps)} apps, expected {EXPECTED_COUNT}")

    numbers = [a.get("number") for a in apps]
    if sorted(numbers) != [n for n in range(1, 100) if n not in RETIRED_NUMBERS]:
        errors.append("app numbers are not exactly 1..99 except retired 78 and 80")
    for field in ("id", "hip"):
        dupes = [k for k, v in Counter(a.get(field) for a in apps).items() if v > 1]
        if dupes:
            errors.append(f"duplicate {field}: {', '.join(map(str, dupes))}")

    availability = catalog.get("availability") or {}
    if availability.get("live_count") != sum(a.get("status") == "live" for a in apps):
        errors.append("availability.live_count disagrees with app statuses")
    if availability.get("beta_count") != sum(a.get("status") == "beta" for a in apps):
        errors.append("availability.beta_count disagrees with app statuses")

    hip_dir = root / "HIPs"
    for a in apps:
        n, aid = a.get("number"), a.get("id")
        where = f"#{n} {aid}"

        if a.get("status") not in VALID_STATUS:
            errors.append(f"{where}: invalid status {a.get('status')!r}")
        if a.get("site_url") != f"https://hanzo.ai/{aid}":
            errors.append(f"{where}: site_url is not https://hanzo.ai/{aid}")
        if a.get("app_url") != f"https://hanzo.app/{aid}":
            errors.append(f"{where}: app_url is not https://hanzo.app/{aid}")
        if a.get("route") != f"/{aid}":
            errors.append(f"{where}: route is not /{aid}")

        issue = f"https://factory.hanzo.ai/hanzo-inc/app/issues/{ISSUE_BASE + n - 1}"
        if a.get("issue") != issue:
            errors.append(f"{where}: issue should be {issue}")

        hip = a.get("hip", "")
        match = re.fullmatch(r"HIP-(\d+)", hip)
        if not match:
            errors.append(f"{where}: missing/invalid owning HIP {hip!r}")
        elif require_hip_files and hip_dir.is_dir():
            if not any(hip_dir.glob(f"hip-{int(match.group(1)):04d}-*.md")):
                errors.append(f"{where}: owning HIP {hip} has no file in HIPs/")

        if a.get("status") == "live":
            v = a.get("verification") or {}
            missing = [k for k in LIVE_RECEIPT_KEYS if not v.get(k)]
            if missing:
                errors.append(f"{where}: live without verification ({', '.join(missing)})")
            if not a.get("live_route"):
                errors.append(f"{where}: live without live_route")
            if (a.get("beta") or {}).get("eligible"):
                errors.append(f"{where}: live app is still beta-eligible")
        else:
            beta = a.get("beta") or {}
            if beta.get("flag") != f"beta.{aid}":
                errors.append(f"{where}: beta.flag should be beta.{aid}")
            if beta.get("request_route") != "/beta":
                errors.append(f"{where}: beta.request_route should be /beta")

        license_text = a.get("license", "")
        if "AGPL" in license_text.upper():
            errors.append(f"{where}: AGPL foundation is disallowed; replace with Apache-2.0 or MIT")
        else:
            for token in (t.strip() for t in license_text.split(";")):
                low = token.lower()
                if low in ADMITTED_LICENSES:
                    continue
                if any(x in low for x in DISALLOWED_LICENSES):
                    errors.append(f"{where}: non-Apache/MIT license {token!r}")
                else:
                    findings.append(f"{where}: license token {token!r} is not Apache-2.0/MIT — qualify before availability")

    for path, token, reason in find_forbidden_catalog_terms(
        catalog, allow_private_org=True
    ):
        errors.append(f"{path}: forbidden term {token!r} ({reason})")

    ids = {a.get("id") for a in apps}
    if "cyber" not in ids:
        findings.append("Hanzo Cyber is absent from the 97; add as proposed only, after HIP-1418 review")
    if "transcribe" in ids:
        findings.append("Hanzo Transcribe still occupies #45; consolidation needs HIP-1418 review")

    return errors, findings


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalog", type=Path, default=None)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    p.add_argument("--json", action="store_true")
    p.add_argument(
        "--require-hip-files",
        action="store_true",
        help="also fail when an owning HIP number has no file in the local HIPs/ corpus",
    )
    args = p.parse_args()

    catalog_path = args.catalog or args.root / "app-catalog.json"
    try:
        catalog = json.loads(catalog_path.read_text())
    except (OSError, ValueError) as exc:
        print(f"cannot read {catalog_path}: {exc}", file=sys.stderr)
        return 1

    errors, findings = validate(catalog, args.root, args.require_hip_files)
    out = {
        "catalog": str(catalog_path),
        "contract": "ok" if not errors else "broken",
        "errors": errors,
        "findings": findings,
        "apps": len(catalog.get("apps", [])),
    }
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"{out['catalog']}: {out['contract']} ({out['apps']} apps)")
        for e in errors:
            print(f"  ERROR {e}")
        for f in findings:
            print(f"  FINDING {f}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
