"""Additional Phase-1 experiments: optimized full-time-only staffing, sequential (physicians first) planning, load
and cost-weight sensitivity, and their weekly rosters. All runs use the proposed SO-HGASA (load-based seeding and
polishing) with the paper's parameters, 10 runs per case, unless --runs is given.

Stages (python Phase1_rerun/extensions.py <stage> [--workers N] [--runs R] [--smoke]):
  check        quick tests of the new code (instance variants, fixed physician row, bounded evaluation)
  ftonly       SO-HGASA without part-time shifts (instances medium__ft, large__ft), 7 days
  seq_po       physician-only SO-HGASA on the large instance, 7 days (the medium runs exist from the paper)
  seq_select   physician plan of each day for sequential planning: best physician-only plan, chosen among the
               complete-enumeration optimum (medium) and the final plans of all physician-only runs, evaluated on
               5,000 common replications in the physician-only model
  seq_nurse    SO-HGASA with the physician row fixed to that plan (nurses optimized), medium and large, 7 days
  load         SO-HGASA on the large instance (10 rooms, 9 part-time shifts) at 0.5, 0.75, 1.25 and 1.5 times
               its arrival rates, with and without part-time shifts, 7 days
  weights      one-at-a-time grid of the cost weights (alpha, beta, gamma, delta) and the mean triage time on the
               large instance, with and without part-time shifts (alpha: with part-time shifts only, because the
               full-time-only objective does not depend on alpha), 7 days
  compare      evaluates every plan set on the same 2,000 replications per day (common random numbers), stores the
               per-replication results, and writes daily and weekly tables with paired confidence intervals
  hospital     the hospital's actual physician staffing (5/5/3, no part-time shift; Wang et al.) on the large
               instance, with the nurses set by SO-HGASA (physician row fixed), 7 days (revision 2026-12)
  rosters      exact Phase-2 rosters (HiGHS) for every weekly plan set of the comparison
  report       summary tables of all runs and enumerations, and REPORT.md

Revision 2026-12: the final plan of a day is chosen among its runs on common replications (selection.py), and the
caches of the comparison and of the rosters are keyed by the part-time start times and the rostering rule set.

Exact benchmarks are in enumerate_joint.py (cases ftonly, ftonly_load, joint).
Results: Phase1_rerun/results/extensions/ (runs/, selection/, enum/, compare/, rosters/, tables/, REPORT.md).
Finished runs and evaluations are skipped, so every stage can simply be started again after an interruption.
"""
import argparse
import csv
import glob
import hashlib
import json
import math
import os
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import hgasa  # noqa: E402
import instances  # noqa: E402
import run_phase1  # noqa: E402
import selection  # noqa: E402
from ed_model import paid_hours  # noqa: E402

PAPER = os.path.join(common.HERE, "results")
EXT = os.path.join(PAPER, "extensions")
NP, PO = "nurse_physician", "physician_only"
DAYS = list(range(7))
BASE_SEED = 20261107          # same base seed as the paper's runs: run r of a variant sees the patients of run r
ENH = {"seed_fraction": 0.2, "polish": 1}
LOADS = [0.5, 0.75, 1.25, 1.5]
WEIGHT_GRID = ([("alpha", v, False) for v in (1.25, 1.75, 2.0, 2.5, 3.0)]
               + [("beta", v, True) for v in (0.6, 1.0, 1.2)]
               + [("gamma", v, True) for v in (0.5, 2.0)]
               + [("delta", v, True) for v in (1.0, 6.0)]
               + [("triage", v, True) for v in (3.0, 7.0)])
SELECT_SEED, COMPARE_SEED = 20261124, 20261123
HOSPITAL_PHYSICIANS = [5, 5, 3]   # day, evening, night: the hospital's staffing reported by Wang et al. (2025)
SMOKE = dict(population_size=4, num_generation=2, initial_temperature=100.0, final_temperature=50.0,
             cooling_rate=0.5, n_reps=20, polish=0)


class Ctx:
    """Settings of one invocation (normal or smoke)."""

    def __init__(self, a):
        self.workers, self.smoke = a.workers, a.smoke
        self.root = a.root or (EXT + "_smoke" if a.smoke else EXT)
        self.runs_root = os.path.join(self.root, "runs")
        self.runs = 2 if a.smoke else a.runs
        self.n_eval = 30 if a.smoke else 1000
        self.select_reps = 60 if a.smoke else 5000
        self.compare_reps = 40 if a.smoke else a.compare_reps
        self.time_limit = 120 if a.smoke else a.time_limit
        os.makedirs(self.root, exist_ok=True)

    def params(self, **over):
        p = dict(common.BASELINE)
        p.update(ENH)
        if self.smoke:
            p.update(SMOKE)
        p.update(over)
        return p


