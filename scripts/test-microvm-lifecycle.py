#!/usr/bin/env python3
"""Synthetic fixtures only. Run python3 -B scripts/test-microvm-lifecycle.py."""
import json
import unittest

from microvm_lifecycle import summarize


def entry(name="candidate", vmm="test-vmm", role="disk", arch="arm64", profiles=()):
    result = dict(handler="handler-" + name, vmm=vmm, shim_sha256="1"*64,
                  config_sha256="2"*64, vmm_sha256="3"*64, role=role, preference=1,
                  arch=arch, platform="linux-kvm", profiles=list(profiles))
    result["class"] = name
    return result


def full_entry(**kwargs):
    return entry(profiles=("pause", "snapshot", "s3"), **kwargs)


def fixtures(e):
    disk = e["role"] == "disk"
    enabled = ["cold_start", "warm_start"]
    refused = []
    for profile, ops in [("pause", ["pause", "resume"]), ("snapshot", ["snapshot"]),
                         ("s3", ["suspend"]), ("snapshot", ["local_restore"]),
                         ("s3", ["s3_restore"])]:
        (enabled if profile in e["profiles"] else refused).extend(ops)
    enabled.append("stop")
    proof = dict(trace_sha256="f"*64, policy_passed=True, memory_isolated=True,
                 host_devices_denied=True, concurrent=True, vsock_ab_denied=True,
                 vsock_ba_denied=True, agent_ab_denied=True, agent_ba_denied=True,
                 cid_reuse_safe=True, refused_ops=refused,
                 pods=[dict(pod_id="a", owner_id="owner-a", guest_ids=["vm-a"]), dict(pod_id="b", owner_id="owner-b", guest_ids=["vm-b"])])
    cohort = dict(run_id="synthetic", machine="test", cpu="fixture", cores=8,
                  host_mib=16384, storage="NVMe", host_os="Linux", host_kernel="6.9",
                  arch=e["arch"], platform="linux-kvm", clock="monotonic",
                  guest_kernel="6.8", root_sha384="a"*96, workload_sha256="b"*64,
                  vmm_version="test", disk_lease=disk, command="synthetic",
                  date="2026-12-16", harness_commit="c"*40,
                  role=e["role"], preference=e["preference"], conformance=proof,
                  shape=dict(vcpus=2, memory_mib=1024, disk_gib=8))
    cohort["class"] = e["class"]
    for i in range(1, 111):
        for j, op in enumerate(enabled):
            start = (10*i+j)*10**9
            end = start + (900 if i <= 10 else 111-i)*10**6
            r = dict(cohort=cohort, sample_id=f"{i}-{j}", op=op, iteration=i,
                     handler=e["handler"], observed_vmm=e["vmm"], guest_id=f"guest-{i}-{op}",
                     shim_sha256=e["shim_sha256"], config_sha256=e["config_sha256"],
                     vmm_sha256=e["vmm_sha256"], start_ns=start, end_ns=end,
                     ok=True, finish="echo_ok_first_byte")
            if op in ("cold_start", "warm_start"):
                r["page_cache"] = op.split("_")[0]
            elif op == "pause":
                r["finish"] = "vcpus_stopped"
            elif op == "resume":
                r.update(memory_preserved=True, guest_id=f"guest-{i}-pause")
            elif op == "snapshot":
                r.update(finish="snapshot_sealed", manifest_sha256=f"{i:064x}",
                         sealed=True, workload_complete=True)
            elif op == "suspend":
                r.update(finish="resources_reclaimed", manifest_sha256=f"{i+110:064x}",
                         sealed=True, workload_complete=True, published_ns=start+30,
                         quasar_certificate_sha256="d"*64, quorum_committed=True)
            elif op in ("local_restore", "s3_restore"):
                local = op == "local_restore"
                cut = i+110 if "s3" in e["profiles"] else i
                r.update(manifest_sha256=f"{cut:064x}", authenticated=True,
                         source="local" if local else "native_s3",
                         cache="hit" if local else "empty", fetched_bytes=0 if local else 4096)
                if disk:
                    r.update(round=10*i+j, attached_ns=start+10, vcpus_resumed_ns=start+20)
            else:
                r["finish"] = "resources_reclaimed"
            if disk and op in ("stop", "snapshot", "suspend"):
                r.update(round=10*i+j, fsync_ack_ns=start+10, detached_ns=start+20)
            yield r


