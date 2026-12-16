"""Supervisor review of 2026-12-16, point d: more SO-HGASA-SP runs on the large instance.

On the large instance, Tuesday to Friday have almost the same arrival rates, but only one of the ten runs of Tuesday
and of Wednesday returned the plan with the 19:00 part-time shifts, and none of Thursday and Friday; on these two days
that plan is 0.17% better on the replications of the plan choice than the chosen plans. This script adds runs
11..--runs-to (default 30) of SO-HGASA-SP (phi = 0.2, polishing) on all seven large days, with the seeds of the
paper's runs continued (run_phase1.job_seed), chooses the best of all runs per day on the common selection
replications (selection.py), and compares the best-of-30 plans with the paper's best-of-10 plans, the exact FT-only
optima and the sequential plans (iv) on the 2,000 comparison replications of Tables 8 and 10. The paper's runs and
the extension results are only read; everything new goes to Phase1_rerun/results/review4/.

Stages (python Phase1_rerun/review4.py <stage> [--workers N] [--runs-to 30] [--smoke]):
  check     the paper's ten large runs per day, the exact FT-only optima and the sequential plans exist
  runs      SO-HGASA-SP runs 11..runs-to on the seven large days (finished runs are skipped)
  select    simulates every distinct final plan of runs 1..runs-to on the selection replications (cached)
  compare   best of 10 and best of runs-to on the comparison replications; tables/compare_*.csv, tables/runs.csv
  rosters   exact repeating rosters of the compared plan sets; tables/rosters.csv
  report    REPORT.md
--smoke: runs 11-12 with tiny settings and 40 replications, results in results/review4_smoke.
"""
import argparse
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import extensions  # noqa: E402
import hgasa  # noqa: E402
import instances  # noqa: E402
import run_phase1  # noqa: E402
import selection  # noqa: E402

NP = "nurse_physician"
INST = "large"
TAG = "enhanced"
DAYS = list(range(7))
PAPER = os.path.join(common.HERE, "results")
OUT = os.path.join(PAPER, "review4")
LABELS = ("joint", "ftonly_exact", "seq_opt")   # taken over from the main_large group of extensions.build_groups


class Ctx:
    def __init__(self, a):
        self.workers, self.smoke = a.workers, a.smoke
        self.root = OUT + "_smoke" if a.smoke else OUT
        self.runs_root = os.path.join(self.root, "runs")
        self.first = 11
        self.last = 12 if a.smoke else a.runs_to
        self.n_eval = 30 if a.smoke else 1000
        self.compare_reps = 40 if a.smoke else 2000
        self.time_limit = 120 if a.smoke else a.time_limit
        if a.smoke:                     # tiny selection set, kept apart in the cache by its replication count
            selection.SELECT_REPS = 40
        os.makedirs(os.path.join(self.root, "tables"), exist_ok=True)

    def params(self):
        p = dict(common.BASELINE)
        p.update(extensions.ENH)
        if self.smoke:
            p.update(extensions.SMOKE)
        return p


def all_runs(ctx, day):
    """Runs 1..10 of the paper and runs 11..last of this script, one per run number."""
    out = {}
    for root in (PAPER, ctx.runs_root):
        for r in extensions.load_runs(root, NP, INST, TAG, day):
            if r["run"] <= ctx.last:
                out.setdefault(r["run"], r)
    return [out[k] for k in sorted(out)]


def plan_key(chrom):
    return str(np.asarray(chrom, dtype=int).tolist())


