"""Exact benchmark for the joint physician-nurse planning problem (Phase 1): complete enumeration with exact pruning.

For one case (instance or instance variant, day, caps), every feasible two-row plan [nurses; physicians] inside the
caps is compared on the same simulated days (common random numbers, --reps replications, one fixed seed), so the
plans with the lowest sample-average objective (2) are found exactly (sample-average-approximation optimum).
Two exact pruning rules keep this tractable:

  1. cost bound: waiting and delay are non-negative, so a plan whose weighted staffing cost C(x) reaches the
     current threshold cannot enter the top list and is not simulated;
  2. partial-sum bound: replications are simulated one at a time, and after v replications the estimate is at
     least C(x) + (gamma * sum_{r<=v} WT_r + delta * sum_{r<=v} DT_r) / n, because the remaining terms are
     non-negative. As soon as this partial sum reaches the threshold, the plan is certified worse and the
     remaining replications are skipped. Under-staffed plans are usually discarded after one replication.

The threshold is the --top-th best complete estimate found so far, so the --top best plans over the enumerated set
are exact (not only the best one). The initial top list is built from every SO-HGASA plan of the case (evaluated on
the same simulated days); when these give fewer than --top distinct plans, the enumerated plans closest to them are
evaluated completely first (warm-up), so the threshold is close to the optimum from the first wave on. Completed estimates are identical to hgasa.Evaluator values (same random streams).
Afterwards the --top best plans and every SO-HGASA plan are re-evaluated on --final-reps independent replications.

Caps (the enumerated set): physicians on each FT shift 1..R (rooms); nurses on each FT shift from the physicians on
that shift up to that number plus --nurse-slack; PT staff per start time and in total per row as given. Plans must
satisfy constraints (3)-(6). The output reports whether the optimum touches a cap.

Cases (see CASES): ftonly_<inst>_<d> (no part-time shifts; inst = medium or large), ftonly_L<x>_<d> (load variants
of the large instance without part-time shifts), joint_medium_<d> (medium instance with part-time shifts).

  python Phase1_rerun/enumerate_joint.py --cases ftonly_medium_0 --count
  python Phase1_rerun/enumerate_joint.py --cases ftonly --workers 90        # all 14 FT-only cases
  python Phase1_rerun/enumerate_joint.py --cases joint --workers 90         # the joint medium cases

Output: Phase1_rerun/results/extensions/enum/<case>.json (+ <case>_complete_plans.csv.gz), resumable per case.
"""
import argparse
import glob
import gzip
import itertools
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import hgasa  # noqa: E402
import instances  # noqa: E402
from ed_model import EDModel, hourly_levels, summarize  # noqa: E402
from instances import DELAY_ON, WAIT_INCLUDES_REVISIT  # noqa: E402

EXT = os.path.join(common.HERE, "results", "extensions")
SEED = 20261122
VERSION = 1
MODE = "nurse_physician"
LOADS = [0.5, 0.75, 1.25, 1.5]


def _cases():
    cases = {}
    for inst in ("medium", "large"):
        for d in range(7):
            cases[f"ftonly_{inst}_{d}"] = dict(instance=f"{inst}__ft", day=d, nurse_slack=4, pt_each=0, pt_total=0,
                                               seed_instances=[(MODE, f"{inst}__ft")])
    for x in LOADS:
        for d in range(7):
            cases[f"ftonly_L{x}_{d}"] = dict(instance=f"large__L{x}__ft", day=d, nurse_slack=4, pt_each=0,
                                             pt_total=0, seed_instances=[(MODE, f"large__L{x}__ft")])
    for d in (0, 6, 1, 2, 3, 4, 5):   # Monday (no PT in the best plan) and Sunday (PT) first
        cases[f"joint_medium_{d}"] = dict(instance="medium", day=d, nurse_slack=3, pt_each=1, pt_total=2,
                                          seed_instances=[(MODE, "medium")])
    return cases


CASES = _cases()
GROUPS = {"ftonly": [c for c in CASES if c.startswith("ftonly_medium") or c.startswith("ftonly_large")],
          "ftonly_load": [c for c in CASES if c.startswith("ftonly_L")],
          "joint": [c for c in CASES if c.startswith("joint_")]}