# ================================================================================================== run helpers
def make_jobs(ctx, mode, instance, tag, params, days=DAYS):
    jobs = []
    for day in days:
        for run in range(1, ctx.runs + 1):
            _, path, _ = run_phase1.out_paths(mode, instance, tag, day, run, ctx.runs_root)
            if os.path.exists(path):
                continue
            jobs.append({"mode": mode, "instance": instance, "day": day, "run": run, "tag": tag, "params": params,
                         "n_eval": ctx.n_eval, "root": ctx.runs_root,
                         "seed": run_phase1.job_seed(BASE_SEED, mode, instance, day, run, tag)})
    return jobs


def execute(ctx, jobs, label):
    jobs.sort(key=run_phase1.estimated_cost, reverse=True)
    print(f"{label}: {len(jobs)} SO-HGASA run(s) to do with {ctx.workers} worker(s); results in {ctx.runs_root}",
          flush=True)
    if not jobs:
        return 0
    os.makedirs(ctx.runs_root, exist_ok=True)
    _, failed = run_phase1.run_jobs(jobs, ctx.workers, os.path.join(ctx.root, "run_log.txt"))
    return failed


def load_runs(root, mode, instance, tag, day):
    out = []
    for path in glob.glob(os.path.join(root, mode, instance, tag, f"day{day}_run*.json")):
        r = json.load(open(path))
        if r.get("model") == "wang_aligned_v1":
            out.append(r)
    return out


def best_run(root, mode, instance, tag, day):
    """Best of the runs of a day: the final plan with the lowest objective on the common selection replications
    (selection.py). Until 2026-12-11 this was the run with the lowest independent re-evaluation."""
    rs = load_runs(root, mode, instance, tag, day)
    return selection.select(rs)[0] if rs else None


def weight_setting(param, value):
    """(instance suffix, weights dict, tag) of one cost-weight / triage setting."""
    if param == "triage":
        return f"__tri{value:g}", {}, "enhanced"
    if param == "nurse_share":
        return f"__ns{value:g}", {}, "enhanced"
    return "", {param: value}, f"w_{param}{value:g}"


# ================================================================================================== run stages
def stage_ftonly(ctx):
    jobs = []
    for inst in ("medium", "large"):
        jobs += make_jobs(ctx, NP, f"{inst}__ft", "enhanced", ctx.params())
    return execute(ctx, jobs, "ftonly")


def stage_seq_po(ctx):
    return execute(ctx, make_jobs(ctx, PO, "large", "enhanced", ctx.params()), "seq_po")


def stage_load(ctx):
    jobs = []
    for x in LOADS:
        for suffix in ("", "__ft"):
            jobs += make_jobs(ctx, NP, f"large__L{x:g}{suffix}", "enhanced", ctx.params())
    return execute(ctx, jobs, "load")


def stage_weights(ctx):
    jobs = []
    for param, value, with_ft in WEIGHT_GRID:
        suffix, weights, tag = weight_setting(param, value)
        jobs += make_jobs(ctx, NP, f"large{suffix}", tag, ctx.params(**weights))
        if with_ft:
            jobs += make_jobs(ctx, NP, f"large{suffix}__ft", tag, ctx.params(**weights))
    return execute(ctx, jobs, "weights")


def _reeval_po(args):
    instance, day, plan, reps, seed = args
    ev = hgasa.Evaluator(PO, instances.get_instance(instance), day, reps, seed)
    r = ev.reevaluate(np.asarray(plan), reps, seed)
    return instance, day, plan, r["objective"], r["objective_hw"], r["waiting"], r["delay"]


