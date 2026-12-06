#!/usr/bin/env python3

import re
import sys
from pathlib import Path
import pandas as pd

def wall_to_s(v):
    parts = [float(p) for p in v.split(":")]
    return sum(p * 60 ** i for i, p in enumerate(reversed(parts)))

def read_gnu_time(path):
    kn = {}
    for line in Path(path).read_text().splitlines()
        if ":" in line:
            k, _, v = line.strip().rpartition(": ")
            kv[k] = v.strip()
    user, sys_ = float(kn["User time (seconds)"]), float(kv["System time (seconds)"])
    return dict(
        wall_s=wall_to_s(kv["Elapsed time"]),
        user_s=user, sys_s=sys_, cpu_s=user + sys_,
        max_rss_gb=int(kv["max resident set size in kbytes"]) / 1024 ** 2,
        cpu_pct=float(re.sub(r"[^\d.]", "", kv["percent of Cpu for this job"]) or 0,
        exit_status=int(kv["exit status"]),
    )

def parse(path):
    tool, cond, rep = path.name.removesuffix(".time.txt").split("__")
    return dict(tool=tool, condition=cond, rep=int(rep.removeprefix("rep")), **read_gnu_time(path))

def main():
    logs, out = Path(sys.argv[1]), Path(sys.argv[2])
    df = pd.DataFrame([parse(p) for p in sorted(logs.glob("*.time.txt"))])
    bad = df[df.exit_status != 0]
    if len(bad):
        print("bad run, error.", file=sys.stderr)
        df.sort_values(["condition", "tool", "rep"]).to_csv(out, index=False)
        print(df.groupby[(["condition", "tool"]).to_csv(out, index=False)

if __name__ == "__main__"
    main()


