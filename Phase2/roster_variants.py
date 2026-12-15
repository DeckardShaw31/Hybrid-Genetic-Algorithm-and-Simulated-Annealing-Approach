"""Exact rosters of the Phase-1 weekly plans under stricter working-time rules (review of 2026-12-03).

Since the revision of 2026-12 the manuscript's model is the repeating week (cyclic), as in Wang et al.'s Stage II.
This script solves the exact model (ssp_milp.py, HiGHS) under four rule sets and reports the head counts:

  cyclic         the manuscript's model: the week repeats, so the 11-hour rest, W1 (consecutive days) and E1
                 (consecutive nights) also apply across Sunday -> Monday and the roster can be used every week
  cyclic_h48     plus at most 48 working hours per staff member and week (EU working-time directive 2003/88/EC)
  noncyclic      one week without wrap-around (the model before the revision; its rosters break W1 when repeated)
  noncyclic_h48  both

Hours are shift lengths: day 8 h, evening 7 h, night 9 h, part-time 3 h. For every roster the summary also counts
the staff above 48 h, the staff with six working days, and (for the non-cyclic rule sets) the staff whose week
breaks a rule when it is repeated.

    python Phase2/roster_variants.py                                   # medium and large, all rule sets
    python Phase2/roster_variants.py --instance medium --variants cyclic,noncyclic --workers 4

Results: Phase2/results/variants/<instance>/<variant>_<category>.json and Phase2/results/roster_variants.csv.
Finished models are skipped when the script is started again (--overwrite to solve them again).
"""
import argparse
import csv
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ssp_model import CATEGORIES, load_instance  # noqa: E402

OUT = os.path.join(HERE, "results", "variants")
VARIANTS = {"cyclic": dict(cyclic=True, max_hours=None), "cyclic_h48": dict(cyclic=True, max_hours=48.0),
            "noncyclic": dict(cyclic=False, max_hours=None), "noncyclic_h48": dict(cyclic=False, max_hours=48.0)}


def path_of(instance, variant, category):
    return os.path.join(OUT, instance, f"{variant}_{category}.json")


def solve(job):
    from ssp_milp import solve_category
    instance, variant, category, time_limit, seed = job
    cat = load_instance(instance, **VARIANTS[variant])[category]
    res = solve_category(cat, time_limit=time_limit, seed=seed)
    res.update({"variant": variant, "finished_at": time.strftime("%Y-%m-%d %H:%M:%S")})
    path = path_of(instance, variant, category)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w") as f:
        json.dump(res, f, indent=1)
    os.replace(path + ".tmp", path)
    return job, res


def roster_stats(instance, category, res):
    """Hours and working days of the staff used, and staff whose week breaks a rule when repeated."""
    cat = load_instance(instance)[category]
    rep = load_instance(instance, cyclic=True)[category]
    r = np.array(res["roster"], dtype=int).reshape(res["pool"], cat.n_days, cat.n_shifts)
    used = [row for row in r if row.any()]
    hours = [float((row * cat.hours).sum()) for row in used]
    days = [int(row.any(axis=1).sum()) for row in used]
    return {"staff_above_48h": sum(h > 48 for h in hours), "max_hours": max(hours),
            "mean_hours": round(float(np.mean(hours)), 1), "six_day_weeks": sum(d >= 6 for d in days),
            "break_rule_if_repeated": sum(bool(rep.row_violations(row)) for row in used)}


def summary(instances, variants):
    rows = []
    for inst in instances:
        for v in variants:
            for c in CATEGORIES:
                p = path_of(inst, v, c)
                if not os.path.exists(p):
                    continue
                res = json.load(open(p))
                row = {"instance": inst, "variant": v, "category": c, "status": res["status"],
                       "staff": res["objective"], "lower_bound": res["lower_bound"],
                       "dual_bound": None if res["dual_bound"] is None else round(res["dual_bound"], 2),
                       "pool": res["pool"], "runtime_s": res["runtime_s"],
                       "violations": len(res["violations"])}
                if res["roster"] is not None:
                    row.update(roster_stats(inst, c, res))
                rows.append(row)
    if rows:
        path = os.path.join(HERE, "results", "roster_variants.csv")
        keys = list(dict.fromkeys(k for r in rows for k in r))
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)
        print(f"written {os.path.relpath(path, os.path.dirname(HERE))} ({len(rows)} rows)")
        print(f"{'instance':8s} {'variant':11s} {'category':10s} {'status':20s} staff  LB  >48h  6-day  "
              f"break-if-repeated  time(s)")
        for r in rows:
            print(f"{r['instance']:8s} {r['variant']:11s} {r['category']:10s} {r['status']:20s} "
                  f"{str(r['staff']):>5s} {r['lower_bound']:>3d} {r.get('staff_above_48h', ''):>5} "
                  f"{r.get('six_day_weeks', ''):>6} {r.get('break_rule_if_repeated', ''):>18} {r['runtime_s']:>8}")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--instance", default="medium,large")
    ap.add_argument("--variants", default=",".join(VARIANTS))
    ap.add_argument("--time-limit", type=float, default=3600.0, help="seconds per model (instance, rules, category)")
    ap.add_argument("--workers", type=int, default=max(1, min(16, (os.cpu_count() or 2) - 1)))
    ap.add_argument("--seed", type=int, default=20261108, help="seed of the constructive rosters that size the pool")
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args()
    instances = [s.strip() for s in a.instance.split(",") if s.strip()]
    variants = [s.strip() for s in a.variants.split(",") if s.strip()]
    unknown = [v for v in variants if v not in VARIANTS]
    if unknown:
        sys.exit(f"unknown rule set(s) {unknown}; choose from {list(VARIANTS)}")
    jobs = [(i, v, c, a.time_limit, a.seed) for i in instances for v in variants for c in CATEGORIES
            if a.overwrite or not os.path.exists(path_of(i, v, c))]
    print(f"{len(jobs)} exact model(s) to solve with {a.workers} worker(s), {a.time_limit:.0f} s limit each",
          flush=True)
    t0 = time.time()
    failed = 0
    if jobs:
        with ProcessPoolExecutor(max_workers=a.workers) as pool:
            futs = {pool.submit(solve, j): j for j in jobs}
            for fut in as_completed(futs):
                j = futs[fut]
                try:
                    _, res = fut.result()
                except Exception as exc:   # solved again on the next start
                    failed += 1
                    print(f"FAILED {j[:3]}: {type(exc).__name__}: {exc}", flush=True)
                    continue
                print(f"[{time.strftime('%H:%M:%S')}] {j[0]} {j[1]} {j[2]}: {res['status']}, {res['objective']} "
                      f"staff (lower bound {res['lower_bound']}), {res['runtime_s']:.1f} s", flush=True)
    summary(instances, variants)
    print(f"finished in {(time.time() - t0) / 60:.1f} min, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
