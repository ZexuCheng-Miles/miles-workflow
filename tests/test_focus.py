"""Offline CLI regression tests using only temporary synthetic logs."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

PROGRAM = Path(__file__).resolve().parents[1] / "scripts" / "focus.py"


class FocusTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.log = Path(temp.name) / "日志.txt"
        self.write("ERROR E001\nbefore\npass\nFailure F02\n失败 F03\nafter\npass\npass\n警告 W04")

    def write(self, text):
        self.log.write_text(text, encoding="utf-8-sig", newline="\r\n")

    def probe(self, *args, code=0, path=None, read_error=False):
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(PROGRAM), str(path or self.log), *args],
            capture_output=True, encoding="utf-8", timeout=30,
        )
        self.assertEqual(result.returncode, code, (args, result.stderr, result.stdout[-200:]))
        if read_error:
            self.assertIn("read failed", result.stderr)
            self.assertNotIn("matches=", result.stdout)
        elif code == 2:
            self.assertIn("error:", result.stderr)
        else:
            self.assertEqual(result.stderr, "")
        return result.stdout.splitlines()

    def test_overlap_and_original_numbers(self):
        self.assertEqual(self.probe(), [
            "1|ERROR E001", "2|before", "3|pass", "4|Failure F02", "5|失败 F03",
            "6|after", "8|pass", "9|警告 W04",
            "lines=9 matches=4 shown=8 omitted=0 clipped=0 redacted=0",
        ])

    def test_large_log(self):
        hits = {1, 50000, 50001, 100000}
        with self.log.open("w", encoding="utf-8") as stream:
            for i in range(1, 100001):
                stream.write(f"{'FAIL' if i in hits else 'ok'} step {i}\n")
        output = self.probe()
        self.assertEqual(output[:-1], [
            f"{i}|{'FAIL' if i in hits else 'ok'} step {i}"
            for i in (1, 2, 49999, 50000, 50001, 50002, 99999, 100000)
        ])
        self.assertIn("lines=100000 matches=4 shown=8 omitted=0", output[-1])

    def test_limit_keeps_counting(self):
        output = self.probe("--limit", "3", code=3)
        self.assertEqual(len(output), 4)
        self.assertIn("matches=4 shown=3 omitted=5", output[-1])

    def test_literal(self):
        self.assertIn("matches=0", self.probe("--contains", "[.*", code=1)[0])
        self.assertEqual(self.probe("--contains", "f03", "--context", "0")[:-1], ["5|失败 F03"])

    def test_no_matches(self):
        for text in ("", "all green"):
            self.write(text)
            self.assertIn("matches=0 shown=0", self.probe(code=1)[0])

    def test_interval(self):
        self.assertEqual(self.probe("--lines", "4:4")[:-1], ["4|Failure F02"])
        self.assertEqual(self.probe("--lines", "8:10", code=3)[:-1], ["8|pass", "9|警告 W04"])
        self.assertIn("matches=0", self.probe("--lines", "10:10", code=3)[0])

    def test_invalid_arguments(self):
        for args in (("--lines", "4:1"), ("--lines", "0:1"), ("--lines", "1:"),
                     ("--context", "-1"), ("--context", "101"), ("--limit", "0"),
                     ("--width", "39"), ("--contains", ""), ("--lines", "1:2", "--contains", "x")):
            with self.subTest(args=args):
                self.probe(*args, code=2)

    def test_unreadable_text(self):
        for data in (b"\xff\xfe", b"FAIL\0", b"x" * 1_000_001):
            self.log.write_bytes(data)
            self.probe(code=1, read_error=True)

    def test_refused_paths(self):
        for name in (".env", "credentials.json", "test.pem"):
            path = self.log.with_name(name)
            path.write_text("error test", encoding="utf-8")
            self.probe(path=path, code=2)
        self.probe(path=self.log.parent, code=2)

    def test_clipping_and_redaction(self):
        self.write("FAIL\npassword=DEMO_SECRET\nok\nerror " + "x" * 70000)
        output = self.probe(code=3)
        self.assertEqual(output[1], "2|[redacted]")
        self.assertEqual(output[3], "4|error " + "x" * 354 + " … [clipped]")
        self.assertIn("clipped=1 redacted=1", output[-1])

    def test_redact_before_clipping_and_inside_key(self):
        self.write("error " + "x" * 100 + " token=demo\n-----BEGIN PRIVATE KEY-----\n"
                   "synthetic\n-----END PRIVATE KEY-----\nok")
        self.assertEqual(self.probe("--context", "0", "--width", "40", code=3)[0], "1|[redacted]")
        self.assertEqual(self.probe("--lines", "3:3", code=3)[0], "3|[redacted]")
        self.assertEqual(self.probe("--lines", "5:5")[0], "5|ok")

    def test_ansi_and_exception(self):
        self.write("\x1b[31mFAIL\x1b[0m\nValueError\nnot ok 21")
        output = self.probe()
        self.assertEqual(output[0], "1|FAIL")
        self.assertIn("matches=3", output[-1])

    def test_cli_secret(self):
        self.write("ERROR --password demo2\nERROR --api-key demo3")
        out = self.probe(code=3)
        self.assertEqual(out[:-1], ["1|[redacted]", "2|[redacted]"])


if __name__ == "__main__":
    unittest.main()
