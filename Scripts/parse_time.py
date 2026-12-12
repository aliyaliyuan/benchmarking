#!/usr/bin/env python3
"""GNU records into csv"""
import re
import sys
from pathlib import Path

import pandas as pd


def wall_to_s(v):
    """Convert 'h:mm:ss' or 'm:ss.ss' to seconds"""
    parts = [float(p) for p in v.split(":")]
    return sum(p * 60 ** i for i, p in enumerate(reversed(parts)))


def read_gnu_time(path):
    """Read one GNU time -v report into a dict of numbers. Also used by mokapot_ids.py."""
    kv = {}
    for line in Path(path).read_text().splitlines():
        if ": " in line:
            # rpartition splits at the LAST ": "
            k, _, v = line.strip().rpartition(": ")
            kv[k] = v.strip()
    user, sys_ = float(kv["User time (seconds)"]), float(kv["System time (seconds)"])
    return dict(
        wall_s=wall_to_s(kv["Elapsed (wall clock) time (h:mm:ss or m:ss)"]),
        user_s=user, sys_s=sys_, cpu_s=user + sys_,
        # kilobytes -> gigabytes 
        max_rss_gb=int(kv["Maximum resident set size (kbytes)"]) / 1024 ** 2,
        # strip the "%" sign (and anything else non-numeric) before converting
        cpu_pct=float(re.sub(r"[^\d.]", "", kv["Percent of CPU this job got"]) or 0),
        exit_status=int(kv["Exit status"]),
    )


def parse(path):
    """One run: file name 'sage__oxM__rep2.time.txt' -> tool, condition, rep + timings."""
    tool, cond, rep = path.name.removesuffix(".time.txt").split("__")
    return dict(tool=tool, condition=cond, rep=int(rep.removeprefix("rep")), **read_gnu_time(path))


def main():
    logs, out = Path(sys.argv[1]), Path(sys.argv[2])
    # Only search timings (*.time.txt); mokapot's are *.mktime.txt and not matched
    df = pd.DataFrame([parse(p) for p in sorted(logs.glob("*.time.txt"))])
    if df.empty:
        sys.exit(f"no *.time.txt files in {logs}")
    # failed runs message
    bad = df[df.exit_status != 0]
    if len(bad):
        print("WARNING: runs with non-zero exit status:", file=sys.stderr)
        print(bad[["tool", "condition", "rep", "exit_status"]].to_string(index=False), file=sys.stderr)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.sort_values(["condition", "tool", "rep"]).to_csv(out, index=False)
    # Median of the replicates for each tool x condition (since there are 3 per tool per condition)
    print(df.groupby(["condition", "tool"])[["wall_s", "cpu_s", "max_rss_gb"]].median().round(2))


if __name__ == "__main__":
    main()
