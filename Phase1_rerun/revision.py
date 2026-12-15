"""Experiments and checks of the revision of 2026-12 (fix.md in the repository root).

Stages (python Phase1_rerun/revision.py <stage> [--workers N] [--smoke]):
  check          tests of the revision code (tests/test_revision.py) and the selection self-test
  archive        moves every result made with the old part-time start times of the large instance (8, 9, 10, 13,
                 14, 15, 18, 19, 20; the 20:00-23:00 shift breaks the hospital's 07:00-22:00 part-time window) to
                 Phase1_rerun/results/_archive_pt20/ and the rosters of the non-repeating week to
                 Phase2/results/_archive_v2_noncyclic/. Nothing is deleted. Fix 1 and fix 2 of fix.md.
  select         simulates every distinct final plan of the run sets that are compared later on the common
                 selection replications (selection.py), in parallel, so that the comparison stages find them cached
  timing         SO-HGASA and SO-HGASA-SP on the medium and the large instance, 7 days x 10 runs each, in ONE job
                 pool with the four kinds of job interleaved, so that run times are measured under the same machine
                 load (fix 21). The large runs are the paper's main runs (results/nurse_physician/large/); the
                 medium runs go to results/revision/timing_runs/ and must reproduce the paper's medium plans exactly
                 (same seeds), which the tables stage checks.
  service        service measures of the weekly plan sets of the main comparison (share of patients seen within
                 the waiting-time target, mean waits, physician and nurse utilization), fix 4
  decomposition  each weekly plan simulated as one continuous fortnight with the roster's night-shift convention
                 (the night shift of day j covers 22:00-07:00 into day j+1, calendar arrival rates), compared with
                 the sum of the daily objectives of the day-by-day model; also the patients present at 06:00
                 (fixes 7 and 23)
  precision      half-widths of the waiting term and of paired differences between the two best plans of two
                 enumerated cases, as functions of the number of replications (fix 20)
  tables         tables for the manuscript in results/revision/tables/ and results/revision/REPORT.md

Results: Phase1_rerun/results/revision/. Every stage skips finished work.
"""
import argparse
import csv
import glob
import json
import math
import os
import shutil
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import extensions  # noqa: E402
import hgasa  # noqa: E402
import instances  # noqa: E402
import run_phase1  # noqa: E402
import selection  # noqa: E402
from ed_model import EDModel, FT_ORDER, ft_hours_covered, service_levels, summarize  # noqa: E402
from instances import DELAY_ON, WAIT_INCLUDES_REVISIT  # noqa: E402

PAPER = os.path.join(common.HERE, "results")
REV = os.path.join(PAPER, "revision")
ARCHIVE = os.path.join(PAPER, "_archive_pt20")
P2_RESULTS = os.path.join(common.ROOT, "Phase2", "results")
P2_ARCHIVE = os.path.join(P2_RESULTS, "_archive_v2_noncyclic")
NP, PO = "nurse_physician", "physician_only"
DAYS = list(range(7))
BASE_SEED = extensions.BASE_SEED
TAGS = {"baseline": {"seed_fraction": 0.0, "polish": 0}, "enhanced": dict(extensions.ENH)}
SERVICE_SEED, SERVICE_REPS = 20261214, 500
DECOMP_SEED, DECOMP_REPS, DECOMP_WEEKS = 20261215, 2000, 2   # 2,000 fortnights: half-width about 0.5%
PRECISION_SEED = 20261216
PRECISION_CASES = ("joint_medium_0", "ftonly_large_0")
SERVICE_LABELS = ("joint", "ftonly_exact", "ftonly_so", "rule1", "rule2", "seq_opt", "seq_plus1", "joint_exact",
                  "hospital_plus1", "hospital_opt")


