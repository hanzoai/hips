#!/usr/bin/env python3
"""The projection must never promote a beta flag into a release receipt."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "project-app-catalog.py"


class Projection(unittest.TestCase):
    def test_counts_and_digest(self):
        out = subprocess.check_output([sys.executable, str(SCRIPT)], text=True)
        p = json.loads(out)
        self.assertEqual(p["counts"], {"live": 10, "qualified": 89})
        self.assertEqual(len(p["apps"]), 99)
        self.assertEqual(len(p["catalog_digest"]), 64)
        chat = next(a for a in p["apps"] if a["id"] == "chat")
        self.assertEqual(chat["lifecycle"], "live")
        self.assertEqual(chat["urls"]["product"], "https://hanzo.ai/products/chat")
        self.assertEqual(chat["urls"]["alias"], "https://hanzo.ai/chat")

    def test_drift_detection(self):
        out = subprocess.check_output([sys.executable, str(SCRIPT)], text=True)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "projection.json"
            path.write_text(out)
            ok = subprocess.run(
                [sys.executable, str(SCRIPT), "--check", str(path)], capture_output=True
            )
            self.assertEqual(ok.returncode, 0)
            path.write_text(out.replace("People and intelligence", "Changed"))
            bad = subprocess.run(
                [sys.executable, str(SCRIPT), "--check", str(path)], capture_output=True
            )
            self.assertEqual(bad.returncode, 1)


if __name__ == "__main__":
    unittest.main()
