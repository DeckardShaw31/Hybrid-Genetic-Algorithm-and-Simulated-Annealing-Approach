"""Experiments requested by the pre-submission review of 2026-11-30 (see REVIEW_EXPERIMENTS.md).

A. Does the GA/SA part of SO-HGASA matter? A multi-start local search (MSLS) without GA and SA: best-improvement
   local search over the +/-1 neighbourhood of the polishing step, restarted from new starting plans until it has
   simulated as many distinct plans as the paired SO-HGASA run (same seed, so the same simulated patients and the
   same budget). Starting plans are the load-based seeds of SO-HGASA ("msls") or random feasible plans
   ("msls_random"). The final plans are evaluated on the common replications of the complete enumeration of each
   case (5,000 replications, the seed of the enumeration), so their gaps to the optimum are directly comparable
   with the gaps of SO-HGASA in Table 4 of the manuscript and Tables D.5-D.8 of its online supplement.
B. Joint versus sequential planning when nurses cost more or work more: beta in {1.2, 2.0} and a mean triage time of
   7 minutes, on the medium and the large instance. Joint plans: SO-HGASA with part-time shifts (runs of the weight
   block are reused where they exist). Sequential plans: the physician plan of the physician-only model
   (results/extensions/selection/sequential_physicians.json) with the nurses set by SO-HGASA (physician row fixed)
   or by the three rules of the paper. All plans of a setting are evaluated on the same 2,000 replications per
   day, as in Table 10 of the manuscript, and rostered exactly.

Stages (python Phase1_rerun/review_experiments.py <stage> [--workers N] [--runs R] [--smoke]):
  check        tests of the new code and a check that every input file exists; reproduces one enumeration value
  msls         experiment A with load-based starting plans
  msls_random  experiment A with random starting plans
  msls_eval    evaluates the MSLS final plans on the enumeration replications; tables/baseline_ls*.csv
  phi          A3: SO-HGASA-SP with seed share phi in PHI_VALUES (default --cases po,joint), same seeds as the
               paper's runs; msls_eval then evaluates the final plans (tables/phi_sensitivity.csv)
  seedonly     revision 2026-12: load-based seeding without polishing (phi = 0.2, polish = 0) on the same cases,
               which completes the 2 x 2 design seeding x polishing with SO-HGASA (neither), phi = 0 (polishing
               only) and SO-HGASA-SP (both); msls_eval then evaluates the final plans
  msls_compare A2, cases without an exact optimum (--cases large_pt,loadpt): MSLS and SO-HGASA-SP final plans on
               5,000 common replications per day; tables/baseline_ls_nopt*.csv
  seq_joint    experiment B: joint SO-HGASA runs that do not exist yet
  seq_nurse    experiment B: SO-HGASA with the physician row fixed to the physician-only plan
  seq_compare  experiment B: evaluation on 2,000 common replications per day; tables/compare_*.csv
  seq_rosters  experiment B: exact Phase-2 rosters of every weekly plan set; tables/rosters.csv
  report       REPORT.md with all tables

Results: Phase1_rerun/results/review/ (runs/, msls_eval/, compare/, rosters/, tables/, REPORT.md). The results of
the paper and of the extension experiments are only read. Every stage skips finished work, so it can be started
again after an interruption.
"""
import argparse
import csv
import glob
import json
import math
import os
import random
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

PAPER = os.path.join(common.HERE, "results")
EXT = os.path.join(PAPER, "extensions")
EXT_RUNS = os.path.join(EXT, "runs")
REVIEW = os.path.join(PAPER, "review")
NP, PO = "nurse_physician", "physician_only"
DAYS = list(range(7))
BASE_SEED = extensions.BASE_SEED            # run r of every method sees the simulated patients of the paper's run r
MSLS_TAGS = {"msls": "seeded", "msls_random": "random"}
# A3: seed share phi of SO-HGASA-SP (polishing on); phi = 0.2 is the manuscript's value (tag enhanced)
PHI_VALUES = (0.0, 0.1, 0.4, 0.6, 1.0)
PHI_DEFAULT = "po,joint"                     # cases of A3 when --cases is not given


def phi_tag(phi):
    return f"phi{phi:g}"


SEEDONLY_TAG = "seedonly"                    # seeding without polishing (revision 2026-12)
EVAL_TAGS = list(MSLS_TAGS) + [phi_tag(v) for v in PHI_VALUES] + [SEEDONLY_TAG]   # evaluated by msls_eval
MAX_SEEDS = 100                              # load-based starting plans generated per MSLS run
SMOKE_BUDGET = 12

# ------------------------------------------------------------------------------------------- experiment A cases
A_CASES = {}
for _name, _inst in (("wang_base", "wang_base"), ("wang_high", "wang_high"), ("wang_problem2", "wang_problem2")):
    A_CASES[_name] = dict(mode=PO, instance=_inst, day=0, enum=os.path.join(PAPER, "enumeration", f"{_name}.json"),
                          group="po")
for _d in DAYS:
    A_CASES[f"medium_po_{_d}"] = dict(mode=PO, instance="medium", day=_d, group="po",
                                      enum=os.path.join(PAPER, "enumeration", f"medium_po_{_d}.json"))
for _inst in ("medium", "large"):
    for _d in DAYS:
        A_CASES[f"ftonly_{_inst}_{_d}"] = dict(mode=NP, instance=f"{_inst}__ft", day=_d, group="ftonly",
                                               enum=os.path.join(EXT, "enum", f"ftonly_{_inst}_{_d}.json"))
for _d in DAYS:
    A_CASES[f"joint_medium_{_d}"] = dict(mode=NP, instance="medium", day=_d, group="joint",
                                         enum=os.path.join(EXT, "enum", f"joint_medium_{_d}.json"))
for _x in extensions.LOADS:
    for _d in DAYS:
        A_CASES[f"ftonly_L{_x:g}_{_d}"] = dict(mode=NP, instance=f"large__L{_x:g}__ft", day=_d, group="load",
                                               enum=os.path.join(EXT, "enum", f"ftonly_L{_x:g}_{_d}.json"))
# Cases without an exact optimum (A2): the large instance with part-time shifts at its actual load and at the four
# load factors. MSLS is compared with the SO-HGASA-SP runs on common replications (stage msls_compare).
for _d in DAYS:
    A_CASES[f"large_pt_{_d}"] = dict(mode=NP, instance="large", day=_d, group="large_pt", enum=None)
for _x in extensions.LOADS:
    for _d in DAYS:
        A_CASES[f"L{_x:g}_pt_{_d}"] = dict(mode=NP, instance=f"large__L{_x:g}", day=_d, group="loadpt", enum=None)