# ======================================================================================================= stages
def stage_check(ctx):
    missing = []
    for day in DAYS:
        n = len([r for r in extensions.load_runs(PAPER, NP, INST, TAG, day) if r["run"] <= 10])
        if n < 10:
            missing.append(f"paper run(s) of large day {day}: {n} of 10 found")
    ext = os.path.join(PAPER, "extensions")
    for day in DAYS:
        p = os.path.join(ext, "enum", f"ftonly_large_{day}.json")
        if not os.path.exists(p):
            missing.append(os.path.relpath(p, common.ROOT))
    if not os.path.exists(os.path.join(ext, "selection", "sequential_physicians.json")):
        missing.append("Phase1_rerun/results/extensions/selection/sequential_physicians.json")
    if missing:
        print("check: input files missing:\n  " + "\n  ".join(missing), flush=True)
        return 1
    s1 = run_phase1.job_seed(extensions.BASE_SEED, NP, INST, 0, 1, TAG)
    r1 = next(r for r in extensions.load_runs(PAPER, NP, INST, TAG, 0) if r["run"] == 1)
    if int(r1.get("job_seed", -1)) != s1:
        print(f"check: seed of paper run 1 ({r1.get('job_seed')}) differs from job_seed ({s1}); the new runs would not "
              "continue the paper's seeds", flush=True)
        return 1
    print(f"check: inputs present; runs {ctx.first}-{ctx.last} continue the seeds of the paper's runs", flush=True)
    return 0


def stage_runs(ctx):
    params = ctx.params()
    jobs = []
    for day in DAYS:
        for run in range(ctx.first, ctx.last + 1):
            if os.path.exists(run_phase1.out_paths(NP, INST, TAG, day, run, ctx.runs_root)[1]):
                continue
            jobs.append({"mode": NP, "instance": INST, "day": day, "run": run, "tag": TAG, "params": params,
                         "n_eval": ctx.n_eval, "root": ctx.runs_root,
                         "seed": run_phase1.job_seed(extensions.BASE_SEED, NP, INST, day, run, TAG)})
    jobs.sort(key=run_phase1.estimated_cost, reverse=True)
    print(f"runs: {len(jobs)} SO-HGASA-SP run(s) to do with {ctx.workers} worker(s); results in {ctx.runs_root}",
          flush=True)
    if not jobs:
        return 0
    os.makedirs(ctx.runs_root, exist_ok=True)
    _, failed = run_phase1.run_jobs(jobs, ctx.workers, os.path.join(ctx.root, "run_log.txt"))
    return 1 if failed else 0


def stage_select(ctx):
    items = [(NP, INST, day, r["best_chromosome"]) for day in DAYS for r in all_runs(ctx, day)]
    selection.prefill(items, ctx.workers, label="select")
    return 0


def best(runs):
    r, z = selection.select(runs)
    return None if r is None else (np.asarray(r["best_chromosome"], dtype=int), z, r["run"])


def build_group(ctx):
    """Plan sets of the large instance: the paper's (best of 10), best of runs-to, FT-only optima, sequential (iv)."""
    a = argparse.Namespace(workers=ctx.workers, smoke=False, root=None, runs=10, compare_reps=2000,
                           time_limit=ctx.time_limit)
    if ctx.smoke:   # the full extension groups would be re-chosen on the tiny selection set: paper plans only
        plans = {}
    else:
        main = next(g for g in extensions.build_groups(extensions.Ctx(a)) if g["name"] == "main_large")
        plans = {lab: dict(main["plans"][lab]) for lab in LABELS if lab in main["plans"]}
    rows = []
    for day in DAYS:
        runs = all_runs(ctx, day)
        b10 = best([r for r in runs if r["run"] <= 10])
        b_all = best(runs)
        if b_all is None:
            continue
        if ctx.smoke:
            plans.setdefault("joint", {})[day] = b10[0]
        plans.setdefault(f"joint{ctx.last}", {})[day] = b_all[0]
        counts = Counter(plan_key(r["best_chromosome"]) for r in runs)
        inst = instances.get_instance(INST)
        rows.append({"day": common.DAY_NAMES[day], "runs": len(runs),
                     "best10_run": b10[2], "best10_select_obj": round(b10[1], 3),
                     f"best{ctx.last}_run": b_all[2], f"best{ctx.last}_select_obj": round(b_all[1], 3),
                     "same_plan": plan_key(b10[0]) == plan_key(b_all[0]),
                     f"best{ctx.last}_nurses": extensions.plan_text(b_all[0][0], inst.pt_starts),
                     f"best{ctx.last}_physicians": extensions.plan_text(b_all[0][1], inst.pt_starts),
                     f"runs_returning_best{ctx.last}": counts[plan_key(b_all[0])],
                     "runs_returning_best10": counts[plan_key(b10[0])],
                     "distinct_final_plans": len(counts)})
    return {"name": "more_large", "instance": INST, "weights": {}, "reference": "joint", "plans": plans}, rows


