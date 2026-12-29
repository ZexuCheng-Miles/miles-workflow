"""Compare full log and focus.py output locally. No model or network required."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FOCUS = ROOT / "scripts" / "focus.py"
EVENTS = {
    37: "FAIL parser: expected 10, got 11",
    38: "ERROR writer: disk full",
    6100: "checksum mismatch: expected 61, got 62",
    9997: "TIMEOUT loading schema",
}


def fixture():
    return "".join(EVENTS.get(i, f"worker {i:05} ok") + "\n"
                   for i in range(1, 10001)).encode("utf-8")


def compare(data):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "build.log"
        path.write_bytes(data)
        raw = subprocess.check_output([sys.executable, "-I", "-B", str(FOCUS), str(path)])
    excerpt = raw.decode("utf-8").replace("\r\n", "\n")
    numbered = set(excerpt.splitlines())
    found = [i for i, line in EVENTS.items() if f"{i}|{line}" in numbered]
    result = {
        "os": platform.system() + " " + platform.release(),
        "python": platform.python_version(),
        "focus_sha256_lf": hashlib.sha256(FOCUS.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        "input_sha256": hashlib.sha256(data).hexdigest(),
        "full_bytes": len(data),
        "full_events": list(EVENTS),
        "excerpt_bytes": len(excerpt.encode("utf-8")),
        "excerpt_events": found,
        "missed": sorted(set(EVENTS) - set(found)),
        "summary": excerpt.splitlines()[-1],
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, help="write a new file instead of comparing")
    args = parser.parse_args()
    if args.fixture:
        with args.fixture.open("xb") as out:
            out.write(fixture())
    else:
        compare(fixture())
