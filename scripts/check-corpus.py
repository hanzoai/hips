"""Check the canonical count, stable operator deep links and published Gen evidence."""

import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
hips = root / "HIPs"
canonical = list(hips.glob("hip-*.md"))
profiles = list((hips / "operator").glob("hip-*.md"))
ids = {int(p.name[4:8]) for p in profiles}
if len(canonical) != 369:
    sys.exit(f"Expected 369 canonical HIPs, got {len(canonical)}")
if ids != set(range(401, 415)) | {418, 419} or len(profiles) != len(ids):
    sys.exit("Missing or duplicate operator profile")
owner = (hips / "hip-0400-service-crd.md").read_text()
for p in profiles:
    if f"./operator/{p.name}" not in owner or (hips / p.name).exists():
        sys.exit(f"Missing link or duplicate canonical entry for {p}")
    if any(c.name[4:8] == p.name[4:8] for c in canonical):
        sys.exit(f"Reserved ID reused for {p}")

receipt = json.loads((root / "docs/public/recursive-si-v1.json").read_text())
if (
    receipt["liveModelEvaluated"] is not False
    or receipt["weightUpdates"] != 0
    or receipt["rawWriteBlocked"] is not True
    or receipt["otherProject"] != 0
    or [receipt["cold"], *[r["passed"] for r in receipt["rounds"]]] != [0, 3, 6]
):
    sys.exit("Reconcile HIP-1491 with its offline evidence")

if "--site" in sys.argv:
    out = root / "docs/out"
    index = json.loads((out / "search-index.json").read_text())
    slugs = {row["id"] for row in index}
    for p in canonical + profiles:
        if p.stem not in slugs or not (out / "docs" / p.stem / "index.html").is_file():
            sys.exit(f"Missing search entry or exported URL for {p}")
print("369 canonical proposals, 16 reserved profiles, Gen offline evidence checked")
