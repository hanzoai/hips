#!/usr/bin/env python3
"""Project canonical application aliases and terminology migrations."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
APP_CATALOG = ROOT / "app-catalog.json"
OUTPUT = ROOT / "migration-catalog.json"


def build(root: Path = ROOT) -> dict:
    raw = (root / "app-catalog.json").read_bytes()
    catalog = json.loads(raw)
    current_ids = {app["id"] for app in catalog["apps"]}
    records = []
    for legacy, rule in catalog["ownership"]["aliases"].items():
        canonical = rule["canonical_id"]
        records.append(
            {
                "id": f"app-{legacy}-{canonical}",
                "kind": "application-ownership",
                "legacy": legacy,
                "canonical": canonical,
                "disposition": rule["disposition"],
                "status": "compatibility-alias",
                "routes": (
                    {
                        "legacy": f"/{legacy}",
                        "canonical": f"/{canonical}",
                        "policy": "legacy-route-remains-valid",
                    }
                    if legacy in current_ids
                    else None
                ),
                "source": "app-catalog.json.ownership",
            }
        )
    records.extend(
        [
            {
                "id": "term-personal-os",
                "kind": "terminology",
                "legacy": "Personal OS",
                "canonical": "PersonalOS",
                "disposition": "terminology",
                "status": "canonical-term",
                "routes": None,
                "source": "HIP-0000",
            },
            {
                "id": "term-business-os",
                "kind": "terminology",
                "legacy": "Business OS",
                "canonical": "BusinessOS",
                "disposition": "terminology",
                "status": "canonical-term",
                "routes": None,
                "source": "HIP-0000",
            },
        ]
    )
    return {
        "schema_version": "1.0.0",
        "source": {
            "path": "app-catalog.json",
            "digest": f"sha256:{hashlib.sha256(raw).hexdigest()}",
        },
        "policy": "Compatibility aliases preserve existing IDs and routes. They are not evidence of a completed catalog migration.",
        "records": records,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = json.dumps(build(args.root), indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if (
            not args.output.exists()
            or args.output.read_text(encoding="utf-8") != output
        ):
            print(f"migration catalog drifted: {args.output}", file=sys.stderr)
            return 1
        return 0
    args.output.write_text(output, encoding="utf-8")
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