def stage_compare(ctx):
    group, rows = build_group(ctx)
    extensions.write_csv(os.path.join(ctx.root, "tables", "runs.csv"), rows)
    own = os.path.join(ctx.root, "compare", "replications")
    os.makedirs(own, exist_ok=True)
    dirs = [own] + ([] if ctx.smoke else [os.path.join(PAPER, "extensions", "compare", "replications")])
    todo, items, queued = [], [], set()
    for label, days in group["plans"].items():
        for day, chrom in days.items():
            chrom = np.asarray(chrom, dtype=int)
            name = f"{INST}__d{day}__{extensions._plan_hash(chrom, INST)}__n{ctx.compare_reps}.npz"
            path = next((os.path.join(d, name) for d in dirs if os.path.exists(os.path.join(d, name))),
                        os.path.join(own, name))
            items.append((group, label, day, chrom, path))
            if not os.path.exists(path) and path not in queued:
                queued.add(path)
                todo.append((INST, {}, day, chrom.tolist(), ctx.compare_reps, extensions.COMPARE_SEED, path))
    print(f"compare: {len(items)} plan-days, {len(todo)} to simulate ({ctx.compare_reps} common replications each)",
          flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=max(1, ctx.workers)) as pool:
        futs = [pool.submit(extensions._evaluate, t) for t in todo]
        for k, fut in enumerate(as_completed(futs), 1):
            fut.result()
            print(f"  compare: {k}/{len(futs)} simulated, {(time.time() - t0) / 60:.1f} min", flush=True)
    extensions.write_compare_tables(ctx, [group], items)
    return 0


def stage_rosters(ctx):
    group, _ = build_group(ctx)
    return extensions.stage_rosters(ctx, groups=[group])


def stage_report(ctx):
    md = extensions._md_table
    t = os.path.join(ctx.root, "tables")
    parts = [f"# More SO-HGASA-SP runs on the large instance (runs 1-{ctx.last})\n",
             "Generated by `Phase1_rerun/review4.py report`. `joint`: the paper's plans (best of runs 1-10, Table 6); "
             f"`joint{ctx.last}`: best of runs 1-{ctx.last}; both chosen on the 2,000 selection replications. "
             "Comparison on the 2,000 comparison replications of Tables 8 and 10 (`vs_ref_*`: paired difference to "
             "`joint`).\n"]
    for title, name in (("Runs per day", "runs.csv"), ("Weekly comparison", "compare_weekly.csv"),
                        ("Daily plans", "compare_daily.csv"), ("Rosters", "rosters.csv")):
        p = os.path.join(t, name)
        if os.path.exists(p):
            rows = list(extensions.csv.DictReader(open(p)))
            if rows:
                parts.append(f"## {title}\n\n" + md(rows, list(rows[0])) + "\n")
    open(os.path.join(ctx.root, "REPORT.md"), "w", encoding="utf-8").write("\n".join(parts))
    print(f"report: {os.path.join(ctx.root, 'REPORT.md')}", flush=True)
    return 0


STAGES = {"check": stage_check, "runs": stage_runs, "select": stage_select, "compare": stage_compare,
          "rosters": stage_rosters, "report": stage_report}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=list(STAGES))
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--runs-to", type=int, default=30, help="last run number (runs 11..runs-to are added)")
    ap.add_argument("--time-limit", type=float, default=3600.0, help="seconds per exact roster model and category")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    sys.exit(STAGES[a.stage](Ctx(a)))


if __name__ == "__main__":
    main()