def ext_dir(root=None):
    return root or EXT


# ----------------------------------------------------------------------------------------------- candidates
def pt_vectors(m, each, total):
    if m == 0:
        return [()]
    return [v for v in itertools.product(range(each + 1), repeat=m) if sum(v) <= total]


def candidates(inst, nurse_slack, pt_each, pt_total):
    """All feasible plans inside the caps, as an int16 array of shape (N, 2, 3 + m)."""
    R, m = inst.rooms, inst.num_parttime_shifts
    ops = hgasa.Operators(MODE, inst)
    ptv = pt_vectors(m, pt_each, pt_total)
    phys_rows = []
    for ft in itertools.product(range(1, R + 1), repeat=3):
        for pt in ptv:
            row = list(ft) + list(pt)
            if max(hourly_levels(row, inst.pt_starts)) <= R:
                phys_rows.append(row)
    out = []
    for prow in phys_rows:
        p_lv = hourly_levels(prow, inst.pt_starts)
        for nft in itertools.product(*[range(prow[k], prow[k] + nurse_slack + 1) for k in range(3)]):
            for npt in ptv:
                nrow = list(nft) + list(npt)
                n_lv = hourly_levels(nrow, inst.pt_starts)
                if all(a >= b for a, b in zip(n_lv, p_lv)):
                    out.append([nrow, prow])
    arr = np.asarray(out, dtype=np.int16)
    # every plan must pass the same feasibility check as the search
    sample = arr[np.random.default_rng(0).choice(len(arr), min(len(arr), 2000), replace=False)]
    assert all(ops.valid(c) for c in sample)
    return arr


def staffing_costs(arr, weights):
    """Weighted staffing cost C(x) of every plan (vectorized hgasa.Evaluator.staffing_cost)."""
    ft_h = np.array([8, 7, 9])
    n, p = arr[:, 0, :].astype(float), arr[:, 1, :].astype(float)
    pf, pp = p[:, :3] @ ft_h, 3 * p[:, 3:].sum(axis=1)
    nf, npt = n[:, :3] @ ft_h, 3 * n[:, 3:].sum(axis=1)
    a, b = weights["alpha"], weights["beta"]
    return pf + a * pp + b * (nf + a * npt)


# ----------------------------------------------------------------------------------------------- evaluation
def evaluate_bounded(ev, chrom, threshold):
    """Simulate replications one at a time; stop when the partial-sum bound reaches `threshold`.
    Returns (objective or None, replications simulated, lower bound when stopped)."""
    nurses, phys = chrom
    p_lv = hourly_levels(phys, ev.inst.pt_starts)
    n_lv = hourly_levels(nurses, ev.inst.pt_starts)
    cost, _ = ev.staffing_cost(chrom)
    gw, gd = ev.wait_weights()
    n = ev.n_reps
    w_sum = d_sum = 0.0
    for r in range(n):
        m = EDModel(ev.cfg, ev.rates, p_lv, n_lv, rng=np.random.default_rng([ev.crn_seed, r])).run()
        w, d = summarize(m, WAIT_INCLUDES_REVISIT, DELAY_ON)
        w_sum += w
        d_sum += d
        lb = cost + (gw * w_sum + gd * d_sum) / n
        if lb >= threshold and r < n - 1:
            return None, r + 1, lb
    return cost + (gw * w_sum + gd * d_sum) / n, n, None


_EVALUATORS = {}   # per worker process: (instance, day, reps) -> Evaluator


def _worker(args):
    instance, day, reps, chunk, threshold = args
    key = (instance, day, reps)
    if key not in _EVALUATORS:
        _EVALUATORS[key] = hgasa.Evaluator(MODE, instances.get_instance(instance), day, reps, SEED)
    ev = _EVALUATORS[key]
    out = []
    for c in chunk:
        z, done, lb = evaluate_bounded(ev, np.asarray(c), threshold)
        out.append((np.asarray(c).tolist(), z, done, lb))
    return out


