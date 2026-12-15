"""Choice of the final plan of a day among the runs of SO-HGASA(-SP) on common replications (revision 2026-12).

Until 2026-12-11 the best of the ten runs of a day was the run with the lowest independent re-evaluation
(1,000 replications per run, a different set for every run). Identical plans then received different values
(Table D.2 of the online supplement: one plan scored 179.67-180.91), so the choice and the reported value depended on the
replications drawn. Now every distinct final plan of the runs is simulated on the same SELECT_REPS replications
(seed SELECT_SEED, independent of the search and of the 2,000 comparison replications of extensions.py), and the plan
with the lowest objective on these common replications is chosen. Ties go to the lowest run number.

Waiting and delay do not depend on the cost weights, so the cache stores per-plan means of waiting and delay
(Phase1_rerun/results/selection_cache/) and the objective is computed with the weights of the runs.

  python Phase1_rerun/selection.py --check       # a small self-test
"""
import argparse
import hashlib
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import hgasa  # noqa: E402
import instances  # noqa: E402

SELECT_SEED = 20261212
SELECT_REPS = 2000
CACHE = os.path.join(common.HERE, "results", "selection_cache")


def _rs(reps, seed):
    return (reps or SELECT_REPS), (seed or SELECT_SEED)


def plan_key(mode, instance, day, chrom, reps=None, seed=None):
    """Cache key: mode, instance variant, day, the plan and the part-time start times of the instance."""
    reps, seed = _rs(reps, seed)
    inst = instances.get_instance(instance)
    blob = np.asarray(chrom, dtype=np.int64).tobytes() + json.dumps(list(inst.pt_starts)).encode()
    digest = hashlib.sha1(blob).hexdigest()[:16]
    return f"{mode}__{instance}__d{day}__{digest}__n{reps}__s{seed}"


def _path(key, cache):
    return os.path.join(cache, key + ".json")


def _simulate(args):
    mode, instance, day, chrom, reps, seed, path = args
    ev = hgasa.Evaluator(mode, instances.get_instance(instance), day, reps, seed)
    waits, delays = ev.simulate(np.asarray(chrom), reps, seed)
    rec = {"mode": mode, "instance": instance, "day": day, "plan": np.asarray(chrom).tolist(),
           "pt_starts": instances.get_instance(instance).pt_starts, "reps": reps, "seed": seed,
           "waiting": float(waits.mean()), "delay": float(delays.mean()),
           "waiting_sd": float(waits.std(ddof=1)), "delay_sd": float(delays.std(ddof=1))}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w") as f:
        json.dump(rec, f)
    os.replace(path + ".tmp", path)
    return path


def plan_means(mode, instance, day, chrom, reps=None, seed=None, cache=CACHE):
    """Mean waiting and delay of a plan on the common selection replications (simulated once, then cached)."""
    reps, seed = _rs(reps, seed)
    path = _path(plan_key(mode, instance, day, chrom, reps, seed), cache)
    if not os.path.exists(path):
        _simulate((mode, instance, day, np.asarray(chrom).tolist(), reps, seed, path))
    return json.load(open(path))


def objective(mode, instance, day, chrom, weights=None, reps=None, seed=None, cache=CACHE):
    """Objective of a plan on the selection replications, with the run's cost weights (nurse_physician mode)."""
    reps, seed = _rs(reps, seed)
    m = plan_means(mode, instance, day, chrom, reps, seed, cache)
    ev = hgasa.Evaluator(mode, instances.get_instance(instance), day, 1, seed,
                         weights=(weights or None) if mode == "nurse_physician" else None)
    cost, _ = ev.staffing_cost(np.asarray(chrom))
    gw, gd = ev.wait_weights()
    return cost + gw * m["waiting"] + gd * m["delay"]


def _run_weights(r):
    """Cost weights of a run (nurse_physician mode); None for the paper's default weights."""
    if r.get("mode") != "nurse_physician":
        return None
    w = r.get("weights") or {}
    return {k: w[k] for k in ("alpha", "beta", "gamma", "delta") if k in w} or None


def select(runs, cache=CACHE):
    """The run whose final plan has the lowest objective on the common selection replications.
    Returns (run, objective) or (None, None) for an empty list."""
    best, best_z = None, math.inf
    for r in sorted(runs, key=lambda r: r["run"]):
        z = objective(r["mode"], r["instance"], r["day"], r["best_chromosome"], _run_weights(r), cache=cache)
        if z < best_z - 1e-9:
            best, best_z = r, z
    return best, (None if best is None else best_z)


def prefill(items, workers, cache=CACHE, label="selection"):
    """Simulate every (mode, instance, day, chrom) not in the cache, in parallel."""
    todo, seen = [], set()
    for mode, instance, day, chrom in items:
        reps, seed = _rs(None, None)
        path = _path(plan_key(mode, instance, day, chrom, reps, seed), cache)
        if os.path.exists(path) or path in seen:
            continue
        seen.add(path)
        todo.append((mode, instance, day, np.asarray(chrom).tolist(), reps, seed, path))
    print(f"{label}: {len(todo)} plan(s) to simulate on {SELECT_REPS} common replications", flush=True)
    if not todo:
        return 0
    with ProcessPoolExecutor(max_workers=max(1, workers)) as pool:
        futs = [pool.submit(_simulate, t) for t in todo]
        for k, fut in enumerate(as_completed(futs), 1):
            fut.result()
            if k % 50 == 0 or k == len(futs):
                print(f"  {label}: {k}/{len(futs)}", flush=True)
    return len(todo)


def _check():
    import tempfile
    tmp = tempfile.mkdtemp()
    runs = [{"mode": "physician_only", "instance": "wang_base", "day": 0, "run": 1,
             "best_chromosome": [3, 4, 2, 0, 1, 0, 0, 0, 0]},
            {"mode": "physician_only", "instance": "wang_base", "day": 0, "run": 2,
             "best_chromosome": [4, 4, 2, 0, 0, 0, 0, 0, 0]},
            {"mode": "physician_only", "instance": "wang_base", "day": 0, "run": 3,
             "best_chromosome": [4, 4, 2, 0, 0, 0, 0, 0, 0]}]
    global SELECT_REPS
    SELECT_REPS = 40
    r, z = select(runs, cache=tmp)
    z2 = objective("physician_only", "wang_base", 0, r["best_chromosome"], cache=tmp)
    assert abs(z - z2) < 1e-9
    assert r["run"] in (1, 2)          # identical plans of runs 2 and 3: the lower run number is kept
    print(f"ok  selection on common replications: run {r['run']} plan {r['best_chromosome']} Z={z:.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    if ap.parse_args().check:
        _check()