A_GROUPS = {g: [c for c, s in A_CASES.items() if s["group"] == g]
            for g in ("po", "ftonly", "joint", "load", "large_pt", "loadpt")}
A_DEFAULT = "po,ftonly,joint"
A_SMOKE = ["wang_base", "medium_po_0", "ftonly_medium_0", "joint_medium_0"]
NOPT_SEED, NOPT_REPS = 20261203, 5000   # common replications of the A2 comparison

# ------------------------------------------------------------------------------------------- experiment B settings
SEQ_SETTINGS = [("beta", 2.0), ("beta", 1.2), ("triage", 7.0)]
SEQ_INSTANCES = ("medium", "large")
# revision 2026-12: the nurse is needed for half of each consultation instead of all of it (Assumption 2a),
# medium instance only. Supervisor review of 2026-12-16: shares 0.5-0.9 on both instances, to find the share from
# which joint planning lowers the objective (the medium runs with share 0.5 exist and are skipped).
NURSE_SHARES = (0.5, 0.6, 0.7, 0.8, 0.9)
SEQ_SETTINGS_EXTRA = {inst: [("nurse_share", x) for x in NURSE_SHARES] for inst in ("medium", "large")}


def seq_tag(param, value):
    return f"seq_nurse_{param}{value:g}"


# =================================================================================================== context
class Ctx:
    """Settings of one invocation (normal or smoke). Attribute names follow extensions.Ctx, so the comparison and
    roster functions of extensions.py can be reused with this results folder."""

    def __init__(self, a):
        self.workers, self.smoke = a.workers, a.smoke
        self.root = a.root or (REVIEW + "_smoke" if a.smoke else REVIEW)
        self.runs_root = os.path.join(self.root, "runs")
        self.runs = 2 if a.smoke else a.runs
        self.n_eval = 30 if a.smoke else 1000
        self.compare_reps = 40 if a.smoke else a.compare_reps
        self.time_limit = 120 if a.smoke else a.time_limit
        self.final_reps = 40 if a.smoke else None          # None: the enumeration's own number (5,000)
        names = expand_cases(a.cases)
        if a.smoke:   # one case per requested group
            names = A_SMOKE if a.cases == A_DEFAULT else [
                next(c for c in names if A_CASES[c]["group"] == g)
                for g in dict.fromkeys(A_CASES[c]["group"] for c in names)]
        self.cases = names
        # where existing runs are looked up: the extension runs (normal mode only) and this folder
        self.run_roots = ([] if a.smoke else [EXT_RUNS, PAPER]) + [self.runs_root]
        os.makedirs(self.root, exist_ok=True)

    def params(self, **over):
        p = dict(common.BASELINE)
        p.update(extensions.ENH)
        if self.smoke:
            p.update(extensions.SMOKE)
        p.update(over)
        return p


def expand_cases(text):
    out = []
    for name in (t.strip() for t in text.split(",") if t.strip()):
        if name == "all":                     # every enumerated case
            out += [c for c, s in A_CASES.items() if s["enum"]]
        else:
            out += A_GROUPS.get(name, [name])
    unknown = [c for c in out if c not in A_CASES]
    if unknown:
        sys.exit(f"unknown case(s) {unknown}; groups: {sorted(A_GROUPS)} or 'all'")
    return list(dict.fromkeys(out))


def write_csv(path, rows):
    extensions.write_csv(path, rows)


def find_run(roots, mode, instance, tag, day, run):
    for root in roots:
        path = run_phase1.out_paths(mode, instance, tag, day, run, root)[1]
        if os.path.exists(path):
            return path
    return None


def runs_of(roots, mode, instance, tag, day):
    """All finished runs of (mode, instance, tag, day) in the given roots, one per run number."""
    out = {}
    for root in roots:
        for r in extensions.load_runs(root, mode, instance, tag, day):
            out.setdefault(r["run"], r)
    return [out[k] for k in sorted(out)]


# =================================================================================================== experiment A
def local_search(ev, ops, x, sx, ex, budget, max_passes=100):
    """Best-improvement local search over the +/-1 neighbourhood of the polishing step (every gene of every row,
    feasible plans only). Stops at a local optimum, or as soon as the next plan to simulate would exceed `budget`
    distinct simulated plans (plans already in the run's cache cost nothing). The improving plan found so far in an
    interrupted pass is kept. Returns (plan, objective, elements, passes, moves, budget_exhausted)."""
    x = np.asarray(x).copy()
    passes = moves = 0
    exhausted = False
    while passes < max_passes:
        passes += 1
        cand = None
        for idx in np.ndindex(x.shape):
            if exhausted:
                break
            for step in (-1, 1):
                c = x.copy()
                c[idx] += step
                if not ops.valid(c):
                    continue
                if np.asarray(c).tobytes() not in ev.cache and len(ev.cache) >= budget:
                    exhausted = True
                    break
                s, e = ev(c)
                if s < sx - 1e-9 and (cand is None or s < cand[1]):
                    cand = (c, s, list(e))
        if cand is not None:
            x, sx, ex = cand
            moves += 1
        if exhausted or cand is None:
            break
    return x, sx, ex, passes, moves, exhausted


def run_msls(mode, inst, day, params, job_seed, budget, starts="seeded", n_eval=1000):
    """One multi-start local search run with a budget of `budget` distinct simulated plans."""
    random.seed(job_seed)
    np.random.seed(job_seed % (2 ** 32))
    crn_seed = int(job_seed)
    weights = {k: params[k] for k in ("alpha", "beta", "gamma", "delta") if k in params}
    ev = hgasa.Evaluator(mode, inst, day, params["n_reps"], crn_seed, weights=weights or None)
    ops = hgasa.Operators(mode, inst)
    t0 = time.perf_counter()
    seeds = hgasa.load_based_seeds(mode, inst, day, ops, MAX_SEEDS) if starts == "seeded" else []
    best, trace, n_start, idle = None, [], 0, 0
    while len(ev.cache) < budget and idle < 1000:
        start = np.asarray(seeds[n_start]) if n_start < len(seeds) else np.asarray(ops.random_feasible())
        n_start += 1
        before = len(ev.cache)
        s, e = ev(start)
        x, sx, ex, passes, moves, exhausted = local_search(ev, ops, start, s, e, budget)
        trace.append({"start": n_start, "seeded": n_start <= len(seeds), "start_objective": round(s, 4),
                      "local_objective": round(sx, 4), "passes": passes, "moves": moves,
                      "new_plans": len(ev.cache) - before, "budget_exhausted": exhausted})
        idle = idle + 1 if len(ev.cache) == before else 0
        if best is None or sx < best[1]:
            best = (x.copy(), sx, list(ex))
    runtime = time.perf_counter() - t0
    reeval = ev.reevaluate(best[0], n_eval, crn_seed + 1_000_003)
    return {"mode": mode, "instance": inst.name, "day": day, "params": params, "job_seed": int(job_seed),
            "model": "wang_aligned_v1", "method": "msls", "starts": starts, "budget": int(budget),
            "best_chromosome": np.asarray(best[0]).tolist(), "best_objective_crn": best[1],
            "best_elements_crn": best[2], "unique_evaluations": len(ev.cache), "cache_hits": ev.hits,
            "local_searches": len(trace), "seeded_starts": sum(t["seeded"] for t in trace),
            "seeds_available": len(seeds), "trace": trace,
            "weights": dict(ev.w) if mode == NP else dict(hgasa.WEIGHTS_PO),
            "pt_starts": list(inst.pt_starts), "rooms": inst.rooms,
            "runtime_s": runtime, "simulation_s": ev.sim_seconds, "reevaluation": reeval}


