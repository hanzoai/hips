#!/usr/bin/env python3
"""Synthetic fixtures only. Run python3 -B scripts/test-microvm-lifecycle.py."""
import json
import unittest

from microvm_lifecycle import OPS, VMMS, summarize


def fixtures(handler="kata-clh"):
    disk = handler == "kata-clh"
    cohort = dict(run_id="synthetic", machine="test", cpu="fixture", cores=8,
                  host_mib=16384, storage="NVMe", host_os="Linux", host_kernel="6.9",
                  arch="arm64", platform="linux-kvm", clock="monotonic",
                  guest_kernel="6.8", root_sha384="a"*96, workload_sha256="b"*64,
                  vmm_version="test", disk_lease=disk, command="synthetic",
                  date="2026-12-16", harness_commit="c"*40,
                  shape=dict(vcpus=2, memory_mib=1024, disk_gib=8))
    cohort["class"] = handler
    for i in range(1, 111):
        for j, op in enumerate(OPS):
            start = (8*i+j)*10**9
            end = start + (900 if i <= 10 else 111-i)*10**6
            r = dict(cohort=cohort, sample_id=f"{i}-{j}", op=op, iteration=i,
                     handler=handler, observed_vmm=VMMS[handler], guest_id=f"guest-{i}",
                     start_ns=start, end_ns=end, ok=True, finish="echo_ok_first_byte")
            if op in ("cold_start", "warm_start"):
                r["page_cache"] = op.split("_")[0]
            elif op == "pause":
                r["finish"] = "vcpus_stopped"
            elif op == "resume":
                r["memory_preserved"] = True
            elif op == "suspend":
                r.update(finish="resources_reclaimed", manifest_sha256=f"{i:064x}",
                         sealed=True, workload_complete=True, published_ns=start+30,
                         quasar_certificate_sha256="d"*64, quorum_committed=True)
                if disk:
                    r.update(round=3*i, fsync_ack_ns=start+10, detached_ns=start+20)
            elif op in ("local_restore", "s3_restore"):
                local = op == "local_restore"
                r.update(manifest_sha256=f"{i:064x}", authenticated=True,
                         source="local" if local else "native_s3",
                         cache="hit" if local else "empty", fetched_bytes=0 if local else 4096)
                if disk:
                    r.update(round=3*i+(1 if local else 2), attached_ns=start+10,
                             vcpus_resumed_ns=start+20)
            else:
                r["finish"] = "resources_reclaimed"
            yield r


class Receipts(unittest.TestCase):
    def test_percentiles_discard_warmups(self):
        for handler in VMMS:
            result = summarize(map(json.dumps, fixtures(handler)))
            self.assertEqual(result["nearest_rank_ms"],
                             {op: dict(p50=50, p95=95, p99=99) for op in OPS})

    def test_evidence(self):
        for op, overrides in [
            ("cold_start", dict(ok=False)), ("cold_start", dict(observed_vmm="qemu")),
            ("warm_start", dict(page_cache="cold")), ("warm_start", dict(sample_id="1-0")),
            ("pause", dict(iteration=True)), ("resume", dict(guest_id="restarted")),
            ("suspend", dict(quorum_committed=False)), ("suspend", dict(fsync_ack_ns=1)),
            ("suspend", dict(published_ns=1)), ("local_restore", dict(round=3)),
            ("local_restore", dict(authenticated=False)), ("local_restore", dict(fetched_bytes=1)),
            ("s3_restore", dict(round=4)), ("s3_restore", dict(attached_ns=1)),
            ("s3_restore", dict(manifest_sha256="a"*64)), ("s3_restore", dict(cache="hit")),
            ("s3_restore", dict(fetched_bytes=0)), ("s3_restore", dict(fetched_bytes=True)),
            ("stop", dict(finish="exit_requested")), ("stop", dict(handler="kata-fc")),
        ]:
            with self.subTest(op=op, changes=overrides):
                rows = list(fixtures())
                rows[OPS.index(op)].update(overrides)
                with self.assertRaisesRegex(ValueError, "line "):
                    summarize(map(json.dumps, rows))

    def test_diskless_suspend_still_requires_publication(self):
        rows = list(fixtures("kata-fc"))
        rows[OPS.index("suspend")]["quorum_committed"] = False
        with self.assertRaisesRegex(ValueError, "quorum"):
            summarize(map(json.dumps, rows))

    def test_incomplete_duplicate_mixed(self):
        rows = list(fixtures())
        with self.assertRaisesRegex(ValueError, "incomplete stop"):
            summarize(map(json.dumps, rows[:-1]))
        with self.assertRaisesRegex(ValueError, "iteration"):
            summarize(map(json.dumps, rows + rows[-1:]))
        rows[1]["cohort"] = dict(rows[1]["cohort"], workload_sha256="e"*64)
        with self.assertRaisesRegex(ValueError, "mixed cohort"):
            summarize(map(json.dumps, rows))
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            summarize(['{"ok":false,"ok":true}'])


if __name__ == "__main__":
    unittest.main()
