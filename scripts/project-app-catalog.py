#!/usr/bin/env python3
"""Project app-catalog.json into the pinned registry used by every surface.

This is the ONE read model for `hanzo.ai/products/<id>`, `hanzo.app/apps`, the
Business Graph and `catalog.get`. It is derived, never hand-edited: the catalog
is the contract, this is its digest-pinned projection. A stage is claimed only
when the catalog carries the evidence for it — an issue is not a receipt, and a
beta flag is not a functioning beta.

    python3 scripts/project-app-catalog.py                    # print to stdout
    python3 scripts/project-app-catalog.py --out FILE         # write projection
    python3 scripts/project-app-catalog.py --check FILE       # fail on drift

Exit 0 on success; exit 1 on drift or a broken contract.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(app: dict) -> str:
    """Highest lifecycle stage the catalog can actually substantiate."""
    if not (app.get("hip") and app.get("issue")):
        return "unspecified"
    license_text = app.get("license", "")
    tokens = {t.strip() for t in license_text.split(";")}
    if not tokens or not tokens <= {"Apache-2.0", "MIT"}:
        return "specified"
    # Adopted/Integrated require a pinned upstream revision and a resolved
    # backend target; neither is present on any catalog entry today.
    if app.get("verification") and app.get("live_route"):
        return "live"
    # A beta flag alone is not a receipt. Without a release receipt the entry
    # remains qualified, advertised as beta but never as a functioning beta.
    return "qualified"


def project(catalog_path: Path) -> dict:
    raw = catalog_path.read_bytes()
    catalog = json.loads(raw)
    apps = []
    for a in catalog.get("apps", []):
        v = a.get("verification") or {}
        present = a.get("presentation") or {}
        apps.append(
            {
                "id": a["id"],
                "number": a["number"],
                "hip": a["hip"],
                "status": a.get("status"),
                "lifecycle": stage(a),
                "tagline": present.get("tagline"),
                "icon_id": present.get("icon_id"),
                "urls": {
                    "product": f"https://hanzo.ai/products/{a['id']}",
                    "alias": a.get("site_url", f"https://hanzo.ai/{a['id']}"),
                    "app": a.get("app_url", f"https://hanzo.app/{a['id']}"),
                },
                "verification_digest": v.get("source_commit"),
            }
        )
    counts: dict[str, int] = {}
    for a in apps:
        counts[a["lifecycle"]] = counts.get(a["lifecycle"], 0) + 1
    return {
        "schema_version": "1",
        "catalog": str(catalog_path),
        "catalog_digest": hashlib.sha256(raw).hexdigest(),
        "counts": counts,
        "apps": apps,
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalog", type=Path, default=ROOT / "app-catalog.json")
    p.add_argument("--out", type=Path)
    p.add_argument("--check", type=Path)
    args = p.parse_args()

    out = json.dumps(project(args.catalog), indent=2) + "\n"
    if args.check:
        if not args.check.exists() or args.check.read_text() != out:
            print(f"registry projection drifted: {args.check}", file=sys.stderr)
            return 1
        return 0
    if args.out:
        args.out.write_text(out)
        print(f"wrote {args.out} ({len(project(args.catalog)['apps'])} apps)")
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