def run_msls_job(job):
    """Worker entry point: one MSLS run, written atomically in the run layout of run_phase1."""
    inst = instances.get_instance(job["instance"])
    res = run_msls(job["mode"], inst, job["day"], job["params"], job["seed"], job["budget"], job["starts"],
                   job["n_eval"])
    res.update({"tag": job["tag"], "run": job["run"], "day_name": common.DAY_NAMES[job["day"]],
                "budget_source": job["budget_source"], "finished_at": time.strftime("%Y-%m-%d %H:%M:%S")})
    folder, path, _ = run_phase1.out_paths(job["mode"], job["instance"], job["tag"], job["day"], job["run"],
                                           job["root"])
    os.makedirs(folder, exist_ok=True)
    with open(path + ".tmp", "w") as f:
        json.dump(res, f, indent=1)
    os.replace(path + ".tmp", path)
    return job, res


def paired_budget(ctx, mode, instance, day, run):
    """Distinct plans simulated by the paired SO-HGASA run (proposed version, same seed), or None."""
    if ctx.smoke:
        return SMOKE_BUDGET, "smoke"
    path = find_run([PAPER, EXT_RUNS], mode, instance, "enhanced", day, run)
    if path is None:
        return None, None
    return int(json.load(open(path))["unique_evaluations"]), os.path.relpath(path, common.ROOT).replace(os.sep, "/")


def msls_jobs(ctx, tag):
    jobs, missing = [], []
    params = ctx.params()
    for case in ctx.cases:
        spec = A_CASES[case]
        for run in range(1, ctx.runs + 1):
            if find_run([ctx.runs_root], spec["mode"], spec["instance"], tag, spec["day"], run):
                continue
            budget, source = paired_budget(ctx, spec["mode"], spec["instance"], spec["day"], run)
            if budget is None:
                missing.append(f"{case} run {run}")
                continue
            jobs.append({"case": case, "mode": spec["mode"], "instance": spec["instance"], "day": spec["day"],
                         "run": run, "tag": tag, "starts": MSLS_TAGS[tag], "params": params, "budget": budget,
                         "budget_source": source, "n_eval": ctx.n_eval, "root": ctx.runs_root,
                         "seed": run_phase1.job_seed(BASE_SEED, spec["mode"], spec["instance"], spec["day"], run,
                                                     tag)})
    return jobs, missing


def _msls_cost(job):
    factor = run_phase1.INSTANCE_COST.get(instances.base_name(job["instance"]), 1.0)
    for mod in job["instance"].split(instances.VARIANT_SEP)[1:]:
        if mod.startswith("L"):
            factor *= float(mod[1:]) ** 1.5
    return job["budget"] * factor * (2.0 if job["starts"] == "random" else 1.0)


def run_pool(jobs, worker, workers, log_path, describe):
    """Process pool, longest jobs first; logs one line per finished job and continues after failures."""
    jobs = sorted(jobs, key=_msls_cost, reverse=True)
    t0, done, failed = time.time(), 0, 0
    with ProcessPoolExecutor(max_workers=workers) as pool, open(log_path, "a") as log:
        futures = {pool.submit(worker, j): j for j in jobs}
        for fut in as_completed(futures):
            j = futures[fut]
            try:
                _, res = fut.result()
            except Exception as exc:   # retried on the next start
                failed += 1
                line = f"[{time.strftime('%H:%M:%S')}] FAILED {describe(j)}: {type(exc).__name__}: {exc}"
                print(line, flush=True)
                log.write(line + "\n")
                continue
            done += 1
            eta = (time.time() - t0) / done * (len(jobs) - done)
            line = (f"[{time.strftime('%H:%M:%S')}] {done}/{len(jobs)} {describe(j)}: "
                    f"Z={res['reevaluation']['objective']:.2f}, plan={res['best_chromosome']}, "
                    f"{res['unique_evaluations']} plans, {res['local_searches']} starts, "
                    f"{res['runtime_s'] / 60:.1f} min; ETA {eta / 3600:.1f} h")
            print(line, flush=True)
            log.write(line + "\n")
            log.flush()
    print(f"finished: {done} run(s) done, {failed} failed, {(time.time() - t0) / 3600:.2f} h", flush=True)
    return failed


def _stage_msls(ctx, tag):
    jobs, missing = msls_jobs(ctx, tag)
    if missing:
        print(f"{tag}: no paired SO-HGASA run (budget) for {len(missing)} job(s), skipped: {missing[:10]}", flush=True)
    print(f"{tag}: {len(jobs)} run(s) to do with {ctx.workers} worker(s); results in {ctx.runs_root}", flush=True)
    if not jobs:
        return 1 if missing else 0
    failed = run_pool(jobs, run_msls_job, ctx.workers, os.path.join(ctx.root, "run_log.txt"),
                      lambda j: f"{j['tag']} {j['case']} run{j['run']}")
    return 1 if (failed or missing) else 0


def stage_msls(ctx):
    return _stage_msls(ctx, "msls")


def stage_msls_random(ctx):
    return _stage_msls(ctx, "msls_random")


def phi_jobs(ctx):
    """SO-HGASA-SP runs with seed share phi (polishing on), paired with the paper's runs through the seed."""
    jobs = []
    for case in ctx.cases:
        spec = A_CASES[case]
        if not spec["enum"]:
            continue
        for phi in PHI_VALUES:
            tag = phi_tag(phi)
            params = ctx.params(seed_fraction=phi)
            for run in range(1, ctx.runs + 1):
                if find_run([ctx.runs_root], spec["mode"], spec["instance"], tag, spec["day"], run):
                    continue
                jobs.append({"mode": spec["mode"], "instance": spec["instance"], "day": spec["day"], "run": run,
                             "tag": tag, "params": params, "n_eval": ctx.n_eval, "root": ctx.runs_root,
                             "seed": run_phase1.job_seed(BASE_SEED, spec["mode"], spec["instance"], spec["day"],
                                                         run, tag)})
    return jobs