class Receipts(unittest.TestCase):
    def test_baseline_and_optional_profiles(self):
        base = {"cold_start", "warm_start", "stop"}
        pause = {"pause", "resume"}
        snapshot = {"snapshot", "local_restore"}
        s3 = {"suspend", "s3_restore"}
        for e, expected in [
            (entry("kvm", "hanzo-kvm", "disk", "x86_64"), base),
            (entry("kvm", "hanzo-container", "disk", "arm64", profiles=["pause"]), base | pause),
            (entry("kata-fc", "firecracker", "scratch"), base),
            (entry("kata-clh", "cloud-hypervisor", "disk", "x86_64"), base),
            (entry(profiles=["snapshot"]), base | snapshot),
            (entry(profiles=["snapshot", "s3"]), base | snapshot | s3),
            (full_entry(), base | pause | snapshot | s3),
            (full_entry(role="scratch"), base | pause | snapshot | s3),
        ]:
            with self.subTest(entry=e):
                result = summarize(map(json.dumps, fixtures(e)), e)
                self.assertEqual(result["nearest_rank_ms"],
                                 {op: dict(p50=50, p95=95, p99=99) for op in expected})

    def test_independent_entry(self):
        for changes in [
            {"class": "other"}, dict(arch="x86_64"), dict(platform="other"), dict(role="scratch"),
            dict(preference=True), dict(handler="other"), dict(vmm="other"), dict(shim_sha256="a"*64),
            dict(config_sha256="b"*64), dict(vmm_sha256="c"*64), dict(profiles=["s3"]),
            dict(profiles=["pause"]), dict(profiles=["other"]), dict(profiles=["pause", "pause"]),
        ]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                summarize(map(json.dumps, fixtures(entry())), dict(entry(), **changes))

    def test_conformance(self):
        for arch in ("arm64", "x86_64"):
            e = entry(arch=arch)
            for key in ("policy_passed", "memory_isolated", "host_devices_denied", "concurrent",
                        "vsock_ab_denied", "vsock_ba_denied", "agent_ab_denied", "agent_ba_denied",
                        "cid_reuse_safe", "trace_sha256", "refused_ops", "pods"):
                with self.subTest(arch=arch, key=key), self.assertRaisesRegex(ValueError, "line 1,"):
                    row = next(fixtures(e))
                    row["cohort"]["conformance"][key] = False
                    summarize([json.dumps(row)], e)
            with self.assertRaisesRegex(ValueError, "distinct owners"):
                row = next(fixtures(e))
                row["cohort"]["conformance"]["pods"][1]["owner_id"] = "owner-a"
                summarize([json.dumps(row)], e)
            for guests in ([], ["vm-b"], ["vm-a", "vm-c"]):
                with self.subTest(guests=guests), self.assertRaisesRegex(ValueError, "guest"):
                    row = next(fixtures(e))
                    row["cohort"]["conformance"]["pods"][0]["guest_ids"] = guests
                    summarize([json.dumps(row)], e)

    def test_evidence(self):
        e = full_entry()
        for op, overrides in [
            ("cold_start", dict(ok=False)), ("cold_start", dict(observed_vmm="other")),
            ("warm_start", dict(page_cache="cold")), ("warm_start", dict(sample_id="1-0")),
            ("pause", dict(iteration=True)), ("resume", dict(guest_id="restarted")),
            ("snapshot", dict(sealed=False)), ("snapshot", dict(workload_complete=False)),
            ("suspend", dict(quorum_committed=False)), ("suspend", dict(fsync_ack_ns=1)),
            ("suspend", dict(published_ns=1)), ("local_restore", dict(round=15)),
            ("local_restore", dict(authenticated=False)), ("local_restore", dict(fetched_bytes=1)),
            ("local_restore", dict(manifest_sha256=f"{1:064x}")),
            ("s3_restore", dict(round=16)), ("s3_restore", dict(attached_ns=1)),
            ("s3_restore", dict(manifest_sha256="a"*64)), ("s3_restore", dict(cache="hit")),
            ("s3_restore", dict(fetched_bytes=0)), ("s3_restore", dict(fetched_bytes=True)),
            ("stop", dict(finish="exit_requested")), ("stop", dict(handler="other")),
            ("stop", dict(detached_ns=1)), ("stop", dict(round=17)),
        ]:
            with self.subTest(op=op, changes=overrides):
                rows = list(fixtures(e))
                next(r for r in rows if r["op"] == op).update(overrides)
                with self.assertRaisesRegex(ValueError, "line "):
                    summarize(map(json.dumps, rows), e)

    def test_diskless_suspend_still_requires_publication(self):
        e = full_entry(role="scratch")
        rows = list(fixtures(e))
        next(r for r in rows if r["op"] == "suspend")["quorum_committed"] = False
        with self.assertRaisesRegex(ValueError, "quorum"):
            summarize(map(json.dumps, rows), e)

    def test_incomplete_duplicate_mixed(self):
        e = entry(profiles=["pause"])
        rows = list(fixtures(e))
        with self.assertRaisesRegex(ValueError, "incomplete stop"):
            summarize(map(json.dumps, rows[:-1]), e)
        with self.assertRaisesRegex(ValueError, "incomplete resume"):
            summarize((json.dumps(r) for r in rows if r["op"] != "resume"), e)
        with self.assertRaisesRegex(ValueError, "iteration"):
            summarize(map(json.dumps, rows + rows[-1:]), e)
        rows[1]["cohort"] = dict(rows[1]["cohort"], workload_sha256="e"*64)
        with self.assertRaisesRegex(ValueError, "mixed cohort"):
            summarize(map(json.dumps, rows), e)
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            summarize(['{"ok":false,"ok":true}'], e)


if __name__ == "__main__":
    unittest.main()
