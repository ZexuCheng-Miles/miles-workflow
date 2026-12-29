"""Read one local UTF-8 log. Numbered excerpts are for triage, never a pass verdict."""
import argparse
from collections import deque
import os
from pathlib import Path
import re
import sys

MAX_LINE = 1_000_000
FAIL = re.compile(
    r"\b(?:fail(?:ed|ures?|ing|s)?|errors?|fatal|panic|exception|traceback|"
    r"warn(?:ings?)?|timeout|skipped|xpass|not ok|aborted)\b|"
    r"\b[a-z]+(?:error|exception)\b|失败|超时|报错|错误|警告|异常|跳过", re.I
)
SENSITIVE = re.compile(
    r"authorization|bearer\s|private key|"
    r"(?:^|\s)-{1,2}(?:password|passwd|secret|token|api[-_]?key|cookie)(?:\s|=|$)|"
    r"""(?:password|passwd|secret|token|api[-_ ]?key|cookie|密码|密钥)["'\s]*[:=]|"""
    r"sk-[a-z0-9_-]{10,}|https?://[^/\s@]+@", re.I
)
KEY_BEGIN = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----", re.I)
KEY_END = re.compile(r"-----END [A-Z0-9 ]*PRIVATE KEY-----", re.I)
COLOR = re.compile(r"\x1b\[[0-9;:]*m")


def check_path(path):
    if os.name == "nt" and (
        str(path.absolute()).startswith("\\\\") or ":" in str(path)[len(path.drive):]
    ):
        return False
    name = path.name.casefold().rstrip(" .")
    if (name.startswith((".env", "id_rsa", "id_ed25519", "id_ecdsa", "id_dsa"))
            or name.endswith((".key", ".pem", ".pfx", ".kdbx", ".p12"))
            or name in ("auth.json", "credentials.json", ".netrc")):
        return False
    return not path.is_symlink() and path.is_file()


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("file", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--contains", help="nonempty case-insensitive literal")
    group.add_argument("--lines", help="inclusive interval e.g. 10:40, without context")
    parser.add_argument("--context", type=int, default=1, help="surrounding lines (0-100)")
    parser.add_argument("--limit", type=int, default=60, help="maximum displayed lines (1-10000)")
    parser.add_argument("--width", type=int, default=360, help="characters before clipping (40-100000)")
    args = parser.parse_args()
    if not (0 <= args.context <= 100 and 1 <= args.limit <= 10000 and 40 <= args.width <= 100000):
        parser.error("invalid bounds")
    if args.contains == "":
        parser.error("--contains requires a nonempty literal")
    if args.lines is not None:
        if not re.fullmatch(r"[0-9]{1,10}:[0-9]{1,10}", args.lines):
            parser.error("use START:END")
        start, end = map(int, args.lines.split(":"))
        if start < 1 or end < start:
            parser.error("bad interval")
        args.lines = (start, end)
        args.context = 0
    if not check_path(args.file):
        parser.error("select an ordinary, non-sensitive local text log")
    return args


def rows(stream):
    in_key = False
    while raw := stream.readline(MAX_LINE + 2):
        line = raw.removesuffix("\n")
        if len(line) > MAX_LINE or "\0" in line:
            raise ValueError("oversized or binary input")
        if not line.isprintable():
            line = "".join(c if c.isprintable() or c == "\t" else " " for c in COLOR.sub("", line))
        # Track block boundaries even when only the middle of a key is selected.
        in_key = in_key or bool(KEY_BEGIN.search(line))
        yield line, in_key
        if in_key and KEY_END.search(line):
            in_key = False


def scan(stream, args):
    needle = args.contains.casefold() if args.contains else None
    window = deque(maxlen=args.context)
    total = hits = selected = shown = clipped = hidden = through = last = 0

    def emit(number, text, sensitive, shortened):
        nonlocal selected, shown, clipped, hidden, last
        if number <= last:
            return
        last = number
        selected += 1
        if shown >= args.limit:
            return
        if sensitive:
            text = "[redacted]"
            hidden += 1
        elif shortened:
            text += " … [clipped]"
            clipped += 1
        print(f"{number}|{text}")
        shown += 1

    for total, (line, in_key) in enumerate(rows(stream), 1):
        if args.lines:
            match = args.lines[0] <= total <= args.lines[1]
        elif needle:
            match = needle in line.casefold()
        else:
            match = FAIL.search(line)
        if match:
            hits += 1
            for previous in window:
                emit(*previous)
            window.clear()
            through = total + args.context
        if total <= through or args.context:
            # Check the whole line before retaining only the displayable prefix.
            sensitive = in_key or bool(SENSITIVE.search(line))
            row = (total, "" if sensitive else line[:args.width], sensitive, len(line) > args.width)
            if total <= through:
                emit(*row)
            else:
                window.append(row)
    print(f"lines={total} matches={hits} shown={shown} omitted={selected-shown} "
          f"clipped={clipped} redacted={hidden}")
    if selected > shown or clipped or hidden or (args.lines and args.lines[1] > total):
        return 3
    return 0 if hits else 1


def main():
    args = parse_args()
    with args.file.open(encoding="utf-8-sig", errors="strict") as stream:
        return scan(stream, args)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (OSError, ValueError):
        sys.exit("read failed, discard partial output and verify the original UTF-8 log")
