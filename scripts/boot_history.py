"""Summarize OpenCore logs from one or more directories without exporting raw lines."""
import argparse
import csv
from datetime import datetime
from pathlib import Path
import re
import sys


def collect(dirs):
    logs = {}
    for directory in dirs:
        for path in directory.glob("**/opencore-*.txt"):
            match = re.fullmatch(r"opencore-(\d{4}-\d{2}-\d{2}-\d{6})\.txt", path.name)
            if not match or not path.is_file() or path.is_symlink():
                continue
            when = datetime.strptime(match[1], "%Y-%m-%d-%H%M%S")
            if when not in logs or path.stat().st_size > logs[when].stat().st_size:
                logs[when] = path
    starts = sorted(logs)
    for i, start in enumerate(starts):
        with logs[start].open("rb") as f:
            log = f.read(2**20).replace(b"\0", b"").decode(errors="replace")
        exitbs = re.search(r"EXITBS:START\]\s*(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)", log)
        slide = re.search(r"EB\|MBA:OUT\].*?\bslide=(\d+)", log)
        retry = re.search(r"OCABC: FEXITBS (\d)", log)
        injected = len(re.findall(r"Prelinked injection .*? - Success", log))
        gap = None
        if exitbs and i + 1 < len(starts):
            gap = int((starts[i + 1] - datetime.fromisoformat(exitbs[1])).total_seconds())
        yield (start.isoformat(), exitbs[1] if exitbs else None, gap,
               slide[1] if slide else None, retry[1] if retry else None, injected or None,
               "short" if gap is not None and 0 <= gap <= 15 else "")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dirs", type=Path, nargs="+")
    args = parser.parse_args()
    if any(not p.is_dir() for p in args.dirs):
        parser.error("Provide existing log directories")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["start", "handoff", "seconds_to_next_log", "slide", "retry_enabled",
                     "injection_successes", "gap_flag"])
    writer.writerows(collect(args.dirs))