def seedonly_jobs(ctx):
    """Load-based seeding (phi = 0.2) without polishing, paired with the paper's runs through the seed."""
    jobs = []
    params = ctx.params(seed_fraction=0.2, polish=0)
    for case in ctx.cases:
        spec = A_CASES[case]
        if not spec["enum"]:
            continue
        for run in range(1, ctx.runs + 1):
            if find_run([ctx.runs_root], spec["mode"], spec["instance"], SEEDONLY_TAG, spec["day"], run):
                continue
            jobs.append({"mode": spec["mode"], "instance": spec["instance"], "day": spec["day"], "run": run,
                         "tag": SEEDONLY_TAG, "params": params, "n_eval": ctx.n_eval, "root": ctx.runs_root,
                         "seed": run_phase1.job_seed(BASE_SEED, spec["mode"], spec["instance"], spec["day"], run,
                                                     SEEDONLY_TAG)})
    return jobs


def stage_seedonly(ctx):
    jobs = seedonly_jobs(ctx)
    jobs.sort(key=run_phase1.estimated_cost, reverse=True)
    print(f"seedonly: {len(jobs)} run(s) with seeding and without polishing, {ctx.workers} worker(s)", flush=True)
    if not jobs:
        return 0
    os.makedirs(ctx.runs_root, exist_ok=True)
    _, failed = run_phase1.run_jobs(jobs, ctx.workers, os.path.join(ctx.root, "run_log.txt"))
    return 1 if failed else 0


def stage_phi(ctx):
    jobs = phi_jobs(ctx)
    jobs.sort(key=run_phase1.estimated_cost, reverse=True)
    print(f"phi: {len(jobs)} SO-HGASA-SP run(s) for phi in {PHI_VALUES} with {ctx.workers} worker(s); results in "
          f"{ctx.runs_root}", flush=True)
    if not jobs:
        return 0
    os.makedirs(ctx.runs_root, exist_ok=True)
    _, failed = run_phase1.run_jobs(jobs, ctx.workers, os.path.join(ctx.root, "run_log.txt"))
    return 1 if failed else 0


def phi_rows(groups):
    """Rows of tables/phi_sensitivity.csv: one per group of cases and value of phi (0.2 = the paper's runs)."""
    label = {phi_tag(v): v for v in PHI_VALUES}
    with_phi = {g["group"] for g in groups if g["method"] in label}
    label["so_hgasa"] = 0.2
    out = []
    for g in groups:
        if g["method"] in label and g["group"] in with_phi:
            out.append(dict(phi=label[g["method"]], **g))
    out.sort(key=lambda r: (r["group"], r["phi"]))
    return out


def _reeval(args):
    mode, instance, day, plan, reps, seed = args
    ev = hgasa.Evaluator(mode, instances.get_instance(instance), day, 1, seed)
    r = ev.reevaluate(np.asarray(plan), reps, seed)
    return json.dumps(plan), round(r["objective"], 4), round(r["objective_hw"], 4)


def enum_eval_settings(ctx, enum):
    """(replications, seed) of the final evaluations of an enumeration file (seed + 7 in both enumeration codes)."""
    return (ctx.final_reps or int(enum["final_reps"])), int(enum["seed"]) + 7


def stage_msls_eval(ctx):
    """Evaluate the final plans of every MSLS run on the common replications of the case's enumeration."""
    out_dir = os.path.join(ctx.root, "msls_eval")
    os.makedirs(out_dir, exist_ok=True)
    todo, store, queued = [], {}, set()
    for case in ctx.cases:
        spec = A_CASES[case]
        if not spec["enum"]:                  # no exact optimum: see stage msls_compare
            continue
        if not os.path.exists(spec["enum"]):
            print(f"msls_eval: {case}: enumeration file missing, skipped", flush=True)
            continue
        enum = json.load(open(spec["enum"]))
        reps, seed = enum_eval_settings(ctx, enum)
        path = os.path.join(out_dir, f"{case}.json")
        st = json.load(open(path)) if os.path.exists(path) else {}
        if st.get("reps") != reps or st.get("seed") != seed:
            st = {"case": case, "reps": reps, "seed": seed, "plans": {}}
        store[case] = st
        plans = [enum["top_reevaluated"][0]["plan"]]          # the optimum: reproduces the enumeration's value
        for tag in EVAL_TAGS:
            plans += [r["best_chromosome"] for r in runs_of([ctx.runs_root], spec["mode"], spec["instance"], tag,
                                                            spec["day"])]
        for p in plans:
            key = json.dumps(p)
            if key not in st["plans"] and (case, key) not in queued:
                queued.add((case, key))
                todo.append((case, key, (spec["mode"], spec["instance"], spec["day"], p, reps, seed)))
    print(f"msls_eval: {len(todo)} plan evaluation(s) to do", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=ctx.workers) as pool:
        futs = {pool.submit(_reeval, t[2]): t for t in todo}
        for k, fut in enumerate(as_completed(futs), 1):
            case, key, _ = futs[fut]
            _, z, hw = fut.result()
            store[case]["plans"][key] = {"objective": z, "objective_hw": hw}
            if k % 20 == 0 or k == len(futs):
                for c, st in store.items():
                    with open(os.path.join(out_dir, f"{c}.json"), "w") as f:
                        json.dump(st, f, indent=1)
                print(f"  msls_eval: {k}/{len(futs)}, {(time.time() - t0) / 60:.1f} min", flush=True)
    for c, st in store.items():
        with open(os.path.join(out_dir, f"{c}.json"), "w") as f:
            json.dump(st, f, indent=1)
    rows, groups = baseline_tables(ctx, store)
    return 0 if rows else 1


def _so_runs_info(mode, instance, tag, day):
    rs = runs_of([PAPER, EXT_RUNS], mode, instance, tag, day)
    return ({r["run"]: r for r in rs})


