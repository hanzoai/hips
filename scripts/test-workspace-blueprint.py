#!/usr/bin/env python3
"""HIP-1471 conformance: every fixture gives the answer it records.

    python3 scripts/test-workspace-blueprint.py

The fixtures in schemas/workspace-blueprint/v1/fixtures are the cross-runtime
contract. Another runtime proves conformance by passing the same files:

  valid/*.json             validate with no errors
  invalid/<CODE>-*.json    validate, from the raw text, with an error of CODE among its errors
  digest-vectors.json      canonical bytes, digests and apply keys equal, byte for byte
  policy/*.json            effective policy equals "expect", or fails with "expect_error"
  merge/*.json             the three-way merge equals "expect"
  plan/*.json              the plan equals "expect" and its digest "planDigest", or fails with "expect_error"
  migrate/*.json           migrated records equal "expect"
  export/<name>/           the unpacked archive matches its manifest
  ../secret-shapes.json    every vector matches or not as recorded

It also fails when an error code has no fixture that produces it, so a rule
cannot be added without its proof.
"""

from __future__ import annotations

import glob
import json
import os
import random
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import workspace_blueprint as wb  # noqa: E402

F = os.path.join(wb.SCHEMA_DIR, "fixtures")
failures: list[str] = []
covered: set[str] = set()


def load(path: str):
    return wb.load_json(path)


def check(ok: bool, what: str) -> None:
    if not ok:
        failures.append(what)


def shuffled(v, rng):
    if isinstance(v, dict):
        items = list(v.items())
        rng.shuffle(items)
        return {k: shuffled(x, rng) for k, x in items}
    if isinstance(v, list):
        return [shuffled(x, rng) for x in v]
    return v


def rel(p: str) -> str:
    return os.path.relpath(p, F)


def expect_failure(path: str, d: dict, fn) -> None:
    try:
        got = fn()
    except wb.Failed as f:
        codes = {e.code for e in f.errors}
        check(d.get("expect_error") in codes, f"{rel(path)}: expected {d.get('expect_error')}, got {sorted(codes)}")
        covered.update(codes & {d.get("expect_error")})
        return None
    check("expect" in d, f"{rel(path)}: expected {d.get('expect_error')}, got a result")
    return got


valid = sorted(glob.glob(os.path.join(F, "valid", "*.json")))
check(len(valid) >= 2, "fewer than two valid fixtures")
for p in valid:
    doc = load(p)
    errs = wb.validate(doc)
    check(not errs, f"{rel(p)}: expected valid, got {[str(e) for e in errs]}")
    rng = random.Random(1471)  # member order and whitespace never change the digest
    for _ in range(5):
        check(wb.digest(shuffled(doc, rng)) == wb.digest(doc), f"{rel(p)}: digest depends on member order")

invalid = sorted(glob.glob(os.path.join(F, "invalid", "*.json")))
for p in invalid:
    code = os.path.basename(p).split("-", 1)[0]
    check(code in wb.CODES, f"{rel(p)}: {code} is not an error code")
    with open(p, encoding="utf-8") as fh:
        got = {e.code for e in wb.validate_text(fh.read())}
    check(code in got, f"{rel(p)}: expected {code}, got {sorted(got) or 'valid'}")
    covered.add(code)

vec = load(os.path.join(F, "digest-vectors.json"))
for v in vec["vectors"]:
    doc = json.loads(v["input"]) if "input" in v else load(os.path.join(F, v["file"]))
    if "canonical" in v:
        check(wb.canonical(doc).decode("utf-8") == v["canonical"], f"digest-vectors {v['name']}: canonical differs")
    check(wb.digest(doc) == v["digest"], f"digest-vectors {v['name']}: digest differs")
for p in valid:
    check(any(v.get("file") == rel(p) for v in vec["vectors"]), f"{rel(p)} has no digest vector")
for k in vec["applyKeys"]:
    check(wb.apply_key(k["workspace"], k["plan"], k["attempt"]) == k["key"], f"apply key attempt {k['attempt']} differs")
check(len({k["key"] for k in vec["applyKeys"]}) == len(vec["applyKeys"]), "two attempts share an apply key")
for k in vec["rollbackKeys"]:
    check(wb.rollback_key(k["workspace"], k["revision"], k["base"], k["attempt"]) == k["key"], f"rollback key attempt {k['attempt']} differs")
for x in vec["externalIds"]:
    check(wb.external_id(x["workspace"], x["resource"]) == x["id"], f"external id for {x['resource']} differs")
    check(x["id"].split(":", 2)[2] == x["resource"], f"external id {x['id']} does not split at its first two colons")

shapes = load(os.path.join(wb.SCHEMA_DIR, "secret-shapes.json"))
for v in shapes["vectors"]:
    text = "".join(v["parts"])
    check(wb.looks_secret(text) == v["match"], f"secret-shapes: {text!r} should match={v['match']}")
    if v["match"]:
        check(all(not wb.looks_secret(p) for p in v["parts"]), f"secret-shapes: a part of {text!r} is itself credential-shaped")
