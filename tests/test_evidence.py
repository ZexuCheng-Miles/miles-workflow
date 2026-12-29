"""Keep public evidence, exercise inputs and links in sync."""
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "benchmarks"


class Evidence(unittest.TestCase):
    def test_replay(self):
        observed = json.loads(subprocess.check_output(
            [sys.executable, "-I", "-B", str(BENCH / "offline.py")], timeout=30))
        recorded = json.loads((BENCH / "offline-result.json").read_text(encoding="utf8"))
        for key in ("python", "os"):
            observed.pop(key)
            recorded.pop(key)
        self.assertEqual(observed, recorded)

    def test_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "sample.log"
            base = [sys.executable, "-I", "-B"]
            subprocess.run(base + [str(BENCH / "offline.py"), "--fixture", str(log)],
                           check=True, timeout=30)
            for args in (["--contains", "expected"], ["--lines", "6099:6101"]):
                result = subprocess.check_output(
                    base + [str(ROOT / "scripts/focus.py"), str(log)] + args, timeout=30)
                self.assertIn(b"6100|checksum mismatch", result)

    def test_pairing(self):
        with (BENCH / "runs.csv").open(encoding="utf8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 18)
        for name in ("decision", "handoff", "log"):
            subset = [row for row in rows if row["scenario"] == name]
            self.assertEqual("".join(row["arm"] for row in subset), "ABBAAB")
            self.assertTrue(all(row["status"] == "pending" for row in subset))

    def test_links(self):
        for directory in (ROOT, ROOT / "examples", ROOT / "docs", ROOT / "references"):
            for doc in directory.glob("*.md"):
                for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf8")):
                    if not link.startswith("https://"):
                        self.assertTrue((doc.parent / link).is_file(), (doc.name, link))