def baseline_tables(ctx, store):
    """tables/baseline_ls.csv (one row per case and method) and tables/baseline_ls_groups.csv."""
    rows = []
    for case in ctx.cases:
        spec = A_CASES[case]
        if case not in store or not spec["enum"] or not os.path.exists(spec["enum"]):
            continue
        enum = json.load(open(spec["enum"]))
        opt = enum["top_reevaluated"][0]
        st = store[case]
        check = st["plans"].get(json.dumps(opt["plan"]))
        if check is None:
            continue
        reproduced = abs(check["objective"] - opt["objective"]) <= 2e-3
        # Each method is compared with the optimum evaluated in the same way and rounded alike: the manuscript's
        # runs with the value stored in the enumeration file, the MSLS runs with the re-evaluation done here (equal
        # up to rounding when `reproduced`; in smoke mode both use the few replications of the smoke settings).
        methods = {}
        for x in enum["so_hgasa_plans_reevaluated"]:
            name = {"enhanced": "so_hgasa", "baseline": "so_hgasa_basic"}.get(x["tag"])
            if name and not ctx.smoke:
                methods.setdefault(name, (opt["objective"], []))[1].append((x["run"], x["plan"], x["objective"]))
        for tag in EVAL_TAGS:
            for r in runs_of([ctx.runs_root], spec["mode"], spec["instance"], tag, spec["day"]):
                v = st["plans"].get(json.dumps(r["best_chromosome"]))
                if v is not None:
                    methods.setdefault(tag, (check["objective"], []))[1].append(
                        (r["run"], r["best_chromosome"], v["objective"]))
        so_info = {t: _so_runs_info(spec["mode"], spec["instance"], t, spec["day"]) for t in ("enhanced", "baseline")}
        for name, (z_opt, xs) in methods.items():
            gaps = [100 * (z - z_opt) / z_opt for _, _, z in xs]
            at_opt = [p == opt["plan"] for _, p, _ in xs]
            if name in EVAL_TAGS:
                info = {r["run"]: r for r in runs_of([ctx.runs_root], spec["mode"], spec["instance"], name,
                                                     spec["day"])}
            else:
                info = so_info["enhanced" if name == "so_hgasa" else "baseline"]
            runs = [info[run] for run, _, _ in xs if run in info]
            rows.append({"case": case, "group": spec["group"], "method": name, "runs": len(xs),
                         "optimum": z_opt, "optimum_reproduced": reproduced,
                         "best_gap_pct": round(min(gaps), 3), "mean_gap_pct": round(statistics.mean(gaps), 3),
                         "max_gap_pct": round(max(gaps), 3),
                         "runs_at_optimum_plan": sum(at_opt),
                         "best_run_optimal": int(any(at_opt) or min(gaps) <= 1e-6),
                         "mean_distinct_plans": round(statistics.mean(r["unique_evaluations"] for r in runs), 1)
                         if runs else "",
                         "mean_runtime_s": round(statistics.mean(r["runtime_s"] for r in runs), 1) if runs else "",
                         "mean_starts": round(statistics.mean(r["local_searches"] for r in runs), 2)
                         if runs and "local_searches" in runs[0] else "",
                         "mean_seeded": round(statistics.mean(r["seeded"] for r in runs), 1)
                         if runs and "seeded" in runs[0] else ""})
    tables = os.path.join(ctx.root, "tables")
    os.makedirs(tables, exist_ok=True)
    write_csv(os.path.join(tables, "baseline_ls.csv"), rows)
    groups = []
    for g in dict.fromkeys(r["group"] for r in rows):
        for m in dict.fromkeys(r["method"] for r in rows if r["group"] == g):
            rs = [r for r in rows if r["group"] == g and r["method"] == m]
            groups.append({"group": g, "method": m, "cases": len(rs),
                           "cases_best_run_optimal": sum(r["best_run_optimal"] for r in rs),
                           "runs_at_optimum_plan": sum(r["runs_at_optimum_plan"] for r in rs),
                           "runs": sum(r["runs"] for r in rs),
                           "max_best_gap_pct": max(r["best_gap_pct"] for r in rs),
                           "max_mean_gap_pct": max(r["mean_gap_pct"] for r in rs),
                           "avg_mean_gap_pct": round(statistics.mean(r["mean_gap_pct"] for r in rs), 3),
                           "worst_run_gap_pct": max(r["max_gap_pct"] for r in rs),
                           "mean_seeded": round(statistics.mean(r["mean_seeded"] for r in rs), 1)
                           if all(r["mean_seeded"] != "" for r in rs) else ""})
    write_csv(os.path.join(tables, "baseline_ls_groups.csv"), groups)
    write_csv(os.path.join(tables, "phi_sensitivity.csv"), phi_rows(groups))
    return rows, groups


# =================================================================================================== experiment A2
def _eval_np(args):
    instance, day, plan, reps, seed = args
    ev = hgasa.Evaluator(NP, instances.get_instance(instance), day, 1, seed)
    r = ev.reevaluate(np.asarray(plan), reps, seed)
    return round(r["objective"], 4), round(r["objective_hw"], 4)


def nopt_row(case, group, so_runs, ms_runs, plans):
    """Compare the final plans of the SO-HGASA-SP runs (`so_runs`) and the MSLS runs (`ms_runs`) of one case on common
    replications. `plans` maps json.dumps(plan) -> {"objective": ...}. The best-known plan is the best final plan of
    either method. Run r of both methods uses the same seed and budget, so run-wise differences are paired."""
    z = lambda r: plans[json.dumps(r["best_chromosome"])]["objective"]   # noqa: E731
    allz = [z(r) for r in so_runs + ms_runs]
    best_known = min(allz)
    bk_plans = {json.dumps(r["best_chromosome"]) for r in so_runs + ms_runs if z(r) == best_known}
    row = {"case": case, "group": group, "best_known": best_known}
    for name, rs in (("so_sp", so_runs), ("msls", ms_runs)):
        zs = [z(r) for r in rs]
        row.update({f"{name}_runs": len(rs), f"{name}_best": min(zs), f"{name}_mean": round(statistics.mean(zs), 4),
                    f"{name}_best_gap_pct": round(100 * (min(zs) - best_known) / best_known, 3),
                    f"{name}_mean_gap_pct": round(100 * (statistics.mean(zs) - best_known) / best_known, 3),
                    f"{name}_runs_at_best_known": sum(json.dumps(r["best_chromosome"]) in bk_plans for r in rs),
                    f"{name}_distinct_plans": round(statistics.mean(r["unique_evaluations"] for r in rs), 1)})
    so_by = {r["run"]: z(r) for r in so_runs}
    diffs = [z(r) - so_by[r["run"]] for r in ms_runs if r["run"] in so_by]
    row.update({"paired_runs": len(diffs), "msls_minus_so_mean": round(statistics.mean(diffs), 4) if diffs else "",
                "msls_better": sum(d < -1e-9 for d in diffs), "equal": sum(abs(d) <= 1e-9 for d in diffs),
                "msls_worse": sum(d > 1e-9 for d in diffs)})
    return row


