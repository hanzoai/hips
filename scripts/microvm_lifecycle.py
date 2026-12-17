#!/usr/bin/env python3
"""HIP-1146 R9 offline Linux/KVM lifecycle receipt check.

Run python3 scripts/microvm_lifecycle.py receipts.jsonl --entry entry.json.
Supply an independently reviewed class and role entry, never one derived
from the samples. See test-microvm-lifecycle.py for synthetic examples.
Use distinct redacted owner IDs, unique sample IDs and monotonic host timestamps in ns.
Number each enabled operation 1..110, including warm-ups 1..10. Pause and
resume share a guest. Time a local snapshot separately from a full suspend.
With S3, both restores use the same published cut on the original host.
Otherwise local restore uses the local snapshot. Tear down each restored
guest independently outside the timers. The Disk role uses one fenced Disk.

Only consistency is checked. Retain raw confinement traces, VMM binary
evidence and Quasar certificates for independent verification. Checking a
candidate entry grants no authorization. This tool neither runs VMs nor
authenticates claims, measures idle density or tests storage throughput.
"""
import argparse
import datetime
import json
import re
from collections import defaultdict

OPTIONAL = {"pause": ("pause", "resume"), "snapshot": ("snapshot", "local_restore"),
            "s3": ("suspend", "s3_restore")}
PINS = ("shim_sha256", "config_sha256", "vmm_sha256")
WARMUPS, SAMPLES = 10, 100


def check(condition, message):
    if not condition:
        raise ValueError(message)


def unique_keys(pairs):
    result = dict(pairs)
    check(len(result) == len(pairs), "duplicate JSON field")
    return result


def positive(value):
    return type(value) is int and 0 < value < 2**64 - 1


def label(value):
    return isinstance(value, str) and value.strip() != ""


def digest(value, size=64):
    return isinstance(value, str) and re.fullmatch(f"[0-9a-f]{{{size}}}", value)


def operations(entry):
    check(isinstance(entry, dict), "expected an entry object")
    for key in ("class", "handler", "vmm"):
        check(label(entry[key]) and entry[key].strip().lower() != "runc", key)
    check(entry["role"] in ("scratch", "disk") and positive(entry["preference"]), "role/preference")
    check(all(digest(entry[k]) for k in PINS), "expected digests")
    profiles = entry["profiles"]
    check(isinstance(profiles, list) and all(p in OPTIONAL for p in profiles)
          and len(set(profiles)) == len(profiles), "unknown or repeated profile")
    check("s3" not in profiles or "snapshot" in profiles, "S3 requires snapshot")
    return ("cold_start", "warm_start", "stop") + tuple(
        op for p in OPTIONAL if p in profiles for op in OPTIONAL[p])


def validate_conformance(proof, enabled):
    check(digest(proof["trace_sha256"]), "conformance trace")
    for key in ("policy_passed", "memory_isolated", "host_devices_denied",
                "concurrent", "vsock_ab_denied", "vsock_ba_denied",
                "agent_ab_denied", "agent_ba_denied", "cid_reuse_safe"):
        check(proof[key] is True, key)
    pods = proof["pods"]
    check(isinstance(pods, list) and len(pods) == 2, "concurrent pod pair")
    for pod in pods:
        guests = pod["guest_ids"]
        check(label(pod["pod_id"]) and label(pod["owner_id"])
              and isinstance(guests, list) and len(guests) == 1
              and label(guests[0]), "one guest per pod")
    check(pods[0]["pod_id"] != pods[1]["pod_id"]
          and pods[0]["guest_ids"] != pods[1]["guest_ids"], "distinct pods and guests")
    check(pods[0]["owner_id"] != pods[1]["owner_id"], "distinct owners")
    required = [op for pair in OPTIONAL.values() for op in pair if op not in enabled]
    refused = proof["refused_ops"]
    check(isinstance(refused, list) and sorted(refused) == sorted(required), "refused operations")


def validate_cohort(c, entry, enabled):
    for key in ("run_id", "machine", "cpu", "storage", "host_os", "host_kernel",
                "guest_kernel", "vmm_version", "command"):
        check(label(c[key]), key)
    check(c["arch"] in ("x86_64", "arm64") and c["platform"] == "linux-kvm", "platform")
    check(positive(c["cores"]) and positive(c["host_mib"]), "host shape")
    check(c["clock"] == "monotonic", "clock")
    check(all(c[k] == entry[k] for k in ("class", "platform", "arch", "role", "preference"))
          and positive(c["preference"]) and c["disk_lease"] is (entry["role"] == "disk"),
          "entry mismatch")
    validate_conformance(c["conformance"], enabled)
    check(all(positive(x) for x in c["shape"].values()) and c["shape"] == {"vcpus": 2, "memory_mib": 1024, "disk_gib": 8}, "guest shape")
    check(digest(c["root_sha384"], 96) and digest(c["workload_sha256"]), "guest digests")
    check(digest(c["harness_commit"], 40) or digest(c["harness_commit"]), "commit")
    datetime.date.fromisoformat(c["date"])