class Ctx:
    def __init__(self, a):
        self.workers, self.smoke = a.workers, a.smoke
        self.root = REV + ("_smoke" if a.smoke else "")
        os.makedirs(self.root, exist_ok=True)
        self.service_reps = 20 if a.smoke else SERVICE_REPS
        self.decomp_reps = 4 if a.smoke else DECOMP_REPS
        self.precision_reps = 60 if a.smoke else 1000


def write_csv(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    extensions.write_csv(path, rows)


# =================================================================================================== archive
def _has_pt20(folder):
    """True if a run file below `folder` (a large-instance folder with part-time shifts) was made with the old
    part-time start times: 20 in its recorded start times, or no recorded start times at all (the runs of the paper
    were made before the start times were stored in the result files; every run of the revision stores them)."""
    for path in glob.glob(os.path.join(folder, "**", "day*_run*.json"), recursive=True):
        try:
            r = json.load(open(path))
        except (OSError, ValueError):
            continue
        starts = r.get("pt_starts")
        if starts is None or 20 in starts:
            return True
    return False


def archive_targets():
    """(source, kind) pairs to archive: kind 'move' (folders/files replaced by the revision) or 'copy' (kept in
    place and regenerated, a copy goes to the archive for the record)."""
    out = []
    run_dirs = [os.path.join(PAPER, NP, "large")]
    for base in (os.path.join(PAPER, "extensions", "runs"), os.path.join(PAPER, "review", "runs")):
        for mode in (NP, PO):
            for folder in sorted(glob.glob(os.path.join(base, mode, "large*"))):
                if "__ft" in os.path.basename(folder):      # full-time-only variants have no part-time shift
                    continue
                run_dirs.append(folder)
    out += [(d, "move") for d in run_dirs if os.path.isdir(d) and _has_pt20(d)]
    for sub in ("review/msls_compare", "extensions/rosters", "review/rosters"):
        out.append((os.path.join(PAPER, *sub.split("/")), "move"))
    for f in ("summary_runs.csv", "summary_days.csv", "weekly_plan_medium.csv", "weekly_plan_large.csv",
              "phase2_demand_medium.csv", "phase2_demand_large.csv", "plan_evaluations_results.csv",
              "plan_evaluations_results_alldays.csv", "plan_evaluations_results_alldays_enhanced.csv",
              "extensions/selection/sequential_physicians.json", "extensions/tables", "review/tables",
              "extensions/REPORT.md", "review/REPORT.md"):
        out.append((os.path.join(PAPER, *f.split("/")), "copy"))
    return [(p, k) for p, k in out if os.path.exists(p)]


DONE_LIST = os.path.join(ARCHIVE, "archived_items.txt")


def _archived():
    return set(open(DONE_LIST).read().split("\n")) if os.path.exists(DONE_LIST) else set()


def _mark(item):
    os.makedirs(ARCHIVE, exist_ok=True)
    with open(DONE_LIST, "a") as f:
        f.write(item + "\n")


def stage_archive(ctx):
    """Idempotent: run folders are moved only while they hold runs with the 20:00 start; every other item is
    archived once (archived_items.txt), so starting the stage again never moves results of the revision."""
    if ctx.smoke:
        for p, k in archive_targets():
            print(f"archive (smoke, nothing moved): would {k} {os.path.relpath(p, common.ROOT)}")
        return 0
    done, before = [], _archived()
    for src, kind in archive_targets():
        rel = os.path.relpath(src, PAPER).replace(os.sep, "/")
        is_run_dir = os.path.basename(os.path.dirname(src)) in (NP, PO)
        if not is_run_dir and rel in before:
            continue
        dst = os.path.join(ARCHIVE, os.path.relpath(src, PAPER))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if kind == "copy":
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dst)
        else:
            if os.path.exists(dst):            # an earlier, interrupted archive: merge
                shutil.copytree(src, dst, dirs_exist_ok=True)
                shutil.rmtree(src)
            else:
                shutil.move(src, dst)
        done.append((kind, os.path.relpath(src, common.ROOT)))
        if not is_run_dir:
            _mark(rel)
        print(f"archive: {kind} {os.path.relpath(src, common.ROOT)}", flush=True)
    # Phase 2: results of the model without wrap-around (rerun automatically under the new model version)
    p2 = []
    for sub in ("exact", "hgasa", "variants"):
        src = os.path.join(P2_RESULTS, sub)
        if os.path.isdir(src) and f"Phase2/{sub}" not in before:
            _mark(f"Phase2/{sub}")
            dst = os.path.join(P2_ARCHIVE, sub)
            if os.path.exists(dst):
                shutil.copytree(src, dst, dirs_exist_ok=True)
                shutil.rmtree(src)
            else:
                os.makedirs(P2_ARCHIVE, exist_ok=True)
                shutil.move(src, dst)
            p2.append(sub)
    if "Phase2/csv" not in before:
        for f in glob.glob(os.path.join(P2_RESULTS, "*.csv")):
            os.makedirs(P2_ARCHIVE, exist_ok=True)
            shutil.copy2(f, os.path.join(P2_ARCHIVE, os.path.basename(f)))
        _mark("Phase2/csv")
    os.makedirs(ARCHIVE, exist_ok=True)
    with open(os.path.join(ARCHIVE, "ARCHIVE.md"), "a", encoding="utf-8") as f:
        f.write(f"\n## {time.strftime('%Y-%m-%d %H:%M')}\n\nResults made with the part-time start times 8, 9, 10, 13, "
                "14, 15, 18, 19, 20 of the large instance (the 20:00-23:00 shift breaks the hospital's 07:00-22:00 "
                "part-time window), archived by `revision.py archive`. Moved (replaced by the revision) or copied "
                "(regenerated in place):\n\n" + "".join(f"- {k}: {p}\n" for k, p in done)
                + (f"- Phase 2 folders moved to Phase2/results/_archive_v2_noncyclic: {', '.join(p2)}\n" if p2 else ""))
    print(f"archive: {len(done)} item(s) archived; Phase 2: {p2 or 'nothing to move'}", flush=True)
    return 0