def nopt_groups(rows):
    """Per group: days on which each method's best run is the best-known plan, runs at it, mean gaps, and the weekly
    (or all-day) sum of the best run of each method relative to the sum of the best-known values."""
    out = []
    for g in dict.fromkeys(r["group"] for r in rows):
        rs = [r for r in rows if r["group"] == g]
        bk = sum(r["best_known"] for r in rs)
        row = {"group": g, "days": len(rs), "best_known_sum": round(bk, 2)}
        for m in ("so_sp", "msls"):
            row.update({f"{m}_days_best_known": sum(r[f"{m}_best_gap_pct"] <= 1e-9 for r in rs),
                        f"{m}_runs_at_best_known": sum(r[f"{m}_runs_at_best_known"] for r in rs),
                        f"{m}_runs": sum(r[f"{m}_runs"] for r in rs),
                        f"{m}_sum_best_gap_pct": round(100 * (sum(r[f"{m}_best"] for r in rs) - bk) / bk, 3),
                        f"{m}_avg_mean_gap_pct": round(statistics.mean(r[f"{m}_mean_gap_pct"] for r in rs), 3),
                        f"{m}_max_mean_gap_pct": max(r[f"{m}_mean_gap_pct"] for r in rs)})
        row.update({"paired_runs": sum(r["paired_runs"] for r in rs),
                    "msls_better": sum(r["msls_better"] for r in rs), "equal": sum(r["equal"] for r in rs),
                    "msls_worse": sum(r["msls_worse"] for r in rs)})
        out.append(row)
    return out


def stage_msls_compare(ctx):
    """A2: evaluate the final plans of MSLS and SO-HGASA-SP on the same NOPT_REPS replications per day and compare."""
    reps = 40 if ctx.smoke else NOPT_REPS
    out_dir = os.path.join(ctx.root, "msls_compare")
    os.makedirs(out_dir, exist_ok=True)
    todo, store, runs, queued = [], {}, {}, set()
    for case in ctx.cases:
        spec = A_CASES[case]
        if spec["enum"]:
            continue
        ms = runs_of([ctx.runs_root], NP, spec["instance"], "msls", spec["day"])
        so = runs_of([PAPER, EXT_RUNS], NP, spec["instance"], "enhanced", spec["day"])
        if not ms or not so:
            print(f"msls_compare: {case}: {len(ms)} MSLS and {len(so)} SO-HGASA-SP runs, skipped", flush=True)
            continue
        runs[case] = (so, ms)
        path = os.path.join(out_dir, f"{case}.json")
        st = json.load(open(path)) if os.path.exists(path) else {}
        if st.get("reps") != reps or st.get("seed") != NOPT_SEED:
            st = {"case": case, "reps": reps, "seed": NOPT_SEED, "plans": {}}
        store[case] = st
        for r in so + ms:
            key = json.dumps(r["best_chromosome"])
            if key not in st["plans"] and (case, key) not in queued:
                queued.add((case, key))
                todo.append((case, key, (spec["instance"], spec["day"], r["best_chromosome"], reps, NOPT_SEED)))
    print(f"msls_compare: {len(todo)} plan evaluation(s) on {reps} common replications", flush=True)
    t0 = time.time()

    def save():
        for c, st in store.items():
            with open(os.path.join(out_dir, f"{c}.json"), "w") as f:
                json.dump(st, f, indent=1)

    with ProcessPoolExecutor(max_workers=ctx.workers) as pool:
        futs = {pool.submit(_eval_np, t[2]): t for t in todo}
        for k, fut in enumerate(as_completed(futs), 1):
            case, key, _ = futs[fut]
            z, hw = fut.result()
            store[case]["plans"][key] = {"objective": z, "objective_hw": hw}
            if k % 20 == 0 or k == len(futs):
                save()
                print(f"  msls_compare: {k}/{len(futs)}, {(time.time() - t0) / 60:.1f} min", flush=True)
    save()
    rows = [nopt_row(c, A_CASES[c]["group"], so, ms, store[c]["plans"]) for c, (so, ms) in runs.items()]
    tables = os.path.join(ctx.root, "tables")
    os.makedirs(tables, exist_ok=True)
    write_csv(os.path.join(tables, "baseline_ls_nopt.csv"), rows)
    write_csv(os.path.join(tables, "baseline_ls_nopt_groups.csv"), nopt_groups(rows))
    return 0 if rows else 1


# =================================================================================================== experiment B
def sequential_physicians():
    path = os.path.join(EXT, "selection", "sequential_physicians.json")
    return json.load(open(path)) if os.path.exists(path) else {}


def seq_settings():
    """(instance, setting name, variant instance, weights, joint tag, sequential tag) of every B setting."""
    out = []
    for inst in SEQ_INSTANCES:
        for param, value in SEQ_SETTINGS + SEQ_SETTINGS_EXTRA.get(inst, []):
            suffix, weights, tag = extensions.weight_setting(param, value)
            out.append((inst, f"{param}{value:g}", inst + suffix, weights, tag, seq_tag(param, value)))
    return out


def _so_jobs(ctx, instance, tag, params_of_day):
    jobs = []
    for day in DAYS:
        params = params_of_day(day)
        if params is None:
            continue
        for run in range(1, ctx.runs + 1):
            if find_run(ctx.run_roots, NP, instance, tag, day, run):
                continue
            jobs.append({"mode": NP, "instance": instance, "day": day, "run": run, "tag": tag, "params": params,
                         "n_eval": ctx.n_eval, "root": ctx.runs_root,
                         "seed": run_phase1.job_seed(BASE_SEED, NP, instance, day, run, tag)})
    return jobs


def _execute_so(ctx, jobs, label):
    jobs.sort(key=run_phase1.estimated_cost, reverse=True)
    print(f"{label}: {len(jobs)} SO-HGASA run(s) to do with {ctx.workers} worker(s); results in {ctx.runs_root}",
          flush=True)
    if not jobs:
        return 0
    os.makedirs(ctx.runs_root, exist_ok=True)
    _, failed = run_phase1.run_jobs(jobs, ctx.workers, os.path.join(ctx.root, "run_log.txt"))
    return 1 if failed else 0


def stage_seq_joint(ctx):
    jobs = []
    for inst, _, iname, weights, tag, _ in seq_settings():
        jobs += _so_jobs(ctx, iname, tag, lambda day, w=weights: ctx.params(**w))
    return _execute_so(ctx, jobs, "seq_joint")