def _reeval_worker(args):
    """Independent re-evaluation of one plan on final_reps replications (same numbers as Evaluator.reevaluate
    in the main process; run in the pool so the final re-evaluations of a case run in parallel)."""
    instance, day, reps, plan, final_reps, seed = args
    key = (instance, day, reps)
    if key not in _EVALUATORS:
        _EVALUATORS[key] = hgasa.Evaluator(MODE, instances.get_instance(instance), day, reps, SEED)
    return _EVALUATORS[key].reevaluate(np.asarray(plan), final_reps, seed)


def warmup_indices(arr, seed_keys, exclude, n):
    """Indices of the n enumerated plans closest (L1 distance, then staffing cost order) to any SO-HGASA plan,
    skipping the plans in `exclude`. Used to fill the top list before the main loop: these plans belong to the
    enumerated set, so evaluating them completely first leaves the result unchanged and only sets the threshold
    near the optimum from the first wave on (instead of infinity when the SO-HGASA runs give fewer than --top
    distinct plans)."""
    shaped = [np.asarray(k).reshape(arr.shape[1:]) for k in seed_keys if len(k) == arr[0].size]
    if not shaped:
        return []
    flat = arr.reshape(len(arr), -1).astype(np.int32)
    dist = np.full(len(arr), np.iinfo(np.int32).max, dtype=np.int64)
    for s in shaped:
        dist = np.minimum(dist, np.abs(flat - s.ravel()).sum(axis=1))
    out = []
    for i in np.argsort(dist, kind="stable"):   # arr is in staffing-cost order, so ties go to the cheaper plan
        if tuple(arr[i].ravel().tolist()) not in exclude:
            out.append(int(i))
            if len(out) >= n:
                break
    return out


def seed_plans(case, root=None):
    """Final plans of all SO-HGASA runs for this instance and day (paper runs and extension runs)."""
    spec = CASES[case]
    plans = []
    for mode, instance in spec["seed_instances"]:
        for base in (os.path.join(common.HERE, "results"), os.path.join(ext_dir(root), "runs")):
            for path in glob.glob(os.path.join(base, mode, instance, "*", f"day{spec['day']}_run*.json")):
                r = json.load(open(path))
                tag = r.get("tag", "")
                if tag.startswith(("sens_", "smoke")) or r.get("model") != "wang_aligned_v1":
                    continue
                if r.get("weights") and r["weights"] != hgasa.WEIGHTS_NP:
                    continue
                if r["params"].get("fixed_physicians") is not None:
                    continue
                plans.append({"tag": tag, "run": r["run"], "plan": np.asarray(r["best_chromosome"]).tolist()})
    return plans