def validate_event(r, entry, snapshots, paused, last_round):
    op, i, start, end = r["op"], r["iteration"], r["start_ns"], r["end_ns"]
    check(r["ok"] is True and positive(start) and positive(end) and start < end, "failed or invalid timing")
    check(r["handler"] == entry["handler"] and r["observed_vmm"] == entry["vmm"]
          and all(r[k] == entry[k] for k in PINS), "handler/VMM pins")
    check(label(r["guest_id"]), "guest_id")
    disk = entry["role"] == "disk"
    if not disk:
        check(not {"round", "fsync_ack_ns", "detached_ns", "attached_ns"}.intersection(r), "unexpected Disk")
    if op in ("cold_start", "warm_start", "resume", "local_restore", "s3_restore"):
        check(r["finish"] == "echo_ok_first_byte", "first command")
    if op in ("cold_start", "warm_start"):
        check(r["page_cache"] == op.split("_")[0], "page cache")
    elif op == "pause":
        check(r["finish"] == "vcpus_stopped", "pause")
        paused[i] = (r["guest_id"], end)
    elif op == "resume":
        guest, frozen = paused.pop(i)
        check(guest == r["guest_id"] and frozen <= start and r["memory_preserved"] is True, "resume")
    elif op == "stop":
        check(r["finish"] == "resources_reclaimed", "stop")
    elif op in ("snapshot", "suspend"):
        check(digest(r["manifest_sha256"]) and r["sealed"] is True
              and r["workload_complete"] is True, "snapshot")
        if op == "suspend":
            check(r["finish"] == "resources_reclaimed", "suspend")
            published = r["published_ns"]
            check(positive(published) and start < published <= end, "publication")
            check(digest(r["quasar_certificate_sha256"]) and r["quorum_committed"] is True, "quorum")
        else:
            check(r["finish"] == "snapshot_sealed", "local snapshot")
        if op == "suspend" or "s3" not in entry["profiles"]:
            snapshots[i] = (r["manifest_sha256"], end)
    else:
        manifest, released = snapshots[i]
        check(manifest == r["manifest_sha256"] and released <= start and r["authenticated"] is True,
              "mismatched or unauthenticated snapshot")
        fetched = r["fetched_bytes"]
        if op == "s3_restore":
            check(r["source"] == "native_s3" and r["cache"] == "empty" and positive(fetched), "S3 evidence")
        else:
            check(r["source"] == "local" and r["cache"] == "hit" and type(fetched) is int and fetched == 0,
                  "local evidence")
        if disk:
            attach, run = r["attached_ns"], r["vcpus_resumed_ns"]
            check(positive(attach) and positive(run) and start <= attach < run <= end, "attach before resume")
    if disk and op in ("stop", "snapshot", "suspend"):
        ack, detach = r["fsync_ack_ns"], r["detached_ns"]
        barrier = r["published_ns"] if op == "suspend" else end
        check(positive(ack) and positive(detach) and start <= ack < detach < barrier, "fsync/detach")
    if disk and op in ("stop", "snapshot", "suspend", "local_restore", "s3_restore"):
        check(positive(r["round"]) and r["round"] > last_round, "stale Disk Round")
        return r["round"]
    return last_round


def summarize(lines, entry):
    try:
        enabled = operations(entry)
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"invalid entry ({exc})") from exc
    seen, snapshots, paused = set(), {}, {}
    timings = defaultdict(list)
    cohort, last_round, previous_end = None, 0, 0
    for number, line in enumerate(lines, 1):
        try:
            r = json.loads(line, object_pairs_hook=unique_keys)
            check(isinstance(r, dict), "expected a JSON object")
            check(isinstance(r.get("cohort"), dict), "expected a cohort object")
            if cohort is None:
                cohort = r["cohort"]
                validate_cohort(cohort, entry, enabled)
                identity = json.dumps(cohort, sort_keys=True, allow_nan=False)
            check(json.dumps(r["cohort"], sort_keys=True, allow_nan=False) == identity, "mixed cohort")
            op, i = r["op"], r["iteration"]
            check(op in enabled and positive(i) and i == len(timings[op]) + 1 and i <= WARMUPS + SAMPLES,
                  "unexpected operation or iteration")
            check(label(r["sample_id"]) and r["sample_id"] not in seen, "duplicate or missing ID")
            seen.add(r["sample_id"])
            last_round = validate_event(r, entry, snapshots, paused, last_round)
            check(r["start_ns"] >= previous_end, "overlapping or reordered samples")
            previous_end = r["end_ns"]
            timings[op].append(previous_end - r["start_ns"])
        except (KeyError, TypeError, ValueError, AttributeError, OverflowError) as exc:
            raise ValueError(f"line {number}, invalid or missing evidence ({exc})") from exc
    metrics = {}
    for op in enabled:
        check(len(timings[op]) == WARMUPS + SAMPLES, f"incomplete {op}")
        ns = sorted(timings[op][WARMUPS:])
        metrics[op] = {f"p{p}": ns[(len(ns) * p + 99) // 100 - 1] / 1e6 for p in (50, 95, 99)}
    return {"entry": entry, "cohort": cohort, "warmups": WARMUPS, "samples": SAMPLES,
            "nearest_rank_ms": metrics}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipts", type=argparse.FileType("r", encoding="utf-8"))
    parser.add_argument("--entry", required=True, type=argparse.FileType("r", encoding="utf-8"))
    args = parser.parse_args()
    try:
        entry = json.load(args.entry, object_pairs_hook=unique_keys)
        print(json.dumps(summarize(args.receipts, entry), indent=2))
    except (ValueError, OSError) as error:
        parser.error(str(error))