for s in shapes["patterns"]:
    check(r"\b" not in s["pattern"], f"secret-shapes {s['name']}: \\b differs between runtimes")

for p in sorted(glob.glob(os.path.join(F, "policy", "*.json"))):
    d = load(p)
    got = expect_failure(p, d, lambda: wb.effective_policy(d["layers"]))
    if got is not None:
        check(got == d["expect"], f"{rel(p)}: effective policy differs: {json.dumps(got)}")

for p in sorted(glob.glob(os.path.join(F, "merge", "*.json"))):
    d = load(p)
    for side in ("base", "local", "target"):
        errs = wb.validate(d[side])
        check(not errs, f"{rel(p)}: {side} is not a valid blueprint: {[str(e) for e in errs]}")
    got = wb.merge(wb.resources(d["base"]), wb.resources(d["local"]), wb.resources(d["target"]))
    check(got == d["expect"], f"{rel(p)}: merge differs")
    if d["local"] == d["base"]:  # an unedited workspace upgrades to exactly the target
        check(got["result"] == wb.resources(d["target"]) and not got["conflicts"],
              f"{rel(p)}: an unedited workspace must upgrade to exactly the target")
    res, _ = wb.document(got["result"], d["target"])
    check(wb.resources(res) == got["result"], f"{rel(p)}: document() is not the inverse of resources()")

plans = sorted(glob.glob(os.path.join(F, "plan", "*.json")))
check(len(plans) >= 6, "fewer than six plan fixtures")
for p in plans:
    d = load(p)
    got = expect_failure(p, d, lambda: wb.plan(d["input"]))
    if got is not None:
        check(got == d["expect"], f"{rel(p)}: plan differs")
        check(wb.digest(got) == d["planDigest"], f"{rel(p)}: plan digest differs")
        check(not wb.schema_errors("plan", got), f"{rel(p)}: plan does not match plan.schema.json")
        check(wb.digest(got["document"]["value"]) == got["document"]["digest"], f"{rel(p)}: document digest differs from its value")
        if got["applicable"]:
            check(not wb.validate(got["document"]["value"]), f"{rel(p)}: an applicable plan carries an invalid document")
        check(got["applicable"] == (not got["conflicts"]), f"{rel(p)}: applicable must be exactly 'no conflicts'")
        check(not re.search(r"hunter2|1//0|sk-[A-Za-z0-9]{20}", json.dumps(got)), f"{rel(p)}: a plan carries a secret")

for p in sorted(glob.glob(os.path.join(F, "migrate", "*.json"))):
    d = load(p)
    got = wb.migrate(d["records"], d["migrations"], d["type"], d["from"], d["to"])
    check(got == d["expect"], f"{rel(p)}: migrated records differ")

exports = sorted(glob.glob(os.path.join(F, "export", "*", "manifest.json")))
check(bool(exports), "no export fixture")
for m in exports:
    root = os.path.dirname(m)
    errs = wb.verify_export(root)
    check(not errs, f"{rel(root)}: {[str(e) for e in errs]}")
    with tempfile.TemporaryDirectory() as tmp:  # the same files as a real POSIX tar archive
        import tarfile
        tar_path = os.path.join(tmp, "export.tar")
        with tarfile.open(tar_path, "w", format=tarfile.USTAR_FORMAT) as tar:
            for name in sorted(os.listdir(root)):
                tar.add(os.path.join(root, name), arcname=name)
        errs = wb.verify_export(tar_path)
        check(not errs, f"{rel(root)} as a tar archive: {[str(e) for e in errs]}")
        evil = os.path.join(tmp, "evil.tar")
        with tarfile.open(evil, "w", format=tarfile.USTAR_FORMAT) as tar:
            tar.add(os.path.join(root, "manifest.json"), arcname="../manifest.json")
        got = {e.code for e in wb.verify_export(evil)}
        check("EXP001" in got, f"{rel(root)}: a tar member outside the archive root was not refused")
    # The same archive with one record changed must fail EXP001.
    with tempfile.TemporaryDirectory() as tmp:
        copy = os.path.join(tmp, "x")
        shutil.copytree(root, copy)
        rec = os.path.join(copy, load(m)["records"][0]["path"])
        with open(rec, "a", encoding="utf-8") as fh:
            fh.write('{"date": "2026-11-30", "summary": "tampered"}\n')
        got = {e.code for e in wb.verify_export(copy)}
        check("EXP001" in got, f"{rel(root)}: a tampered record file was not caught")
        covered.update(got & {"EXP001"})

for code in wb.CODES:
    check(code in covered, f"{code} has no fixture that produces it")

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print(f"HIP-1471 conformance: {len(valid)} valid, {len(invalid)} invalid, {len(vec['vectors'])} digest vectors, "
      f"{len(shapes['vectors'])} secret-shape vectors, {len(plans)} plans, {len(exports)} export; every error code covered")