def stage_seq_select(ctx):
    """Physician plan of each day for sequential planning (physicians planned first, without nurses)."""
    cands = {}
    for inst in ("medium", "large"):
        for day in DAYS:
            plans = set()
            enum = os.path.join(PAPER, "enumeration", f"medium_po_{day}.json")
            if inst == "medium" and os.path.exists(enum):
                plans.add(tuple(json.load(open(enum))["top_reevaluated"][0]["plan"]))
            for root in (PAPER, ctx.runs_root):
                for r in load_runs(root, PO, inst, "enhanced", day):
                    plans.add(tuple(r["best_chromosome"]))
            if plans:
                cands[(inst, day)] = sorted(plans)
    missing = [k for k in ((i, d) for i in ("medium", "large") for d in DAYS) if k not in cands]
    if missing:
        print(f"seq_select: no physician-only plans yet for {missing}; run seq_po first", flush=True)
    args = [(inst, day, list(p), ctx.select_reps, SELECT_SEED) for (inst, day), ps in cands.items() for p in ps]
    print(f"seq_select: evaluating {len(args)} physician-only plans on {ctx.select_reps} common replications",
          flush=True)
    res = {}
    with ProcessPoolExecutor(max_workers=ctx.workers) as pool:
        for inst, day, plan, z, hw, w, d in pool.map(_reeval_po, args):
            res.setdefault(inst, {}).setdefault(str(day), []).append(
                {"plan": plan, "objective": round(z, 4), "objective_hw": round(hw, 4), "waiting": round(w, 4),
                 "delay": round(d, 4)})
    out = {}
    for inst, days in res.items():
        out[inst] = {}
        for day, rows in days.items():
            rows.sort(key=lambda x: x["objective"])
            out[inst][day] = {"plan": rows[0]["plan"], "objective": rows[0]["objective"],
                              "objective_hw": rows[0]["objective_hw"], "candidates": rows,
                              "reps": ctx.select_reps, "seed": SELECT_SEED}
            print(f"  {inst} {common.DAY_NAMES[int(day)]}: physicians {rows[0]['plan']} "
                  f"Z_po={rows[0]['objective']:.2f} (from {len(rows)} candidates)", flush=True)
    path = os.path.join(ctx.root, "selection", "sequential_physicians.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print("written", path)
    return 0 if not missing else 1


def sequential_physicians(ctx):
    path = os.path.join(ctx.root, "selection", "sequential_physicians.json")
    return json.load(open(path)) if os.path.exists(path) else {}


def hospital_physicians(inst):
    """The hospital's physician row (5/5/3, no part-time shift) in the gene layout of `inst`."""
    return HOSPITAL_PHYSICIANS + [0] * inst.num_parttime_shifts


def stage_hospital(ctx):
    """Nurses optimized by SO-HGASA for the hospital's physician staffing, large instance, 7 days."""
    inst = instances.get_instance("large")
    return execute(ctx, make_jobs(ctx, NP, "large", "hospital_nurse",
                                  ctx.params(fixed_physicians=hospital_physicians(inst))), "hospital")


def stage_seq_nurse(ctx):
    sel = sequential_physicians(ctx)
    if not sel:
        print("seq_nurse: run seq_select first", flush=True)
        return 1
    jobs = []
    for inst, days in sel.items():
        for day, s in days.items():
            jobs += make_jobs(ctx, NP, inst, "seq_nurse", ctx.params(fixed_physicians=s["plan"]), days=[int(day)])
    return execute(ctx, jobs, "seq_nurse")


# ================================================================================================== plan sets
def to_instance(chrom, from_starts, inst):
    """Map a two-row plan to the gene layout of `inst` (part-time genes matched by start time)."""
    c = np.asarray(chrom, dtype=int)
    out = np.zeros((2, 3 + inst.num_parttime_shifts), dtype=int)
    out[:, :3] = c[:, :3]
    for i, s in enumerate(from_starts):
        if c[:, 3 + i].any():
            if s not in inst.pt_starts:
                raise ValueError(f"part-time start {s} not available in {inst.name}")
            out[:, 3 + inst.pt_starts.index(s)] = c[:, 3 + i]
    return out


def strip_pt(chrom):
    c = np.asarray(chrom, dtype=int).copy()
    c[:, 3:] = 0
    return c


def sequential_nurse_rules(phys, inst, day):
    """Nurse rows for a given physician row: equal to the physicians, one extra nurse per FT shift, and a
    workload rule (FT nurses = ceil(peak offered nurse load / 0.8), at least the physicians; PT nurses = PT
    physicians). The last uses the offered load of the seeding procedure (Section 5.2)."""
    p = np.asarray(phys, dtype=int)
    equal = p.copy()
    plus1 = p.copy()
    plus1[:3] += 1
    _, a_nurse = hgasa.offered_load(NP, inst, day)
    from ed_model import FT_ORDER, ft_hours_covered
    load = p.copy()
    for k, name in enumerate(FT_ORDER):
        load[k] = max(int(p[k]), math.ceil(max(a_nurse[h] for h in ft_hours_covered(name)) / 0.8 - 1e-9))
    return {"seq_equal": np.array([equal, p]), "seq_plus1": np.array([plus1, p]), "seq_load": np.array([load, p])}


def build_groups(ctx):
    """Plan sets to compare: {name, instance, weights, reference, plans: {label: {day: chrom}}}."""
    groups = []
    ext_runs = ctx.runs_root
    sel = sequential_physicians(ctx)

    def best(root, mode, instance, tag, day):
        r = best_run(root, mode, instance, tag, day)
        return None if r is None else (np.asarray(r["best_chromosome"]), instances.get_instance(instance).pt_starts)

    def enum_opt(case):
        path = os.path.join(ctx.root, "enum", f"{case}.json")
        if not os.path.exists(path):
            return None
        r = json.load(open(path))
        return np.asarray(r["top_reevaluated"][0]["plan"]), r["pt_starts"]

    for name in ("medium", "large"):
        inst = instances.get_instance(name)
        plans = {}

        def put(label, day, item):
            if item is not None:
                chrom, starts = item
                plans.setdefault(label, {})[day] = to_instance(chrom, starts, inst)

        for day in DAYS:
            joint = best(PAPER, NP, name, "enhanced", day)
            put("joint", day, joint)
            if joint is not None:
                put("rule1", day, (strip_pt(joint[0]), joint[1]))
                put("rule2", day, (strip_pt(joint[0]) + np.array([[1, 1, 1] + [0] * (len(joint[1]))] * 2), joint[1]))
            put("ftonly_so", day, best(ext_runs, NP, f"{name}__ft", "enhanced", day))
            put("ftonly_exact", day, enum_opt(f"ftonly_{name}_{day}"))
            s = sel.get(name, {}).get(str(day))
            if s is not None:
                for label, chrom in sequential_nurse_rules(s["plan"], inst, day).items():
                    put(label, day, (chrom, inst.pt_starts))
            put("seq_opt", day, best(ext_runs, NP, name, "seq_nurse", day))
            put("joint_exact", day, enum_opt(f"joint_medium_{day}") if name == "medium" else None)
            if name == "large":   # the hospital's actual physician staffing, nurses by a rule or by SO-HGASA
                hp = np.array(hospital_physicians(inst))
                hn = hp.copy()
                hn[:3] += 1
                put("hospital_plus1", day, (np.array([hn, hp]), inst.pt_starts))
                put("hospital_opt", day, best(ext_runs, NP, name, "hospital_nurse", day))
        groups.append({"name": f"main_{name}", "instance": name, "weights": {}, "reference": "joint",
                       "plans": plans})

    for x in LOADS:
        iname = f"large__L{x:g}"
        inst = instances.get_instance(iname)
        plans = {}
        for day in DAYS:
            for label, item in (("pt", best(ext_runs, NP, iname, "enhanced", day)),
                                ("ftonly_so", best(ext_runs, NP, f"{iname}__ft", "enhanced", day)),
                                ("ftonly_exact", enum_opt(f"ftonly_L{x:g}_{day}"))):
                if item is not None:
                    plans.setdefault(label, {})[day] = to_instance(item[0], item[1], inst)
            if "pt" in plans and day in plans["pt"]:
                plans.setdefault("rule1", {})[day] = strip_pt(plans["pt"][day])
            if x == 0.5:   # the medium instance has the same rates: its plans show the effect of rooms and PT menu
                for label, item in (("medium_joint", best(PAPER, NP, "medium", "enhanced", day)),
                                    ("medium_ftonly", best(ext_runs, NP, "medium__ft", "enhanced", day))):
                    if item is not None:
                        plans.setdefault(label, {})[day] = to_instance(item[0], item[1], inst)
        groups.append({"name": f"load_L{x:g}", "instance": iname, "weights": {}, "reference": "pt", "plans": plans})

    for param, value, with_ft in WEIGHT_GRID:
        suffix, weights, tag = weight_setting(param, value)
        iname = f"large{suffix}"
        inst = instances.get_instance(iname)
        plans = {}
        for day in DAYS:
            ft_item = (best(ext_runs, NP, f"{iname}__ft", tag, day) if with_ft
                       else best(ext_runs, NP, "large__ft", "enhanced", day))
            for label, item in (("pt", best(ext_runs, NP, iname, tag, day)), ("ftonly_so", ft_item),
                                ("paper_joint", best(PAPER, NP, "large", "enhanced", day))):
                if item is not None:
                    plans.setdefault(label, {})[day] = to_instance(item[0], item[1], inst)
            if "pt" in plans and day in plans["pt"]:
                plans.setdefault("rule1", {})[day] = strip_pt(plans["pt"][day])
        groups.append({"name": f"w_{param}{value:g}", "instance": iname, "weights": weights, "reference": "pt",
                       "plans": plans})
    return groups


# ================================================================================================== compare
def _plan_hash(chrom, instance=None):
    """Cache key of a plan. With `instance`, the part-time start times are part of the key (revision 2026-12),
    so an evaluation made for another set of start times is never reused."""
    blob = np.asarray(chrom, dtype=int).tobytes()
    if instance is not None:
        blob += json.dumps(list(instances.get_instance(instance).pt_starts)).encode()
    return hashlib.sha1(blob).hexdigest()[:12]


def _evaluate(args):
    instance, weights, day, chrom, reps, seed, path = args
    inst = instances.get_instance(instance)
    ev = hgasa.Evaluator(NP, inst, day, reps, seed, weights=weights or None)
    t0 = time.perf_counter()
    waits, delays = ev.simulate(np.asarray(chrom), reps, seed)
    np.savez_compressed(path + ".tmp.npz", waits=waits.astype(np.float64), delays=delays.astype(np.float64),
                        chrom=np.asarray(chrom), seed=seed, reps=reps)
    os.replace(path + ".tmp.npz", path)
    return path, time.perf_counter() - t0


def plan_text(row, starts):
    ft = "/".join(str(int(v)) for v in row[:3])
    pt = [str(starts[i]) for i, v in enumerate(row[3:]) for _ in range(int(v))]
    return ft + (" + {" + ", ".join(pt) + "}" if pt else "")


def tcrit(n):
    from scipy import stats
    return float(stats.t.ppf(0.975, n - 1))


def stage_compare(ctx):
    groups = build_groups(ctx)
    cache = os.path.join(ctx.root, "compare", "replications")
    os.makedirs(cache, exist_ok=True)
    todo, items, queued = [], [], set()
    for g in groups:
        inst = instances.get_instance(g["instance"])
        ops = hgasa.Operators(NP, inst)
        # waiting and delay do not depend on the weights, so the cache key is instance, day and plan
        for label, days in g["plans"].items():
            for day, chrom in days.items():
                if not ops.valid(chrom):
                    print(f"  WARNING {g['name']} {label} day{day}: plan {chrom.tolist()} violates (3)-(6)", flush=True)
                path = os.path.join(cache, f"{g['instance']}__d{day}__{_plan_hash(chrom, g['instance'])}"
                                           f"__n{ctx.compare_reps}.npz")
                items.append((g, label, day, chrom, path))
                if not os.path.exists(path) and path not in queued:
                    queued.add(path)
                    todo.append((g["instance"], {}, day, chrom.tolist(), ctx.compare_reps, COMPARE_SEED, path))
    print(f"compare: {len(items)} plan-days in {len(groups)} groups, {len(todo)} to simulate "
          f"({ctx.compare_reps} common replications each)", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=ctx.workers) as pool:
        futs = [pool.submit(_evaluate, t) for t in todo]
        for k, fut in enumerate(as_completed(futs), 1):
            fut.result()
            if k % 50 == 0 or k == len(futs):
                print(f"  compare: {k}/{len(futs)} simulated, {(time.time() - t0) / 60:.1f} min", flush=True)
    write_compare_tables(ctx, groups, items)
    return 0


def write_compare_tables(ctx, groups, items):
    tables = os.path.join(ctx.root, "tables")
    os.makedirs(tables, exist_ok=True)
    per = {}   # (group, label) -> {day: dict with per-replication objective etc.}
    daily = []
    for g, label, day, chrom, path in items:
        inst = instances.get_instance(g["instance"])
        ev = hgasa.Evaluator(NP, inst, day, ctx.compare_reps, COMPARE_SEED, weights=g["weights"] or None)
        dat = np.load(path)
        waits, delays = dat["waits"], dat["delays"]
        cost, hours = ev.staffing_cost(chrom)
        gw, gd = ev.wait_weights()
        z = cost + gw * waits + gd * delays
        n = len(z)
        t = tcrit(n)
        hw = lambda a: float(t * np.std(a, ddof=1) / math.sqrt(n))  # noqa: E731
        per.setdefault((g["name"], label), {})[day] = {"z": z, "w": waits, "d": delays, "cost": cost,
                                                     "paid": sum(hours), "chrom": chrom}
        daily.append({"group": g["name"], "instance": g["instance"], "weights": json.dumps(g["weights"]),
                      "label": label, "day": common.DAY_NAMES[day], "nurses": plan_text(chrom[0], inst.pt_starts),
                      "physicians": plan_text(chrom[1], inst.pt_starts), "paid_hours": sum(hours),
                      "pt_hours": hours[1] + hours[3], "staffing_cost": round(cost, 3),
                      "waiting_h": round(float(waits.mean()), 3), "waiting_hw": round(hw(waits), 3),
                      "delay_h": round(float(delays.mean()), 3), "delay_hw": round(hw(delays), 3),
                      "objective": round(float(z.mean()), 3), "objective_hw": round(hw(z), 3), "reps": n})
    write_csv(os.path.join(tables, "compare_daily.csv"), daily)

    weekly, pairs = [], []
    for g in groups:
        labels = [lab for lab in g["plans"] if (g["name"], lab) in per]
        full = {lab: per[(g["name"], lab)] for lab in labels if len(per[(g["name"], lab)]) == 7}
        for lab, days in full.items():
            zw = sum(days[d]["z"] for d in DAYS)
            ww = sum(days[d]["w"] for d in DAYS)
            n = len(zw)
            t = tcrit(n)
            row = {"group": g["name"], "label": lab, "paid_hours": sum(days[d]["paid"] for d in DAYS),
                   "staffing_cost": round(sum(days[d]["cost"] for d in DAYS), 3),
                   "waiting_h": round(float(ww.mean()), 3), "waiting_hw": round(t * float(np.std(ww, ddof=1)) / math.sqrt(n), 3),
                   "delay_h": round(float(sum(days[d]["d"] for d in DAYS).mean()), 3),
                   "objective": round(float(zw.mean()), 3),
                   "objective_hw": round(t * float(np.std(zw, ddof=1)) / math.sqrt(n), 3),
                   "pt_days": sum(int(days[d]["chrom"][:, 3:].sum() > 0) for d in DAYS)}
            ref = full.get(g["reference"])
            if ref is not None:
                diff = zw - sum(ref[d]["z"] for d in DAYS)
                row.update(_diff_fields(diff, float(sum(ref[d]["z"] for d in DAYS).mean()), "vs_ref"))
            weekly.append(row)
        names = list(full)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                for scope, days in [("week", DAYS)] + [(common.DAY_NAMES[d], [d]) for d in DAYS]:
                    za = sum(full[a][d]["z"] for d in days)
                    zb = sum(full[b][d]["z"] for d in days)
                    wa = sum(full[a][d]["w"] for d in days)
                    wb = sum(full[b][d]["w"] for d in days)
                    pa = sum(full[a][d]["paid"] for d in days)
                    pb = sum(full[b][d]["paid"] for d in days)
                    row = {"group": g["name"], "a": a, "b": b, "scope": scope, "paid_hours_a_minus_b": pa - pb}
                    row.update(_diff_fields(za - zb, float(zb.mean()), "objective"))
                    row.update(_diff_fields(wa - wb, float(wb.mean()), "waiting"))
                    pairs.append(row)
    write_csv(os.path.join(tables, "compare_weekly.csv"), weekly)
    write_csv(os.path.join(tables, "compare_pairs.csv"), pairs)


def _diff_fields(diff, base_mean, prefix):
    from scipy import stats
    n = len(diff)
    m = float(diff.mean())
    sd = float(np.std(diff, ddof=1))
    hw = tcrit(n) * sd / math.sqrt(n)
    p = float(stats.ttest_1samp(diff, 0.0).pvalue) if sd > 0 else (0.0 if m != 0 else 1.0)
    return {f"{prefix}_diff": round(m, 3), f"{prefix}_diff_hw": round(hw, 3),
            f"{prefix}_diff_pct": round(100 * m / base_mean, 3) if base_mean else "",
            f"{prefix}_p_value": float(f"{p:.3g}")}


def write_csv(path, rows):
    if not rows:
        print("  (no rows for", os.path.basename(path) + ")")
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print("written", os.path.relpath(path, common.ROOT), f"({len(rows)} rows)")


# ================================================================================================== rosters
def roster_rules_tag():
    """Rule set of the exact rosters (Phase-2 model version and the repeating-week default)."""
    sys.path.insert(0, os.path.join(common.ROOT, "Phase2"))
    import ssp_model
    from run_phase2 import MODEL_VERSION
    return f"{MODEL_VERSION}|cyclic={ssp_model.CYCLIC_DEFAULT}"


def _solve_roster(args):
    name, demand_path, category, time_limit = args
    sys.path.insert(0, os.path.join(common.ROOT, "Phase2"))
    import ssp_milp
    import ssp_model
    cats = ssp_model.load_instance(name, path=demand_path)
    res = ssp_milp.solve_category(cats[category], time_limit=time_limit)
    res.pop("roster", None)
    return name, category, res


def stage_rosters(ctx, groups=None):
    """Exact rosters of the plan sets of `groups` (default: build_groups(ctx)); used by review_experiments.py too."""
    groups = build_groups(ctx) if groups is None else groups
    folder = os.path.join(ctx.root, "rosters")
    os.makedirs(os.path.join(folder, "demand"), exist_ok=True)
    jobs, by_digest = [], {}
    for g in groups:
        inst = instances.get_instance(g["instance"])
        for label, days in g["plans"].items():
            if len(days) < 7:
                continue
            rows = []
            for d in DAYS:
                row = {"day": common.DAY_NAMES[d]}
                for group, vec in (("nurse", days[d][0]), ("physician", days[d][1])):
                    for k, sname in enumerate(["day", "evening", "night"]):
                        row[f"{group}_FT_{sname}"] = int(vec[k])
                    for i, s in enumerate(inst.pt_starts):
                        row[f"{group}_PT_{s}"] = int(vec[3 + i])
                rows.append(row)
            name = f"{g['name']}__{label}"
            path = os.path.join(folder, "demand", f"{name}.csv")
            text = ",".join(rows[0]) + "\n" + "\n".join(",".join(str(v) for v in r.values()) for r in rows) + "\n"
            # the rostering rule set is part of the key, so rosters solved under other rules are not reused
            digest = hashlib.sha1((text + roster_rules_tag()).encode()).hexdigest()[:12]
            out = os.path.join(folder, f"{name}.json")
            if os.path.exists(out) and json.load(open(out)).get("demand_hash") == digest:
                continue
            with open(path, "w", newline="") as f:
                f.write(text)
            if digest in by_digest:            # identical weekly demand already queued: solve once
                by_digest[digest].append(out)
                continue
            by_digest[digest] = [out]
            for cat in ("nurse", "physician"):
                jobs.append((name, path, cat, ctx.time_limit, digest))
    print(f"rosters: {len(jobs) // 2} distinct weekly plan set(s) to roster (exact model, {ctx.time_limit:.0f} s per "
          f"category)", flush=True)
    results = {}
    with ProcessPoolExecutor(max_workers=max(1, min(ctx.workers, 24))) as pool:
        futs = {pool.submit(_solve_roster, j[:4]): j for j in jobs}
        for fut in as_completed(futs):
            name, cat, res = fut.result()
            digest = futs[fut][4]
            results.setdefault(digest, {})[cat] = res
            print(f"  {name} {cat}: {res['objective']} ({res['status']}, LB {res['lower_bound']}, "
                  f"{res['runtime_s']:.0f} s)", flush=True)
            if all(c in results[digest] for c in ("nurse", "physician")):
                for out in by_digest[digest]:
                    with open(out, "w") as f:
                        json.dump({"name": os.path.basename(out)[:-5], "demand_hash": digest,
                                   "nurse": results[digest]["nurse"], "physician": results[digest]["physician"]},
                                  f, indent=1)
    rows = []
    for path in sorted(glob.glob(os.path.join(folder, "*.json"))):
        r = json.load(open(path))
        group, label = r["name"].split("__", 1)
        n, p = r["nurse"], r["physician"]
        optimal = all(x["status"] == "Optimal" or x["objective"] == x["lower_bound"] for x in (n, p))
        rows.append({"group": group, "label": label, "nurses": n["objective"], "physicians": p["objective"],
                     "total": (n["objective"] or 0) + (p["objective"] or 0),
                     "lower_bound": n["lower_bound"] + p["lower_bound"], "proven_optimal": optimal,
                     "status": f"{n['status']} / {p['status']}", "runtime_s": round(n["runtime_s"] + p["runtime_s"], 1)})
    write_csv(os.path.join(ctx.root, "tables", "rosters.csv"), rows)
    return 0


# ================================================================================================== report
def runs_summary(ctx):
    rows = []
    for path in glob.glob(os.path.join(ctx.runs_root, "*", "*", "*", "day*_run*.json")):
        r = json.load(open(path))
        rows.append(r)
    groups = {}
    for r in rows:
        groups.setdefault((r["mode"], r["instance"], r["tag"], r["day"]), []).append(r)
    out = []
    for key in sorted(groups):
        rs = groups[key]
        zs = [r["reevaluation"]["objective"] for r in rs]
        b, zb = selection.select(rs)
        out.append({"mode": key[0], "instance": key[1], "tag": key[2], "day": common.DAY_NAMES[key[3]],
                    "runs": len(rs), "best_run": b["run"], "best_plan": json.dumps(b["best_chromosome"]),
                    "best_objective_common": round(zb, 3),
                    "best_objective": round(min(zs), 3), "best_objective_hw": round(b["reevaluation"]["objective_hw"], 3),
                    "mean_objective": round(statistics.mean(zs), 3),
                    "sd_objective": round(statistics.stdev(zs), 3) if len(zs) > 1 else "",
                    "distinct_final_plans": len({json.dumps(r["best_chromosome"]) for r in rs}),
                    "mean_runtime_s": round(statistics.mean(r["runtime_s"] for r in rs), 1),
                    "weights": json.dumps(b.get("weights", {})),
                    "fixed_physicians": json.dumps(b["params"].get("fixed_physicians"))})
    write_csv(os.path.join(ctx.root, "tables", "runs_summary.csv"), out)
    return out


def enum_summary(ctx):
    out = []
    for path in sorted(glob.glob(os.path.join(ctx.root, "enum", "*.json"))):
        r = json.load(open(path))
        opt = r["top_reevaluated"][0]
        so = r["so_hgasa_plans_reevaluated"]
        by_tag = {}
        for x in so:
            by_tag.setdefault(x["tag"], []).append(x)
        for tag, xs in sorted(by_tag.items()) or [("-", [])]:
            zs = [x["objective"] for x in xs]
            row = {"case": r["case"], "instance": r["instance"], "day": common.DAY_NAMES[r["day"]], "so_tag": tag,
                   "optimum_nurses": json.dumps(opt["plan"][0]), "optimum_physicians": json.dumps(opt["plan"][1]),
                   "optimum": opt["objective"], "optimum_hw": opt["objective_hw"],
                   "feasible_plans": r["feasible_plans"], "simulated_plans": r["simulated_plans"],
                   "stopped_early": r["stopped_early"], "complete_estimates": r["complete_estimates"],
                   "caps": json.dumps(r["caps"]), "caps_touched": json.dumps([k for k, v in r["optimum_at_cap"].items() if v]),
                   "runtime_h": r["runtime_h"]}
            if zs:
                row.update({"so_runs": len(zs), "so_best": min(zs), "so_mean": round(statistics.mean(zs), 4),
                            "gap_best_pct": round(100 * (min(zs) - opt["objective"]) / opt["objective"], 3),
                            "gap_mean_pct": round(100 * (statistics.mean(zs) - opt["objective"]) / opt["objective"], 3),
                            "runs_at_optimum_plan": sum(x["plan"] == opt["plan"] for x in xs)})
            out.append(row)
    write_csv(os.path.join(ctx.root, "tables", "enum_summary.csv"), out)
    return out


def _md_table(rows, cols):
    if not rows:
        return "_no results yet_\n"
    head = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
    return head + "".join("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |\n" for r in rows)


def stage_report(ctx):
    runs = runs_summary(ctx)
    enum = enum_summary(ctx)
    tables = os.path.join(ctx.root, "tables")

    def read(name):
        p = os.path.join(tables, name)
        return list(csv.DictReader(open(p))) if os.path.exists(p) else []

    weekly, rosters = read("compare_weekly.csv"), read("rosters.csv")
    roster_of = {(r["group"], r["label"]): r for r in rosters}
    for r in weekly:
        ro = roster_of.get((r["group"], r["label"]))
        r["roster"] = f"{ro['total']} ({ro['nurses']}+{ro['physicians']})" if ro else ""
    root = os.path.relpath(ctx.root, common.ROOT).replace(os.sep, "/")   # no machine paths in tracked files
    lines = [f"# Extension experiments: summary\n\nGenerated {time.strftime('%Y-%m-%d %H:%M')} from {root}.\n",
             "Weekly sums over the seven days, each plan evaluated on the same "
             f"{ctx.compare_reps} replications per day (common random numbers). `vs_ref_diff` is the paired "
             "difference of the weekly objective to the reference plan of the group (joint SO-HGASA plan in the main "
             "groups, the SO-HGASA plan with part-time shifts in the load and weight groups), with its 95% half-width "
             "and p-value. Roster: exact Phase-2 head count (nurses + physicians).\n"]
    cols = ["label", "paid_hours", "waiting_h", "objective", "objective_hw", "vs_ref_diff", "vs_ref_diff_hw",
            "vs_ref_diff_pct", "vs_ref_p_value", "pt_days", "roster"]
    for prefix, title in (("main_", "1-2. Main instances: joint, full-time-only and sequential plans"),
                          ("load_", "3. Load at fixed rooms (10) and part-time menu (9 shifts)"),
                          ("w_", "4. Cost weights and triage time (large instance)")):
        lines.append(f"\n## {title}\n")
        for gname in dict.fromkeys(r["group"] for r in weekly if r["group"].startswith(prefix)):
            lines.append(f"\n### {gname}\n\n" + _md_table([r for r in weekly if r["group"] == gname], cols))
    lines.append("\n## Exact enumeration (complete estimates on 500 common replications; optimum re-evaluated on "
                 "5,000)\n\n")
    lines.append(_md_table(enum, ["case", "so_tag", "optimum_nurses", "optimum_physicians", "optimum", "optimum_hw",
                                  "so_best", "so_mean", "gap_mean_pct", "runs_at_optimum_plan", "so_runs",
                                  "caps_touched", "simulated_plans", "runtime_h"]))
    lines.append(f"\n## Runs\n\n{len(runs)} (instance, setting, day) groups; see tables/runs_summary.csv.\n")
    path = os.path.join(ctx.root, "REPORT.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(lines))
    print("written", os.path.relpath(path, common.ROOT))
    return 0


# ================================================================================================== check
def stage_check(ctx):
    """Fast tests of the new code paths, then a tiny end-to-end run of each run type."""
    import subprocess
    test = os.path.join(common.HERE, "tests", "test_extensions.py")
    code = subprocess.call([sys.executable, test])
    if code:
        print("check: tests FAILED", flush=True)
        return code
    missing = []
    for inst in ("medium", "large"):
        for d in DAYS:
            if not load_runs(PAPER, NP, inst, "enhanced", d):
                missing.append(f"results/{NP}/{inst}/enhanced day{d}")
            if inst == "medium" and not load_runs(PAPER, PO, inst, "enhanced", d):
                missing.append(f"results/{PO}/medium/enhanced day{d}")
    for d in DAYS:
        if not os.path.exists(os.path.join(PAPER, "enumeration", f"medium_po_{d}.json")):
            missing.append(f"results/enumeration/medium_po_{d}.json")
    if missing:
        print("check: the paper's results needed by the comparison are missing:\n  " + "\n  ".join(missing), flush=True)
        return 1
    print("check: tests passed and the paper's results are present", flush=True)
    return 0


STAGES = {"check": stage_check, "ftonly": stage_ftonly, "seq_po": stage_seq_po, "seq_select": stage_seq_select,
          "seq_nurse": stage_seq_nurse, "hospital": stage_hospital, "load": stage_load, "weights": stage_weights,
          "compare": stage_compare, "rosters": stage_rosters, "report": stage_report}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=list(STAGES))
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--compare-reps", type=int, default=2000)
    ap.add_argument("--time-limit", type=float, default=3600.0, help="seconds per exact roster model and category")
    ap.add_argument("--root", default=None, help="results folder (default results/extensions)")
    ap.add_argument("--smoke", action="store_true", help="tiny settings, results in results/extensions_smoke")
    a = ap.parse_args()
    ctx = Ctx(a)
    sys.exit(STAGES[a.stage](ctx) or 0)


if __name__ == "__main__":
    main()
