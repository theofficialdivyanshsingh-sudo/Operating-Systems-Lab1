"""Part B: CPU scheduling simulator: FCFS, SJF, SRTF, Priority, Round Robin.
Original process data is never modified (each algorithm works on copies)."""
import sys, copy
from collections import deque

MAX_N = 50

def validate(procs, quantum=None):
    if not procs or len(procs) > MAX_N:
        raise ValueError(f"Number of processes must be 1..{MAX_N}")
    ids = set()
    for p in procs:
        if p["pid"] in ids: raise ValueError(f"Duplicate PID {p['pid']}")
        ids.add(p["pid"])
        if p["at"] < 0: raise ValueError(f"{p['pid']}: arrival time must be >= 0")
        if p["bt"] <= 0: raise ValueError(f"{p['pid']}: burst time must be > 0")
        if p["pr"] < 0: raise ValueError(f"{p['pid']}: priority must be >= 0")
    if quantum is not None and quantum <= 0:
        raise ValueError("Time quantum must be > 0")

def _units(procs, pick, preemptive):
    rem = {p["pid"]: p["bt"] for p in procs}
    t, cur, tl, left = 0, None, [], len(procs)
    while left:
        ready = [p for p in procs if p["at"] <= t and rem[p["pid"]] > 0]
        if not ready:
            tl.append("IDLE"); t += 1; continue
        if preemptive or cur is None or rem[cur] == 0:
            cur = pick(ready, rem)
        tl.append(cur); rem[cur] -= 1; t += 1
        if rem[cur] == 0: left -= 1
    return tl

def _rr(procs, q):
    procs = sorted(procs, key=lambda p: (p["at"], p["pid"]))
    rem = {p["pid"]: p["bt"] for p in procs}
    t, i, dq, tl, left = 0, 0, deque(), [], len(procs)
    def arrive():
        nonlocal i
        while i < len(procs) and procs[i]["at"] <= t:
            dq.append(procs[i]["pid"]); i += 1
    while left:
        arrive()
        if not dq:
            tl.append("IDLE"); t += 1; continue
        pid = dq.popleft()
        for _ in range(min(q, rem[pid])):
            tl.append(pid); rem[pid] -= 1; t += 1; arrive()
        if rem[pid] > 0: dq.append(pid)
        else: left -= 1
    return tl

def run(name, original, quantum=2):
    procs = copy.deepcopy(original)
    validate(procs, quantum if name == "RR" else None)
    if name == "FCFS":
        tl = _units(procs, lambda r, m: min(r, key=lambda p: (p["at"], p["pid"]))["pid"], False)
    elif name == "SJF":
        tl = _units(procs, lambda r, m: min(r, key=lambda p: (p["bt"], p["at"], p["pid"]))["pid"], False)
    elif name == "SRTF":
        tl = _units(procs, lambda r, m: min(r, key=lambda p: (m[p["pid"]], p["at"], p["pid"]))["pid"], True)
    elif name == "PRIORITY":   # lower number = higher priority, non-preemptive
        tl = _units(procs, lambda r, m: min(r, key=lambda p: (p["pr"], p["at"], p["pid"]))["pid"], False)
    elif name == "RR":
        tl = _rr(procs, quantum)
    else:
        raise ValueError(f"Unknown algorithm {name}")
    return tl, metrics(procs, tl)

def gantt(tl):
    segs, s = [], 0
    for k in range(1, len(tl) + 1):
        if k == len(tl) or tl[k] != tl[s]:
            segs.append((tl[s], s, k)); s = k
    return segs

def metrics(procs, tl):
    rows = []
    for p in procs:
        idx = [k for k, x in enumerate(tl) if x == p["pid"]]
        ct, first = idx[-1] + 1, idx[0]
        tat = ct - p["at"]
        rows.append(dict(pid=p["pid"], at=p["at"], bt=p["bt"], ct=ct, tat=tat,
                         wt=tat - p["bt"], rt=first - p["at"]))
    n, total = len(rows), len(tl)
    busy = sum(1 for x in tl if x != "IDLE")
    return dict(rows=rows,
                avg_wt=sum(r["wt"] for r in rows) / n,
                avg_tat=sum(r["tat"] for r in rows) / n,
                avg_rt=sum(r["rt"] for r in rows) / n,
                util=100 * busy / total, throughput=n / total,
                idle=[(a, b) for x, a, b in gantt(tl) if x == "IDLE"])

def report(name, tl, m):
    print(f"\n===== {name} =====")
    print("Gantt: " + " ".join(f"|{x}({a}-{b})" for x, a, b in gantt(tl)) + "|")
    print("Idle intervals:", m["idle"] or "None")
    print(f"{'PID':<5}{'AT':<4}{'BT':<4}{'CT':<5}{'TAT':<5}{'WT':<5}{'RT':<4}")
    for r in m["rows"]:
        print(f"{r['pid']:<5}{r['at']:<4}{r['bt']:<4}{r['ct']:<5}{r['tat']:<5}{r['wt']:<5}{r['rt']:<4}")
    print(f"Avg WT={m['avg_wt']:.2f}  Avg TAT={m['avg_tat']:.2f}  Avg RT={m['avg_rt']:.2f}  "
          f"CPU util={m['util']:.1f}%  Throughput={m['throughput']:.3f}/unit")

def read_int(prompt, lo):
    while True:
        try:
            v = int(input(prompt))
            if v < lo: print(f"  Must be >= {lo}."); continue
            return v
        except ValueError:
            print("  Invalid input: enter a whole number.")
        except EOFError:
            sys.exit("\nInput ended.")

def main():
    n = read_int("Number of processes (1-50): ", 1)
    if n > MAX_N: sys.exit("Too many processes.")
    procs = []
    for i in range(1, n + 1):
        procs.append(dict(pid=f"P{i}", at=read_int(f"P{i} arrival: ", 0),
                          bt=read_int(f"P{i} burst (>0): ", 1),
                          pr=read_int(f"P{i} priority (0=highest): ", 0)))
    q = read_int("Time quantum for RR (>0): ", 1)
    snapshot = copy.deepcopy(procs)
    for a in ("FCFS", "SJF", "SRTF", "PRIORITY", "RR"):
        report(a, *run(a, procs, q))
    assert procs == snapshot, "Original data was modified!"
    print("\nOriginal process data preserved: OK")

if __name__ == "__main__":
    main()