# =================================================================================================== timing
def timing_jobs(ctx):
    """Both versions on both main instances, interleaved: for every (day, run) the four kinds of job follow each
    other, so that at any time the workers run a mix of all four."""
    jobs = []
    roots = {"large": PAPER, "medium": os.path.join(ctx.root, "timing_runs")}
    for day in DAYS:
        for run in range(1, (2 if ctx.smoke else 10) + 1):
            for inst in ("large", "medium"):
                for tag, over in TAGS.items():
                    params = dict(common.BASELINE)
                    params.update(over)
                    if ctx.smoke:
                        params.update(extensions.SMOKE)
                    root = os.path.join(ctx.root, "timing_runs") if ctx.smoke else roots[inst]
                    _, path, _ = run_phase1.out_paths(NP, inst, tag, day, run, root)
                    if os.path.exists(path):
                        continue
                    jobs.append({"mode": NP, "instance": inst, "day": day, "run": run, "tag": tag,
                                 "params": params, "n_eval": 30 if ctx.smoke else 1000, "root": root,
                                 "seed": run_phase1.job_seed(BASE_SEED, NP, inst, day, run, tag)})
    return jobs


def stage_timing(ctx):
    jobs = timing_jobs(ctx)
    print(f"timing: {len(jobs)} run(s) (SO-HGASA and SO-HGASA-SP, medium and large, interleaved) with "
          f"{ctx.workers} worker(s)", flush=True)
    if not jobs:
        return 0
    meta_path = os.path.join(ctx.root, "timing_meta.json")
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {"sessions": []}
    t0 = time.time()
    _, failed = run_phase1.run_jobs(jobs, ctx.workers, os.path.join(ctx.root, "run_log.txt"))
    meta["sessions"].append({"started": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)),
                             "hours": round((time.time() - t0) / 3600, 3), "jobs": len(jobs),
                             "workers": ctx.workers, "host": os.environ.get("COMPUTERNAME", "")})
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=1)
    return 1 if failed else 0