def stage_seq_nurse(ctx):
    sel = sequential_physicians()
    if not sel:
        print("seq_nurse: results/extensions/selection/sequential_physicians.json is missing", flush=True)
        return 1
    jobs = []
    for inst, _, iname, weights, _, stag in seq_settings():
        def params_of_day(day, inst=inst, w=weights):
            s = sel.get(inst, {}).get(str(day))
            return None if s is None else ctx.params(fixed_physicians=s["plan"], **w)
        jobs += _so_jobs(ctx, iname, stag, params_of_day)
    return _execute_so(ctx, jobs, "seq_nurse")


def best_of(ctx, instance, tag, day):
    rs = runs_of(ctx.run_roots, NP, instance, tag, day)
    if not rs:
        return None
    r = selection.select(rs)[0]                # final plan chosen on common replications (selection.py)
    return np.asarray(r["best_chromosome"], dtype=int)


def seq_groups(ctx):
    """Plan sets of experiment B, in the format of extensions.build_groups."""
    sel = sequential_physicians()
    groups = []
    for inst, setting, iname, weights, tag, stag in seq_settings():
        I = instances.get_instance(iname)
        plans = {}
        for day in DAYS:
            joint = best_of(ctx, iname, tag, day)
            if joint is not None:
                plans.setdefault("joint", {})[day] = joint
            s = sel.get(inst, {}).get(str(day))
            if s is not None:
                for label, chrom in extensions.sequential_nurse_rules(s["plan"], I, day).items():
                    plans.setdefault(label, {})[day] = np.asarray(chrom, dtype=int)
            seq = best_of(ctx, iname, stag, day)
            if seq is not None:
                plans.setdefault("seq_opt", {})[day] = seq
        groups.append({"name": f"seq_{inst}_{setting}", "instance": iname, "weights": weights,
                       "reference": "joint", "plans": plans})
    return groups


def stage_seq_compare(ctx):
    groups = seq_groups(ctx)
    own = os.path.join(ctx.root, "compare", "replications")
    os.makedirs(own, exist_ok=True)
    dirs = [own] + ([] if ctx.smoke else [os.path.join(EXT, "compare", "replications")])
    todo, items, queued = [], [], set()
    for g in groups:
        ops = hgasa.Operators(NP, instances.get_instance(g["instance"]))
        for label, days in g["plans"].items():
            for day, chrom in days.items():
                if not ops.valid(chrom):
                    print(f"  WARNING {g['name']} {label} day{day}: plan {chrom.tolist()} violates (3)-(6)", flush=True)
                name = (f"{g['instance']}__d{day}__{extensions._plan_hash(chrom, g['instance'])}"
                        f"__n{ctx.compare_reps}.npz")
                path = next((os.path.join(d, name) for d in dirs if os.path.exists(os.path.join(d, name))),
                            os.path.join(own, name))
                items.append((g, label, day, chrom, path))
                if not os.path.exists(path) and path not in queued:
                    queued.add(path)
                    todo.append((g["instance"], {}, day, chrom.tolist(), ctx.compare_reps, extensions.COMPARE_SEED,
                                 path))
    print(f"seq_compare: {len(items)} plan-days in {len(groups)} groups, {len(todo)} to simulate "
          f"({ctx.compare_reps} common replications each)", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=ctx.workers) as pool:
        futs = [pool.submit(extensions._evaluate, t) for t in todo]
        for k, fut in enumerate(as_completed(futs), 1):
            fut.result()
            if k % 50 == 0 or k == len(futs):
                print(f"  seq_compare: {k}/{len(futs)} simulated, {(time.time() - t0) / 60:.1f} min", flush=True)
    extensions.write_compare_tables(ctx, groups, items)
    physician_differences(ctx, groups)
    return 0


def physician_differences(ctx, groups):
    """tables/seq_physicians.csv: days on which the physician row of a plan set differs from the physician-only
    plan used by the sequential plans, and the physicians' paid hours of both."""
    from ed_model import paid_hours
    sel = sequential_physicians()
    rows = []
    for g in groups:
        inst = g["name"].split("_")[1]
        for label, days in g["plans"].items():
            diff_days = [common.DAY_NAMES[d][:3] for d, c in sorted(days.items())
                         if sel.get(inst, {}).get(str(d)) is not None
                         and list(c[1]) != list(sel[inst][str(d)]["plan"])]
            ph = sum(sum(paid_hours(c[1])) for c in days.values())
            rows.append({"group": g["name"], "label": label, "days": len(days),
                         "physician_rows_differing_from_physician_only_plan": len(diff_days),
                         "differing_days": " ".join(diff_days), "physician_paid_hours": ph})
    write_csv(os.path.join(ctx.root, "tables", "seq_physicians.csv"), rows)


def stage_seq_rosters(ctx):
    return extensions.stage_rosters(ctx, groups=seq_groups(ctx))


# =================================================================================================== report
def _read(ctx, name):
    p = os.path.join(ctx.root, "tables", name)
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []


