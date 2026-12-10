#!/usr/bin/env python3
"""Validate HIP-0511/1145/1334/1105/1403/1333/0007 research-bound identity,
alpha admission, evidence-gated publication, and cross-runtime canonical JSON parity.
"""
from __future__ import annotations

from decimal import Decimal
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "scripts" / "test-fixtures" / "research-bound-admission.json"

ALLOWED_STAGES = {"internal", "alpha", "preview", "available", "retired"}
REQUIRED_IDENTITY_FIELDS = {
    "registry_id",
    "family",
    "revision",
    "upstream_lineage",
    "license",
    "artifact_digest",
    "capability_contract",
    "runtime_version",
    "deployment_stage",
}


def canonical_float(val: float) -> str:
    if not math.isfinite(val):
        raise ValueError("Non-finite float")
    if val == 0.0:
        return "0"
    if val.is_integer() and abs(val) < 1e21:
        return str(int(val))
    d = Decimal(repr(val))
    s = format(d, "f")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def canonical_json(val: object) -> str:
    if isinstance(val, bool) or val is None or isinstance(val, str):
        return json.dumps(val, ensure_ascii=False, separators=(",", ":"))
    if isinstance(val, int):
        return str(val)
    if isinstance(val, float):
        return canonical_float(val)
    if isinstance(val, list):
        return "[" + ",".join(canonical_json(x) for x in val) + "]"
    if isinstance(val, dict):
        items = sorted(val.items(), key=lambda kv: kv[0])
        return "{" + ",".join(
            json.dumps(k, ensure_ascii=False) + ":" + canonical_json(v)
            for k, v in items
        ) + "}"
    raise TypeError(f"Unsupported type: {type(val)}")


def evaluate_admission(req: dict, allowlist: list[str]) -> tuple[bool, str | None]:
    if req.get("profile") in {"categorical-core-v1", "native-host-v1"} and req.get("action_dispatch"):
        if not req.get("execution_authorized", False):
            return False, "simulation_only_profile"
    if req.get("source_purpose") in {"eval_only", "sealed_eval"} and req.get("target_role") in {"train", "derive"}:
        return False, "purpose_refused"
    if req.get("blends_reports_and_attempts") or req.get("omits_failed_runs"):
        return False, "blended_evidence_planes"
    if req.get("deployment_stage") in {"alpha", "preview", "available"}:
        if not req.get("signature"):
            return False, "missing_signed_manifest"
        if req.get("synthetic_smoke_only"):
            return False, "synthetic_smoke_only"
        if req.get("org_id") not in allowlist:
            return False, "org_not_allowlisted"
        if not req.get("gate_passed"):
            return False, "gate_failed"
    return True, None


def main() -> int:
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))

    # 1. Cross-runtime canonical JSON parity (Python + Node.js) against HIP-1334 §2.1 vector
    vec = data["canonical_golden_vector"]
    inp = json.loads(vec["input_raw"])
    py_canon = canonical_json(inp)
    assert py_canon == vec["expected_canonical_json"], f"Python canonical mismatch: {py_canon}"
    py_hash = "sha256:" + hashlib.sha256(py_canon.encode("utf-8")).hexdigest()
    assert py_hash == vec["expected_sha256"], f"Python sha256 mismatch: {py_hash}"

    node_script = (
        "const crypto = require('crypto');"
        "function canonNum(n) {"
        "  if (Object.is(n, -0) || n === 0) return '0';"
        "  const s = n.toString();"
        "  if (!s.includes('e') && !s.includes('E')) return s;"
        "  const [mant, expStr] = s.toLowerCase().split('e');"
        "  const exp = parseInt(expStr, 10);"
        "  const neg = mant.startsWith('-');"
        "  const digits = (neg ? mant.slice(1) : mant).replace('.', '');"
        "  const dotPos = mant.includes('.') ? mant.indexOf('.') - (neg ? 1 : 0) : digits.length;"
        "  const newDot = dotPos + exp;"
        "  let res;"
        "  if (newDot <= 0) res = '0.' + '0'.repeat(-newDot) + digits;"
        "  else if (newDot >= digits.length) res = digits + '0'.repeat(newDot - digits.length);"
        "  else res = digits.slice(0, newDot) + '.' + digits.slice(newDot);"
        "  return (neg ? '-' : '') + res;"
        "}"
        "function canon(v) {"
        "  if (v === null || typeof v === 'boolean' || typeof v === 'string') return JSON.stringify(v);"
        "  if (typeof v === 'number') return canonNum(v);"
        "  if (Array.isArray(v)) return '[' + v.map(canon).join(',') + ']';"
        "  return '{' + Object.keys(v).sort().map(k => JSON.stringify(k) + ':' + canon(v[k])).join(',') + '}';"
        "}"
        f"const inp = JSON.parse({json.dumps(vec['input_raw'])});"
        "const s = canon(inp);"
        "const h = 'sha256:' + crypto.createHash('sha256').update(s, 'utf8').digest('hex');"
        "console.log(JSON.stringify({s, h}));"
    )
    node_out = subprocess.check_output(["node", "-e", node_script], text=True).strip()
    node_res = json.loads(node_out)
    assert node_res["s"] == vec["expected_canonical_json"], f"Node canonical mismatch: {node_res}"
    assert node_res["h"] == vec["expected_sha256"], f"Node sha256 mismatch: {node_res}"

    # 2. Valid admission & ZIPs receipt
    valid = data["valid_admission"]
    ident = valid["model_identity"]
    missing = REQUIRED_IDENTITY_FIELDS - set(ident.keys())
    assert not missing, f"Missing identity fields: {missing}"
    assert ident["deployment_stage"] in ALLOWED_STAGES
    manifest = valid["release_manifest"]
    ok, err = evaluate_admission(
        {
            "deployment_stage": ident["deployment_stage"],
            "org_id": manifest["org_allowlist"][0],
            "synthetic_smoke_only": valid["evaluation"]["synthetic_smoke_only"],
            "gate_passed": valid["evaluation"]["gate_passed"],
            "signature": manifest["signature"],
        },
        manifest["org_allowlist"],
    )
    assert ok and err is None, f"Valid admission unexpectedly rejected: {err}"
    receipt = valid["zips_receipt"]
    assert receipt["chain_anchor"]["proves_accuracy"] is False

    # 3. Negative / rejection fixtures
    for case in data["rejected_cases"]:
        ok, err = evaluate_admission(case["request"], manifest["org_allowlist"])
        assert not ok, f"Case {case['name']} should have been rejected"
        assert err == case["expected_error"], (
            f"Case {case['name']}: expected {case['expected_error']}, got {err}"
        )

    print(
        f"PASS: canonical parity (Python + Node = {py_hash}), "
        f"valid admission, and {len(data['rejected_cases'])} rejection fixtures verified."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