# =================================================================================================== selection
SELECT_SKIP_TAGS = ("msls", "phi", "seedonly", "sens_", "smoke")


def stage_select(ctx):
    """Prefill the selection cache for every run set whose best plan is chosen on common replications."""
    roots = [os.path.join(PAPER, NP), os.path.join(PAPER, "extensions", "runs"), os.path.join(PAPER, "review", "runs"),
             os.path.join(ctx.root, "timing_runs")]
    if ctx.smoke:
        roots = [os.path.join(ctx.root, "timing_runs")]
    items = []
    for root in roots:
        for path in glob.glob(os.path.join(root, "**", "day*_run*.json"), recursive=True):
            if "_archive" in path:
                continue
            r = json.load(open(path))
            if r.get("model") != "wang_aligned_v1" or str(r.get("tag", "")).startswith(SELECT_SKIP_TAGS):
                continue
            starts = r.get("pt_starts")
            if (starts is not None and 20 in starts) or (starts is None and r["instance"].startswith("large")
                                                          and "__ft" not in r["instance"]):
                continue                                   # runs with the old start times are not compared
            items.append((r["mode"], r["instance"], r["day"], r["best_chromosome"]))
    selection.prefill(items, ctx.workers, label="select")
    return 0


# =================================================================================================== service levels
def _service(args):
    instance, day, chrom, reps, seed = args
    inst = instances.get_instance(instance)
    cfg = inst.config(nurses=True)
    nurses, phys = np.asarray(chrom)
    from ed_model import hourly_levels
    p_lv, n_lv = hourly_levels(phys, inst.pt_starts), hourly_levels(nurses, inst.pt_starts)
    acc = {}
    for r in range(reps):
        m = EDModel(cfg, [inst.day_rates(day)], p_lv, n_lv, rng=np.random.default_rng([seed, r])).run()
        for k, v in service_levels(m).items():
            acc[k] = acc.get(k, 0.0) + v
    return instance, day, json.dumps(np.asarray(chrom).tolist()), acc


def stage_service(ctx):
    ectx = _ext_ctx(ctx)
    groups = [g for g in extensions.build_groups(ectx) if g["name"].startswith("main_")]
    todo, items = [], []
    for g in groups:
        for label in SERVICE_LABELS:
            days = g["plans"].get(label, {})
            if len(days) < 7:
                continue
            for day in DAYS:
                items.append((g["name"], label, day, days[day]))
                todo.append((g["instance"], day, days[day].tolist(), ctx.service_reps, SERVICE_SEED))
    uniq = list({(t[0], t[1], json.dumps(t[2])): t for t in todo}.values())
    print(f"service: {len(uniq)} plan-days on {ctx.service_reps} replications", flush=True)
    res = {}
    with ProcessPoolExecutor(max_workers=ctx.workers) as pool:
        for inst, day, key, acc in pool.map(_service, uniq):
            res[(inst, day, key)] = acc
    rows = []
    for g in groups:
        for label in SERVICE_LABELS:
            days = g["plans"].get(label, {})
            if len(days) < 7:
                continue
            tot = {}
            for day in DAYS:
                acc = res[(g["instance"], day, json.dumps(days[day].tolist()))]
                for k, v in acc.items():
                    tot[k] = tot.get(k, 0.0) + v
            n3, n4 = tot["n_cat3"], tot["n_cat4"]
            rows.append({"group": g["name"], "label": label, "reps": ctx.service_reps,
                         "within_target_cat3_pct": round(100 * tot["within_target_cat3"] / n3, 2),
                         "within_target_cat4_pct": round(100 * tot["within_target_cat4"] / n4, 2),
                         "within_target_all_pct": round(100 * (tot["within_target_cat3"] + tot["within_target_cat4"])
                                                        / (n3 + n4), 2),
                         "mean_first_wait_min": round((tot["first_wait_min_cat3"] + tot["first_wait_min_cat4"])
                                                      / (n3 + n4), 2),
                         "mean_first_wait_min_cat3": round(tot["first_wait_min_cat3"] / n3, 2),
                         "mean_total_wait_min": round((tot["total_wait_min_cat3"] + tot["total_wait_min_cat4"])
                                                      / (n3 + n4), 2),
                         "util_physicians_pct": round(100 * tot["busy_physician_h"] / tot["staffed_physician_h"], 1),
                         "util_nurses_pct": round(100 * tot["busy_nurse_h"] / tot["staffed_nurse_h"], 1)})
    write_csv(os.path.join(ctx.root, "tables", "service_levels.csv"), rows)
    return 0


