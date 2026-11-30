"""Tests of the code added for the extension experiments (instance variants, fixed physician row, operators without
part-time shifts, weight overrides, bounded evaluation of the exact enumeration). Run:
    python Phase1_rerun/tests/test_extensions.py
"""
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import common  # noqa: E402
import enumerate_joint as ej  # noqa: E402
import extensions  # noqa: E402
import hgasa  # noqa: E402
import instances  # noqa: E402
import run_phase1  # noqa: E402

NP = "nurse_physician"
TINY = dict(common.BASELINE, population_size=4, num_generation=2, initial_temperature=100.0, final_temperature=50.0,
            cooling_rate=0.5, n_reps=8, seed_fraction=0.5, polish=1)


def test_variants():
    large = instances.get_instance("large")
    ft = instances.get_instance("large__ft")
    assert ft.pt_starts == [] and ft.rooms == 10 and ft.rates == large.rates
    half = instances.get_instance("large__L0.5")
    assert np.allclose(np.array(half.rates), 0.5 * np.array(large.rates)) and half.pt_starts == large.pt_starts
    assert np.allclose(np.array(half.rates), np.array(instances.get_instance("medium").rates))
    tri = instances.get_instance("large__tri3__ft")
    assert tri.config(True).triage_mean == 3.0 and tri.pt_starts == []
    assert instances.get_instance("large").config(True).triage_mean == 5.0   # base not modified by variants
    assert instances.get_instance("medium__R10__pt9").rooms == 10
    assert instances.base_name("large__L1.25__ft") == "large"
    try:
        instances.get_instance("large__xyz")
        raise AssertionError("unknown modifier accepted")
    except KeyError:
        pass


def test_seeds_paired_with_paper_runs():
    s = run_phase1.job_seed(20261107, NP, "large", 0, 1, "enhanced")
    assert s == run_phase1.job_seed(20261107, NP, "large__ft", 0, 1, "w_beta1")
    path = os.path.join(common.HERE, "results", NP, "large", "enhanced", "day0_run01.json")
    if os.path.exists(path):
        assert json.load(open(path))["job_seed"] == s, "seed formula changed: runs would not be paired"


def test_fixed_physician_operators():
    random.seed(1)
    np.random.seed(1)
    for name in ("medium", "large"):
        inst = instances.get_instance(name)
        fixed = np.array([3, 4, 2] + [0] * inst.num_parttime_shifts)
        fixed[3 + inst.num_parttime_shifts - 1] = 1          # one PT physician in the last start time
        ops = hgasa.Operators(NP, inst, fixed_phys=fixed)
        a, b = ops.random_feasible(), ops.random_feasible()
        for _ in range(300):
            c1, c2 = ops.crossover(a, b)
            c1 = ops.repair_or_replace(ops.mutate(c1))
            c2 = ops.repair_or_replace(ops.neighbour(c2))
            for c in (c1, c2):
                assert (np.asarray(c)[1] == fixed).all(), "physician row changed"
                assert ops.valid(c)
            a, b = c1, c2
        seeds = hgasa.load_based_seeds(NP, inst, 0, ops, 5)
        assert seeds and all((s[1] == fixed).all() and ops.valid(s) for s in seeds)


def test_operators_without_part_time():
    random.seed(2)
    np.random.seed(2)
    for name in ("medium__ft", "large__ft"):
        inst = instances.get_instance(name)
        ops = hgasa.Operators(NP, inst)
        a, b = ops.random_feasible(), ops.random_feasible()
        changed = 0
        for _ in range(300):
            c1, c2 = ops.crossover(a, b)
            c1 = ops.repair_or_replace(ops.mutate(c1))
            c2 = ops.repair_or_replace(ops.neighbour(c2))
            assert np.asarray(c1).shape == (2, 3) and np.asarray(c2).shape == (2, 3)
            changed += not np.array_equal(c2, b)
            a, b = c1, c2
        assert changed > 50


def test_weights_and_bounded_evaluation():
    inst = instances.get_instance("medium")
    plan = np.array([[5, 5, 3, 0, 0, 0, 0, 0, 0], [4, 4, 2, 0, 0, 0, 0, 0, 0]])
    base = hgasa.Evaluator(NP, inst, 0, 6, 11)
    heavy = hgasa.Evaluator(NP, inst, 0, 6, 11, weights={"beta": 1.0})
    assert abs(heavy.staffing_cost(plan)[0] - base.staffing_cost(plan)[0] - 0.2 * 102) < 1e-9
    z = base(plan)[0]
    zb, n, lb = ej.evaluate_bounded(base, plan, float("inf"))
    assert n == 6 and lb is None and abs(z - zb) < 1e-9, (z, zb)
    zs, n, lb = ej.evaluate_bounded(base, plan, base.staffing_cost(plan)[0] + 1.0)   # stops early
    assert zs is None and n < 6 and lb >= base.staffing_cost(plan)[0] + 1.0


def test_candidates_and_mapping():
    inst = instances.get_instance("medium__ft")
    arr = ej.candidates(inst, 4, 0, 0)
    assert len(arr) == 6 ** 3 * 5 ** 3
    costs = ej.staffing_costs(arr[:50], hgasa.WEIGHTS_NP)
    ev = hgasa.Evaluator(NP, inst, 0, 2, 1)
    assert all(abs(c - ev.staffing_cost(p)[0]) < 1e-9 for c, p in zip(costs, arr[:50]))
    med, large = instances.get_instance("medium"), instances.get_instance("large")
    c = np.array([[4, 5, 2, 0, 0, 1, 0, 0, 1], [3, 4, 2, 0, 0, 1, 0, 0, 0]])   # PT at 10 and 19
    m = extensions.to_instance(c, med.pt_starts, large)
    assert m[0, 3 + large.pt_starts.index(10)] == 1 and m[0, 3 + large.pt_starts.index(19)] == 1 and m.sum() == c.sum()


def test_tiny_runs():
    inst = instances.get_instance("medium")
    fixed = [3, 4, 2, 0, 1, 0, 0, 0, 0]
    res, _ = hgasa.run_hgasa(NP, inst, 0, dict(TINY, fixed_physicians=fixed), 7, n_eval=5)
    assert res["best_chromosome"][1] == fixed
    res, _ = hgasa.run_hgasa(NP, instances.get_instance("medium__ft"), 6, TINY, 8, n_eval=5)
    assert np.asarray(res["best_chromosome"]).shape == (2, 3)
    res, _ = hgasa.run_hgasa(NP, inst, 0, dict(TINY, beta=1.0, gamma=2.0), 9, n_eval=5)
    assert res["weights"]["beta"] == 1.0 and res["weights"]["gamma"] == 2.0


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name, flush=True)
    print("all extension tests passed")