def run_case(case, workers, reps, final_reps, top, root=None, count_only=False, wave_factor=8):
    spec = CASES[case]
    inst = instances.get_instance(spec["instance"])
    day = spec["day"]
    out_dir = os.path.join(ext_dir(root), "enum")
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    arr = candidates(inst, spec["nurse_slack"], spec["pt_each"], spec["pt_total"])
    cost = staffing_costs(arr, hgasa.WEIGHTS_NP)
    order = np.argsort(cost, kind="stable")
    arr, cost = arr[order], cost[order]
    ev = hgasa.Evaluator(MODE, inst, day, reps, SEED)
    seeds = seed_plans(case, root)
    complete = {}   # plan tuple -> objective (complete estimates on the CRN replications)
    for s in seeds:
        key = tuple(np.asarray(s["plan"]).ravel().tolist())
        if key not in complete:
            complete[key] = ev(np.asarray(s["plan"]))[0]

    def threshold():
        zs = sorted(complete.values())
        return zs[top - 1] if len(zs) >= top else math.inf

    thr = threshold()
    print(f"{case}: {len(arr)} feasible plans in the caps, {int((cost < thr).sum())} with staffing cost below the "
          f"threshold {thr:.2f} (from {len(seeds)} SO-HGASA plans)", flush=True)
    if count_only:
        return {"case": case, "feasible": len(arr), "below": int((cost < thr).sum())}
    # Checkpoint: one JSON line per finished wave, appended, so an interrupted case resumes where it stopped.
    ckpt = os.path.join(out_dir, f"{case}_partial.jsonl")
    stopped, done_keys, n_records = [], set(), 0
    if os.path.exists(ckpt):
        with open(ckpt) as f:
            for line in f:
                try:
                    wave_records = json.loads(line)
                except json.JSONDecodeError:   # a line cut off by the interruption
                    continue
                for p, z, nrep, lb in wave_records:
                    key = tuple(np.asarray(p).ravel().tolist())
                    done_keys.add(key)
                    n_records += 1
                    if z is None:
                        stopped.append((key, nrep, lb))
                    else:
                        complete.setdefault(key, z)
        thr = threshold()
        print(f"  {case}: resumed with {len(done_keys)} evaluated plans", flush=True)
    cost_pruned_late = 0
    wave = max(workers * wave_factor, 64)
    ranked = None
    shape = (2, 3 + inst.num_parttime_shifts)
    with ProcessPoolExecutor(max_workers=workers) as pool, open(ckpt, "a") as log:

        def run_wave(batch, thr):
            nonlocal n_records
            chunk_size = max(1, min(16, len(batch) // (4 * workers)))
            chunks = [batch[i:i + chunk_size] for i in range(0, len(batch), chunk_size)]
            args = [(spec["instance"], day, reps, [arr[i] for i in ch], thr) for ch in chunks]
            wave_records = []
            for res in pool.map(_worker, args):
                for p, z, nrep, lb in res:
                    key = tuple(np.asarray(p).ravel().tolist())
                    wave_records.append([p, z, nrep, lb])
                    done_keys.add(key)
                    if z is None:
                        stopped.append((key, nrep, lb))
                    else:
                        complete.setdefault(key, z)
            n_records += len(wave_records)
            log.write(json.dumps(wave_records) + "\n")
            log.flush()

        # Warm-up: complete estimates of the enumerated plans closest to the SO-HGASA plans, until the top list
        # holds --top plans, so the threshold starts near the optimum. Exact: these plans are in the enumerated set.
        n_warm = 0
        while len(complete) < top:
            idx = warmup_indices(arr, list(complete), done_keys | set(complete), max(4 * top, workers))
            if not idx:
                break
            run_wave(idx, math.inf)
            n_warm += len(idx)
        if n_warm:
            thr = threshold()
            print(f"  {case}: warm-up with {n_warm} plans near the SO-HGASA plans, threshold {thr:.2f}, "
                  f"{(time.time() - t0) / 60:.1f} min", flush=True)
        todo = [int(i) for i in np.nonzero(cost < thr)[0]]
        known = done_keys | set(complete)
        if known:
            todo = [i for i in todo if tuple(arr[i].ravel().tolist()) not in known]
        while todo:
            batch, todo = todo[:wave], todo[wave:]
            run_wave(batch, thr)
            thr = threshold()
            before = len(todo)
            todo = [i for i in todo if cost[i] < thr]
            cost_pruned_late += before - len(todo)
            print(f"  {case}: {n_records} simulated ({len(stopped)} stopped early), {len(todo)} left, "
                  f"threshold {thr:.2f}, {(time.time() - t0) / 60:.1f} min", flush=True)
        ranked = sorted(complete.items(), key=lambda kv: kv[1])
        # final re-evaluations (top list and every SO-HGASA plan) in parallel; same numbers as in the main process
        n_top = min(top, len(ranked))
        final_plans = [np.asarray(key).reshape(shape).tolist() for key, _ in ranked[:n_top]]
        final_plans += [np.asarray(s["plan"]).tolist() for s in seeds]
        re = list(pool.map(_reeval_worker, [(spec["instance"], day, reps, p, final_reps, SEED + 7)
                                            for p in final_plans]))
    with gzip.open(os.path.join(out_dir, f"{case}_complete_plans.csv.gz"), "wt") as f:
        f.write("nurses,physicians,objective_crn\n")
        for key, z in ranked:
            p = np.asarray(key).reshape(shape)
            f.write(f"\"{p[0].tolist()}\",\"{p[1].tolist()}\",{z:.4f}\n")
    finals = []
    for (key, z), r in zip(ranked[:n_top], re[:n_top]):
        plan = np.asarray(key).reshape(shape)
        finals.append({"plan": plan.tolist(), "objective_crn": round(z, 4), "objective": round(r["objective"], 4),
                       "objective_hw": round(r["objective_hw"], 4), "waiting": round(r["waiting"], 4),
                       "delay": round(r["delay"], 4), "staffing_cost": r["staffing_cost"]})
    finals.sort(key=lambda x: x["objective"])
    so = []
    for s, r in zip(seeds, re[n_top:]):
        so.append({**s, "objective": round(r["objective"], 4), "objective_hw": round(r["objective_hw"], 4)})
    best = np.asarray(finals[0]["plan"])
    at_cap = {"nurse_ft_slack": bool(any(best[0, k] - best[1, k] >= spec["nurse_slack"] for k in range(3))),
              "physician_ft_rooms": bool(any(best[1, k] >= inst.rooms for k in range(3))),
              "pt_each": bool(spec["pt_each"] and (best[:, 3:] >= spec["pt_each"]).any()),
              "pt_total": bool(spec["pt_total"] and (best[:, 3:].sum(axis=1) >= spec["pt_total"]).any())}
    res = {"case": case, "version": VERSION, "mode": MODE, "instance": spec["instance"], "day": day,
           "caps": {k: spec[k] for k in ("nurse_slack", "pt_each", "pt_total")}, "pt_starts": inst.pt_starts,
           "rooms": inst.rooms, "reps": reps, "final_reps": final_reps, "seed": SEED, "top": top,
           "feasible_plans": int(len(arr)), "simulated_plans": n_records,
           "stopped_early": len(stopped), "complete_estimates": len(complete),
           "mean_reps_of_stopped": round(float(np.mean([s[1] for s in stopped])), 2) if stopped else 0,
           "cost_pruned": int(len(arr) - n_records), "cost_pruned_during_run": cost_pruned_late,
           "sao_optimum": {"plan": np.asarray(ranked[0][0]).reshape(shape).tolist(), "objective_crn": ranked[0][1]},
           "top_reevaluated": finals, "optimum_at_cap": at_cap, "so_hgasa_plans_reevaluated": so,
           "runtime_h": round((time.time() - t0) / 3600, 3)}
    with open(os.path.join(out_dir, f"{case}.json"), "w") as f:
        json.dump(res, f, indent=1)
    if os.path.exists(ckpt):
        os.remove(ckpt)
    print(f"{case}: optimum N={finals[0]['plan'][0]} P={finals[0]['plan'][1]} = {finals[0]['objective']:.2f} "
          f"+/- {finals[0]['objective_hw']:.2f}; caps touched: {[k for k, v in at_cap.items() if v] or 'none'} "
          f"({res['runtime_h']:.2f} h)", flush=True)
    return res


def expand(names):
    out = []
    for name in names:
        out += GROUPS.get(name, [name])
    unknown = [c for c in out if c not in CASES]
    if unknown:
        sys.exit(f"unknown case(s) {unknown}; groups: {sorted(GROUPS)}")
    return list(dict.fromkeys(out))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", default="ftonly", help="case names or groups (ftonly, ftonly_load, joint), comma-separated")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--reps", type=int, default=500)
    ap.add_argument("--final-reps", type=int, default=5000)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--root", default=None, help="extensions results folder (default results/extensions)")
    ap.add_argument("--count", action="store_true", help="only count the plans")
    a = ap.parse_args()
    for case in expand([c.strip() for c in a.cases.split(",") if c.strip()]):
        path = os.path.join(ext_dir(a.root), "enum", f"{case}.json")
        if not a.count and os.path.exists(path) and json.load(open(path)).get("version") == VERSION:
            print(f"{case}: done, skipped")
            continue
        run_case(case, a.workers, a.reps, a.final_reps, a.top, root=a.root, count_only=a.count)


if __name__ == "__main__":
    main()