def _ext_ctx(ctx):
    """An extensions.Ctx for reading the plan sets of the main comparison (never the smoke folders)."""
    class A:
        workers, runs, compare_reps, time_limit, root, smoke = ctx.workers, 10, 2000, 3600.0, None, False
    return extensions.Ctx(A)


# =================================================================================================== decomposition
def calendar_levels(week, inst, row):
    """Staff on duty per calendar day and hour for a weekly plan week[d] = [nurse row, physician row], with the
    roster's convention: the night shift of day d covers 22:00-24:00 of day d and 00:00-07:00 of day d+1 (the week
    repeats, so Monday 00:00-07:00 is covered by Sunday's night shift). row 0 = nurses, 1 = physicians."""
    lv = [[0] * 24 for _ in DAYS]
    for d in DAYS:
        vec = np.asarray(week[d])[row]
        for k, name in enumerate(FT_ORDER):
            for h in ft_hours_covered(name):
                if name == "night" and h < 22:          # 00:00-07:00 belongs to the next calendar day
                    lv[(d + 1) % 7][h] += int(vec[k])
                else:
                    lv[d][h] += int(vec[k])
        for i, s in enumerate(inst.pt_starts):
            for h in range(s, s + 3):
                lv[(d + h // 24) % 7][h % 24] += int(vec[3 + i])
    return lv


def _decomp(args):
    instance, week, reps, seed = args
    inst = instances.get_instance(instance)
    cfg = inst.config(nurses=True)
    cfg.calendar_rates = True
    p_lv, n_lv = calendar_levels(week, inst, 1), calendar_levels(week, inst, 0)
    t_start = 24 * 7 * (DECOMP_WEEKS - 1)            # measure the last week; the first is the warm-up
    wtt = {3: cfg.wtt[0] / 60, 4: cfg.wtt[1] / 60}
    w_day, d_day, occ = np.zeros((reps, 7)), np.zeros((reps, 7)), np.zeros((reps, 7))
    for r in range(reps):
        m = EDModel(cfg, inst.rates, p_lv, n_lv, rng=np.random.default_rng([seed, r]), days=7 * DECOMP_WEEKS,
                    occupancy_hours=[6]).run()
        for p in m.patients:
            if p.arrival < t_start:
                continue
            d = int((p.arrival - t_start) // 24)
            first = p.triage_wait + p.first_wait
            w_day[r, d] += first + (p.revisit_wait or 0.0)
            d_day[r, d] += max(first - wtt[p.cat], 0.0)
        occ[r] = m.occupancy[6][7 * (DECOMP_WEEKS - 1): 7 * DECOMP_WEEKS]
    return instance, w_day, d_day, occ


def _daily(args):
    instance, day, chrom, reps, seed = args
    ev = hgasa.Evaluator(NP, instances.get_instance(instance), day, reps, seed)
    w, d = ev.simulate(np.asarray(chrom), reps, seed)
    return instance, day, w, d


def stage_decomposition(ctx):
    ectx = _ext_ctx(ctx)
    groups = {g["name"]: g for g in extensions.build_groups(ectx) if g["name"].startswith("main_")}
    rows = []
    for gname, g in groups.items():
        for label in ("joint", "ftonly_exact"):
            plans = g["plans"].get(label, {})
            if len(plans) < 7:
                continue
            inst = instances.get_instance(g["instance"])
            week = [plans[d] for d in DAYS]
            reps = ctx.decomp_reps
            chunks = [(g["instance"], week, max(1, reps // ctx.workers + 1), DECOMP_SEED + 1000 * k)
                      for k in range(min(ctx.workers, reps))]
            w_parts, d_parts, o_parts = [], [], []
            with ProcessPoolExecutor(max_workers=ctx.workers) as pool:
                for _, w, d, o in pool.map(_decomp, chunks):
                    w_parts.append(w), d_parts.append(d), o_parts.append(o)
                daily = list(pool.map(_daily, [(g["instance"], d, week[d], reps, DECOMP_SEED + 7)
                                               for d in DAYS]))
            w_c, d_c, occ = np.vstack(w_parts)[:reps], np.vstack(d_parts)[:reps], np.vstack(o_parts)[:reps]
            ev = hgasa.Evaluator(NP, inst, 0, 1, 0)
            cost = sum(ev.staffing_cost(week[d])[0] for d in DAYS)
            gw, gd = ev.wait_weights()
            z_c = cost + gw * w_c.sum(axis=1) + gd * d_c.sum(axis=1)
            z_d = cost + sum(gw * daily[d][2] + gd * daily[d][3] for d in DAYS)
            diff = float(z_c.mean() - z_d.mean())
            se = math.sqrt(z_c.var(ddof=1) / len(z_c) + z_d.var(ddof=1) / len(z_d))
            rows.append({"group": gname, "label": label, "weekly_reps": len(z_c), "daily_reps": reps,
                         "continuous_objective": round(float(z_c.mean()), 2),
                         "daily_model_objective": round(float(z_d.mean()), 2),
                         "difference": round(diff, 2), "difference_hw": round(1.96 * se, 2),
                         "difference_pct": round(100 * diff / float(z_d.mean()), 3),
                         "continuous_waiting": round(float(w_c.sum(axis=1).mean()), 2),
                         "daily_model_waiting": round(float(sum(daily[d][2] for d in DAYS).mean()), 2),
                         "patients_at_06_mean": round(float(occ.mean()), 2),
                         "patients_at_06_max_day_mean": round(float(occ.mean(axis=0).max()), 2)})
            print(f"decomposition {gname} {label}: continuous {rows[-1]['continuous_objective']} vs daily "
                  f"{rows[-1]['daily_model_objective']} ({rows[-1]['difference_pct']:+.3f}%), "
                  f"{rows[-1]['patients_at_06_mean']} patients at 06:00", flush=True)
    write_csv(os.path.join(ctx.root, "tables", "decomposition.csv"), rows)
    return 0


# =================================================================================================== precision
def stage_precision(ctx):
    rows = []
    for case in PRECISION_CASES:
        path = os.path.join(PAPER, "extensions", "enum", f"{case}.json")
        if not os.path.exists(path):
            print(f"precision: {case} missing, skipped", flush=True)
            continue
        e = json.load(open(path))
        inst = instances.get_instance(e["instance"])
        a, b = (np.asarray(x["plan"]) for x in e["top_reevaluated"][:2])
        n = ctx.precision_reps
        ev = hgasa.Evaluator(NP, inst, e["day"], n, PRECISION_SEED)
        out = {}
        for name, chrom in (("best", a), ("second", b)):
            w, d = ev.simulate(chrom, n, PRECISION_SEED)
            cost, _ = ev.staffing_cost(chrom)
            out[name] = (cost + w + 3.0 * d, w)
        for k in sorted({min(n, v) for v in (100, 200, 500, 1000)}):
            za, wa = out["best"][0][:k], out["best"][1][:k]
            zb = out["second"][0][:k]
            t = extensions.tcrit(k)
            hw = lambda x: float(t * np.std(x, ddof=1) / math.sqrt(k))  # noqa: E731
            rows.append({"case": case, "reps": k, "objective": round(float(za.mean()), 2),
                         "objective_hw_pct": round(100 * hw(za) / float(za.mean()), 2),
                         "waiting": round(float(wa.mean()), 2),
                         "waiting_hw_pct": round(100 * hw(wa) / float(wa.mean()), 2),
                         "paired_diff": round(float((zb - za).mean()), 3),
                         "paired_diff_hw": round(hw(zb - za), 3),
                         "paired_diff_hw_pct_of_objective": round(100 * hw(zb - za) / float(za.mean()), 3),
                         "unpaired_diff_hw": round(float(t * math.sqrt(np.var(za, ddof=1) / k + np.var(zb, ddof=1) / k)),
                                                   3)})
    write_csv(os.path.join(ctx.root, "tables", "precision.csv"), rows)
    return 0


# =================================================================================================== tables
def _gap_shares():
    """Runs within 0, 0.1, 0.3, 0.5 and 1% of the optimum, per group of enumerated cases and method."""
    import review_experiments as rx
    thr = (0.0, 0.1, 0.3, 0.5, 1.0)
    acc = {}
    for case, spec in rx.A_CASES.items():
        if not spec["enum"] or not os.path.exists(spec["enum"]):
            continue
        e = json.load(open(spec["enum"]))
        z0, opt = e["top_reevaluated"][0]["objective"], e["top_reevaluated"][0]["plan"]
        evp = os.path.join(rx.REVIEW, "msls_eval", f"{case}.json")
        ev = json.load(open(evp))["plans"] if os.path.exists(evp) else {}
        methods = {}
        for x in e["so_hgasa_plans_reevaluated"]:
            name = {"enhanced": "SO-HGASA-SP", "baseline": "SO-HGASA"}.get(x["tag"])
            if name:
                methods.setdefault(name, []).append((x["plan"], x["objective"]))
        for tag in rx.EVAL_TAGS:
            for r in rx.runs_of([rx.REVIEW + "/runs"], spec["mode"], spec["instance"], tag, spec["day"]):
                v = ev.get(json.dumps(r["best_chromosome"]))
                if v is not None:
                    methods.setdefault(tag, []).append((r["best_chromosome"], v["objective"]))
        for name, xs in methods.items():
            a = acc.setdefault((spec["group"], name), {"cases": set(), "runs": 0, "at_plan": 0,
                                                       **{t: 0 for t in thr}})
            a["cases"].add(case)
            a["runs"] += len(xs)
            a["at_plan"] += sum(p == opt for p, _ in xs)
            for t in thr:
                a[t] += sum(100 * (z - z0) / z0 <= t + 1e-9 for _, z in xs)
    rows = []
    for (group, name), a in sorted(acc.items()):
        rows.append({"group": group, "method": name, "cases": len(a["cases"]), "runs": a["runs"],
                     "runs_at_optimal_plan": a["at_plan"],
                     **{f"runs_within_{t:g}pct": a[t] for t in thr[1:]}})
    return rows


def _ablation_main(ctx):
    """SO-HGASA versus SO-HGASA-SP on the main instances: all final plans on the common selection replications;
    times from the timing stage (one job pool, interleaved)."""
    roots = {"large": PAPER, "medium": os.path.join(ctx.root, "timing_runs")}
    rows, repro = [], []
    for inst in ("medium", "large"):
        for tag in TAGS:
            per_day = []
            for d in DAYS:
                rs = extensions.load_runs(roots[inst], NP, inst, tag, d)
                if len(rs) < 10:
                    continue
                zs = [selection.objective(NP, inst, d, r["best_chromosome"]) for r in rs]
                per_day.append({"best": min(zs), "mean": statistics.mean(zs), "sd": statistics.stdev(zs),
                                "runtime": statistics.mean(r["runtime_s"] for r in rs),
                                "plans": statistics.mean(r["unique_evaluations"] for r in rs),
                                "at_best": sum(abs(z - min(zs)) < 1e-9 for z in zs)})
                if inst == "medium":       # the timing runs must reproduce the paper's medium plans
                    old = {r["run"]: r["best_chromosome"] for r in extensions.load_runs(PAPER, NP, inst, tag, d)}
                    repro += [old.get(r["run"]) == r["best_chromosome"] for r in rs]
            if len(per_day) == 7:
                rows.append({"instance": inst, "version": {"baseline": "SO-HGASA", "enhanced": "SO-HGASA-SP"}[tag],
                             "best_week": round(sum(x["best"] for x in per_day), 1),
                             "mean_week": round(sum(x["mean"] for x in per_day), 1),
                             "mean_sd": round(statistics.mean(x["sd"] for x in per_day), 2),
                             "mean_runtime_s": round(statistics.mean(x["runtime"] for x in per_day), 0),
                             "mean_distinct_plans": round(statistics.mean(x["plans"] for x in per_day), 0)})
    return rows, (sum(repro), len(repro))


def stage_tables(ctx):
    tables = os.path.join(ctx.root, "tables")
    os.makedirs(tables, exist_ok=True)
    gaps = _gap_shares()
    write_csv(os.path.join(tables, "gap_shares.csv"), gaps)
    abl, (same, total) = _ablation_main(ctx)
    write_csv(os.path.join(tables, "ablation_main.csv"), abl)
    meta = os.path.join(ctx.root, "timing_meta.json")
    lines = [f"# Revision results\n\nGenerated {time.strftime('%Y-%m-%d %H:%M')}.\n",
             f"\nMedium timing runs that reproduce the paper's medium plans: {same} of {total}.\n",
             f"\nTiming sessions: {json.load(open(meta))['sessions'] if os.path.exists(meta) else 'none'}\n"]
    for name in ("ablation_main", "gap_shares", "service_levels", "decomposition", "precision"):
        p = os.path.join(tables, f"{name}.csv")
        if os.path.exists(p):
            rows = list(csv.DictReader(open(p)))
            lines.append(f"\n## {name}\n\n" + extensions._md_table(rows, list(rows[0].keys()) if rows else []))
    with open(os.path.join(ctx.root, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write("".join(lines))
    print("written", os.path.relpath(os.path.join(ctx.root, "REPORT.md"), common.ROOT))
    return 0


# =================================================================================================== check
def stage_check(ctx):
    import subprocess
    for script in (os.path.join(common.HERE, "tests", "test_revision.py"),):
        code = subprocess.call([sys.executable, script])
        if code:
            print("check: tests FAILED", flush=True)
            return code
    bad = [n for n in ("medium", "large") if any(s + 3 > instances.PT_WINDOW[1] or s < instances.PT_WINDOW[0]
                                                 for s in instances.get_instance(n).pt_starts)]
    if bad:
        print(f"check: part-time shifts outside 07:00-22:00 in {bad}", flush=True)
        return 1
    print("check: revision tests passed; all part-time shifts lie within 07:00-22:00", flush=True)
    return 0


STAGES = {"check": stage_check, "archive": stage_archive, "select": stage_select, "timing": stage_timing,
          "service": stage_service,
          "decomposition": stage_decomposition, "precision": stage_precision, "tables": stage_tables}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=list(STAGES))
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--runs", type=int, default=10, help="accepted for run_all.py; the timing stage uses 10")
    ap.add_argument("--smoke", action="store_true", help="tiny settings; results in results/revision_smoke")
    a = ap.parse_args()
    sys.exit(STAGES[a.stage](Ctx(a)) or 0)


if __name__ == "__main__":
    main()