def stage_report(ctx):
    md = extensions._md_table
    root = os.path.relpath(ctx.root, common.ROOT).replace(os.sep, "/")
    lines = [f"# Review experiments: summary\n\nGenerated {time.strftime('%Y-%m-%d %H:%M')} from {root}.\n"]
    lines.append("\n## A. Multi-start local search (no GA, no SA) with the budget of the paired SO-HGASA run\n\n"
                 "Gaps (%) to the optimum of the complete enumeration, all final plans evaluated on the enumeration's "
                 "common replications (5,000). msls: load-based starting plans; msls_random: random starting plans; "
                 "so_hgasa / so_hgasa_basic: the runs of the manuscript (Table 4 and Tables D.5-D.8 of the online supplement).\n\n")
    lines.append(md(_read(ctx, "baseline_ls_groups.csv"),
                    ["group", "method", "cases", "cases_best_run_optimal", "runs_at_optimum_plan", "runs",
                     "max_best_gap_pct", "max_mean_gap_pct", "avg_mean_gap_pct", "worst_run_gap_pct"]))
    lines.append("\n### Per case\n\n")
    lines.append(md(_read(ctx, "baseline_ls.csv"),
                    ["case", "method", "runs", "optimum", "optimum_reproduced", "best_gap_pct", "mean_gap_pct",
                     "max_gap_pct", "runs_at_optimum_plan", "mean_distinct_plans", "mean_runtime_s", "mean_starts"]))
    phi = _read(ctx, "phi_sensitivity.csv")
    if phi:
        lines.append("\n## A3. Seed share phi of SO-HGASA-SP (polishing on), enumerated cases\n\n"
                     "Ten runs per case and value of phi with the seeds of the manuscript's runs; final plans on the "
                     "enumeration's 5,000 replications. phi = 0.2 is the manuscript's SO-HGASA-SP. "
                     "mean_seeded: load-based seeds per initial population (fewer than phi x 50 when a case has "
                     "fewer distinct seeds, e.g. 10 on wang_high).\n\n")
        lines.append(md(phi, ["group", "phi", "mean_seeded", "cases", "cases_best_run_optimal", "runs_at_optimum_plan",
                              "runs", "max_best_gap_pct", "avg_mean_gap_pct", "max_mean_gap_pct",
                              "worst_run_gap_pct"]))
    nopt_g = _read(ctx, "baseline_ls_nopt_groups.csv")
    if nopt_g:
        lines.append("\n## A2. Multi-start local search on the large instance with part-time shifts (no exact optimum)\n\n"
                     f"Final plans of the ten MSLS runs (load-based starts, budget of the paired SO-HGASA-SP run) and of "
                     f"the ten SO-HGASA-SP runs of each day, evaluated on the same {NOPT_REPS} replications. Best-known: "
                     "the best final plan of either method. *_sum_best_gap_pct: sum over the days of each method's best "
                     "run relative to the sum of the best-known values. msls_better / equal / msls_worse: run r of MSLS "
                     "against run r of SO-HGASA-SP (same seed and budget).\n\n")
        lines.append(md(nopt_g, list(nopt_g[0].keys())))
        lines.append("\n### Per day\n\n")
        lines.append(md(_read(ctx, "baseline_ls_nopt.csv"),
                        ["case", "best_known", "so_sp_best_gap_pct", "so_sp_mean_gap_pct", "so_sp_runs_at_best_known",
                         "msls_best_gap_pct", "msls_mean_gap_pct", "msls_runs_at_best_known", "msls_minus_so_mean",
                         "msls_better", "equal", "msls_worse"]))
    weekly = _read(ctx, "compare_weekly.csv")
    rosters = {(r["group"], r["label"]): r for r in _read(ctx, "rosters.csv")}
    phys = {(r["group"], r["label"]): r for r in _read(ctx, "seq_physicians.csv")}
    for r in weekly:
        ro = rosters.get((r["group"], r["label"]))
        r["roster"] = f"{ro['total']} ({ro['nurses']}+{ro['physicians']})" if ro else ""
        ph = phys.get((r["group"], r["label"]))
        r["phys_rows_differ"] = ph["physician_rows_differing_from_physician_only_plan"] if ph else ""
    lines.append("\n## B. Joint versus sequential planning with costlier or busier nurses\n\n"
                 f"Weekly sums, each plan evaluated on the same {ctx.compare_reps} replications per day. joint: "
                 "SO-HGASA with part-time shifts; seq_opt: physician-only plan, nurses by SO-HGASA; seq_equal, "
                 "seq_plus1, seq_load: nurse rules of Table 10. vs_ref: paired difference to the joint plans. "
                 "phys_rows_differ: days on which the physician row differs from the physician-only plan.\n")
    cols = ["label", "paid_hours", "waiting_h", "objective", "objective_hw", "vs_ref_diff", "vs_ref_diff_hw",
            "vs_ref_diff_pct", "vs_ref_p_value", "pt_days", "phys_rows_differ", "roster"]
    for g in dict.fromkeys(r["group"] for r in weekly):
        lines.append(f"\n### {g}\n\n" + md([r for r in weekly if r["group"] == g], cols))
    path = os.path.join(ctx.root, "REPORT.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(lines))
    print("written", os.path.relpath(path, common.ROOT))
    return 0


# =================================================================================================== check
def stage_check(ctx):
    import subprocess
    code = subprocess.call([sys.executable, os.path.join(common.HERE, "tests", "test_review.py")])
    if code:
        print("check: tests FAILED", flush=True)
        return code
    missing = []
    for case in ctx.cases:
        spec = A_CASES[case]
        if spec["enum"] and not os.path.exists(spec["enum"]):
            missing.append(os.path.relpath(spec["enum"], common.ROOT))
        if not ctx.smoke and paired_budget(ctx, spec["mode"], spec["instance"], spec["day"], 1)[0] is None:
            missing.append(f"SO-HGASA run 1 of {case} ({spec['mode']}/{spec['instance']}/enhanced)")
    if not sequential_physicians():
        missing.append("Phase1_rerun/results/extensions/selection/sequential_physicians.json")
    if missing:
        print("check: input files missing:\n  " + "\n  ".join(missing), flush=True)
        return 1
    if not ctx.smoke:
        # the final evaluations must use the enumeration's replications: reproduce the optimum of wang_base
        enum = json.load(open(A_CASES["wang_base"]["enum"]))
        reps, seed = enum_eval_settings(ctx, enum)
        opt = enum["top_reevaluated"][0]
        t0 = time.time()
        _, z, _ = _reeval((PO, "wang_base", 0, opt["plan"], reps, seed))
        ok = abs(z - opt["objective"]) <= 2e-3
        print(f"check: optimum of wang_base on {reps} replications: {z:.3f} (enumeration file {opt['objective']:.3f})"
              f" -> {'reproduced' if ok else 'DIFFERENT'} ({time.time() - t0:.0f} s)", flush=True)
        if not ok:
            return 1
    print("check: tests passed and every input file is present", flush=True)
    return 0


STAGES = {"check": stage_check, "msls": stage_msls, "msls_random": stage_msls_random, "msls_eval": stage_msls_eval,
          "msls_compare": stage_msls_compare, "phi": stage_phi, "seedonly": stage_seedonly,
          "seq_joint": stage_seq_joint, "seq_nurse": stage_seq_nurse, "seq_compare": stage_seq_compare,
          "seq_rosters": stage_seq_rosters, "report": stage_report}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=list(STAGES))
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--cases", default=None,
                    help="experiment A cases or groups (po, ftonly, joint, load, large_pt, loadpt; all = every "
                         f"enumerated case), comma-separated; default {A_DEFAULT} ({PHI_DEFAULT} for stage phi)")
    ap.add_argument("--compare-reps", type=int, default=2000)
    ap.add_argument("--time-limit", type=float, default=3600.0, help="seconds per exact roster model and category")
    ap.add_argument("--root", default=None, help="results folder (default results/review)")
    ap.add_argument("--smoke", action="store_true", help="tiny settings, results in results/review_smoke")
    a = ap.parse_args()
    if a.cases is None:
        a.cases = PHI_DEFAULT if a.stage in ("phi", "seedonly") else A_DEFAULT
    ctx = Ctx(a)
    sys.exit(STAGES[a.stage](ctx) or 0)


if __name__ == "__main__":
    main()
