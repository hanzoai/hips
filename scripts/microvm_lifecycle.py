#!/usr/bin/env python3
"""HIP-1146 R9 offline Linux/KVM lifecycle receipt check.

Run python3 scripts/microvm_lifecycle.py receipts.jsonl. Each line is one
sample. See test-microvm-lifecycle.py for the complete synthetic wire format.
Repeat one cohort, use unique sample IDs and monotonic host timestamps in ns.
Number each operation 1..110, in order, including warm-ups 1..10. A pause
and resume share a guest. Both restore paths use the same iteration's sealed
snapshot on the original host, with independent teardown outside the timers.
Local means no remote reads. Native S3 means an empty snapshot cache and
actual fetched bytes. The Disk profile uses one fenced Disk across the run.

Only consistency is checked. Retain raw traces, VMM binary evidence and
Quasar certificates for independent verification. This tool neither runs VMs
nor authenticates claims, measures idle density or tests storage throughput.
"""
import argparse
import datetime
import json
import re
from collections import defaultdict

VMMS = {"kata-fc": "firecracker", "kata-clh": "cloud-hypervisor"}
OPS = ("cold_start", "warm_start", "pause", "resume", "suspend",
       "local_restore", "s3_restore", "stop")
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


def validate_cohort(c):
    for key in ("run_id", "machine", "cpu", "storage", "host_os", "host_kernel",
                "guest_kernel", "vmm_version", "command"):
        check(label(c[key]), key)
    check(c["arch"] in ("x86_64", "arm64") and c["platform"] == "linux-kvm", "platform")
    check(positive(c["cores"]) and positive(c["host_mib"]), "host shape")
    check(c["clock"] == "monotonic", "clock")
    check(c["class"] in VMMS and c["disk_lease"] is (c["class"] == "kata-clh"), "class")
    check(all(positive(x) for x in c["shape"].values()) and c["shape"] == {"vcpus": 2, "memory_mib": 1024, "disk_gib": 8}, "guest shape")
    check(digest(c["root_sha384"], 96) and digest(c["workload_sha256"]), "guest digests")
    check(digest(c["harness_commit"], 40) or digest(c["harness_commit"]), "commit")
    datetime.date.fromisoformat(c["date"])


def validate_event(r, c, snapshots, paused, last_round):
    op, i, start, end = r["op"], r["iteration"], r["start_ns"], r["end_ns"]
    check(r["ok"] is True and positive(start) and positive(end) and start < end, "failed or invalid timing")
    check(r["handler"] == c["class"] and r["observed_vmm"] == VMMS[c["class"]], "handler/VMM")
    check(label(r["guest_id"]), "guest_id")
    durable = c["disk_lease"]
    if not durable:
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
    elif op == "suspend":
        check(r["finish"] == "resources_reclaimed" and digest(r["manifest_sha256"]), "suspend")
        check(r["sealed"] is True and r["workload_complete"] is True, "snapshot")
        published = r["published_ns"]
        check(positive(published) and start < published <= end, "publication")
        check(digest(r["quasar_certificate_sha256"]) and r["quorum_committed"] is True, "quorum")
        if durable:
            ack, detach = r["fsync_ack_ns"], r["detached_ns"]
            check(positive(ack) and positive(detach) and start <= ack < detach < published, "fsync/detach")
        snapshots[i] = (r["manifest_sha256"], end)
    else:
        manifest, released = snapshots[i]
        check(manifest == r["manifest_sha256"] and released <= start and r["authenticated"] is True,
              "uncommitted or unauthenticated snapshot")
        fetched = r["fetched_bytes"]
        if op == "s3_restore":
            check(r["source"] == "native_s3" and r["cache"] == "empty" and positive(fetched), "S3 evidence")
        else:
            check(r["source"] == "local" and r["cache"] == "hit" and type(fetched) is int and fetched == 0,
                  "local evidence")
        if durable:
            attach, run = r["attached_ns"], r["vcpus_resumed_ns"]
            check(positive(attach) and positive(run) and start <= attach < run <= end, "attach before resume")
    if durable and op in ("suspend", "local_restore", "s3_restore"):
        check(positive(r["round"]) and r["round"] > last_round, "stale Disk Round")
        return r["round"]
    return last_round


def summarize(lines):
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
                validate_cohort(cohort)
                identity = json.dumps(cohort, sort_keys=True, allow_nan=False)
            check(json.dumps(r["cohort"], sort_keys=True, allow_nan=False) == identity, "mixed cohort")
            op, i = r["op"], r["iteration"]
            check(op in OPS and positive(i) and i == len(timings[op]) + 1 and i <= WARMUPS + SAMPLES,
                  "unexpected operation or iteration")
            check(label(r["sample_id"]) and r["sample_id"] not in seen, "duplicate or missing ID")
            seen.add(r["sample_id"])
            last_round = validate_event(r, cohort, snapshots, paused, last_round)
            check(r["start_ns"] >= previous_end, "overlapping or reordered samples")
            previous_end = r["end_ns"]
            timings[op].append(previous_end - r["start_ns"])
        except (KeyError, TypeError, ValueError, AttributeError, OverflowError) as exc:
            raise ValueError(f"line {number}, invalid or missing evidence ({exc})") from exc
    metrics = {}
    for op in OPS:
        check(len(timings[op]) == WARMUPS + SAMPLES, f"incomplete {op}")
        ns = sorted(timings[op][WARMUPS:])
        metrics[op] = {f"p{p}": ns[(len(ns) * p + 99) // 100 - 1] / 1e6 for p in (50, 95, 99)}
    return {"cohort": cohort, "warmups": WARMUPS, "samples": SAMPLES, "nearest_rank_ms": metrics}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipts", type=argparse.FileType("r", encoding="utf-8"))
    args = parser.parse_args()
    try:
        print(json.dumps(summarize(args.receipts), indent=2))
    except (ValueError, OSError) as error:
        parser.error(str(error))
