#!/usr/bin/env python3
"""Parse criterion logs, /usr/bin/time -v files, and ehgraph perf json into CSV rows. Never invents values."""
import csv, json, re, sys, os, glob
RAW = sys.argv[1]           # dir with copied logs
OUTDIR = sys.argv[2]
REC = "2026-12-04"
mt = open(os.path.join(RAW, "machine.txt")).read()
host = mt.splitlines()[0].strip()
cpu = re.search(r"Model name:\s+(.*)", mt).group(1).strip()
cores = re.search(r"^CPU\(s\):\s+(\d+)", mt, re.M).group(1)
memkb = int(re.search(r"MemTotal:\s+(\d+)", mt).group(1))
MACHINE = f"{host}; {cpu}; {cores} threads; {memkb/1024/1024:.1f} GiB RAM"
SHA = {"ehdb": "d9a22561383a24c8ae8648c33a0794d5de40f439", "ehgraph": "f200516d2f321082e5d6152d1a607f4b96d65718"}
CMDS = {}
for line in open(os.path.join(RAW, "runner.log")):
    m = re.match(r"\S+ BEGIN (\S+) :: (.*)", line)
    if m: CMDS[m.group(1)] = m.group(2).strip()
UNIT = {"ns": 1e-9, "µs": 1e-6, "us": 1e-6, "ms": 1e-3, "s": 1.0}
def timev(name):
    p = os.path.join(RAW, name + ".time")
    out = {}
    if not os.path.exists(p): return out
    t = open(p).read()
    m = re.search(r"Elapsed \(wall clock\) time.*?: (\S+)", t)
    if m:
        parts = [float(x) for x in m.group(1).split(":")]
        sec = 0
        for x in parts: sec = sec * 60 + x
        out["wall_seconds"] = (round(sec, 2), "s")
    m = re.search(r"Maximum resident set size \(kbytes\): (\d+)", t)
    if m: out["peak_rss"] = (int(m.group(1)), "KiB")
    m = re.search(r"User time \(seconds\): (\S+)", t);   out["user_cpu_seconds"] = (float(m.group(1)), "s") if m else None
    m = re.search(r"Exit status: (\d+)", t)
    if m: out["exit_status"] = (int(m.group(1)), "")
    return {k: v for k, v in out.items() if v}
OVERLAP = {"ehdb_local_store", "ehdb_reference_models"}
def NOTE(name):
    n = "; toolchain 1.99.0 (repo pin); criterion defaults / bench-file settings unchanged"
    if name in OVERLAP:
        n += "; CAUTION: overlapped unrelated heavy load (2x bdrop.py ~27 cores, started 10:55:35 PT) - treat as contaminated"
    return n
def row(w, repo, name, metric, value, unit, notes=""):
    w.writerow([REC, MACHINE, repo, SHA[repo], CMDS.get(name, ""), metric, value, unit, notes])
HDR = ["recorded_at", "machine", "repo", "commit_sha", "command", "metric", "value", "unit", "notes"]
def criterion(path):
    """yield (bench_id, low, mid, high, unit, thrpt tuple|None)"""
    lines = open(path, errors="replace").read().splitlines()
    cur = None
    for i, l in enumerate(lines):
        m = re.match(r"^(\S.*?)\s+time:\s+\[(\S+) (\S+) (\S+) (\S+) (\S+) (\S+)\]", l)
        if m:
            bid = m.group(1).strip(); vals = m.groups()[1:]
        else:
            m = re.match(r"^\s+time:\s+\[(\S+) (\S+) (\S+) (\S+) (\S+) (\S+)\]", l)
            if not m: continue
            vals = m.groups(); j = i - 1
            while j >= 0 and (not lines[j].strip() or lines[j].startswith("Benchmarking") or lines[j].startswith("Warning")): j -= 1
            bid = lines[j].strip()
        thr = None
        if i + 1 < len(lines):
            t = re.match(r"^\s+thrpt:\s+\[(\S+) (\S+) (\S+) (\S+) (\S+) (\S+)\]", lines[i + 1])
            if t: thr = t.groups()
        yield bid, vals, thr
ehdb_rows = 0
with open(os.path.join(OUTDIR, "ehdb.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(HDR)
    for name in ["ehdb_compile"] + sorted(n for n in CMDS if n.startswith("ehdb_") and n != "ehdb_compile"):
        rc = open(os.path.join(RAW, name + ".rc")).read().strip() if os.path.exists(os.path.join(RAW, name + ".rc")) else "missing"
        for k, (v, u) in timev(name).items():
            row(w, "ehdb", name, f"{name}.{k}", v, u, "from /usr/bin/time -v (includes cargo overhead)" + ("; compile only (--no-run), fresh target dir" if name == "ehdb_compile" else "") + NOTE(name)); ehdb_rows += 1
        row(w, "ehdb", name, f"{name}.exit_code", rc, "", "runner rc"); ehdb_rows += 1
        if name == "ehdb_compile" or not os.path.exists(os.path.join(RAW, name + ".log")): continue
        for bid, v, thr in criterion(os.path.join(RAW, name + ".log")):
            row(w, "ehdb", name, f"{name[5:]}::{bid} time_mean", v[2], v[3], f"criterion point estimate; 95% CI [{v[0]} {v[1]}, {v[4]} {v[5]}]" + NOTE(name))
            ehdb_rows += 1
            if thr:
                row(w, "ehdb", name, f"{name[5:]}::{bid} thrpt", thr[2], thr[3], f"criterion point estimate; 95% CI [{thr[0]} {thr[1]}, {thr[4]} {thr[5]}]" + NOTE(name)); ehdb_rows += 1
eg_rows = 0
with open(os.path.join(OUTDIR, "ehgraph.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(HDR)
    for name in ["ehgraph_compile", "ehgraph_perf_50k", "ehgraph_perf_1m"]:
        rc = open(os.path.join(RAW, name + ".rc")).read().strip() if os.path.exists(os.path.join(RAW, name + ".rc")) else "missing"
        for k, (v, u) in timev(name).items():
            row(w, "ehgraph", name, f"{name}.{k}", v, u, "from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules"); eg_rows += 1
        row(w, "ehgraph", name, f"{name}.exit_code", rc, "", "runner rc"); eg_rows += 1
        jp = os.path.join(RAW, name + ".json")
        if os.path.exists(jp):
            d = json.load(open(jp))
            row(w, "ehgraph", name, f"{name}.elements", d.get("elements"), "elements", "from perf json"); eg_rows += 1
            for r in d["results"]:
                nm = r.get("name") or r.get("case")
                extra = {k: v for k, v in r.items() if k not in ("name", "case", "p50", "p95", "unit")}
                for q in ("p50", "p95", "p99"):
                    if q in r and r[q] is not None:
                        row(w, "ehgraph", name, f"{nm} {q}", r[q], r.get("unit", ""), json.dumps(extra, ensure_ascii=False)); eg_rows += 1
print("ehdb rows", ehdb_rows, "ehgraph rows", eg_rows)
