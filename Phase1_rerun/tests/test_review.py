"""Tests of the review experiments (review_experiments.py): budgeted local search, multi-start runs, pairing with
the manuscript's runs, enumeration settings and the plan sets of the joint-versus-sequential comparison. Run:
    python Phase1_rerun/tests/test_review.py
"""
import json
import os
import random
import sys
import tempfile
from types import SimpleNamespace

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import common  # noqa: E402
import hgasa  # noqa: E402
import instances  # noqa: E402
import review_experiments as rv  # noqa: E402
import run_phase1  # noqa: E402

NP, PO = rv.NP, rv.PO
TINY = dict(common.BASELINE, n_reps=4)


def _ctx(smoke=False, cases=rv.A_DEFAULT):
    """Context with its results folder in a temporary directory (no folders left in the repository)."""
    a = SimpleNamespace(workers=1, smoke=smoke, root=tempfile.mkdtemp(prefix="review_test_"), runs=10,
                        compare_reps=2000, time_limit=60.0, cases=cases)
    return rv.Ctx(a)


def test_cases_without_optimum():
    assert len(rv.expand_cases("large_pt")) == 7 and len(rv.expand_cases("loadpt")) == 28
    assert all(rv.A_CASES[c]["enum"] is None for c in rv.expand_cases("large_pt,loadpt"))
    assert _ctx(smoke=True, cases="large_pt,loadpt").cases == ["large_pt_0", "L0.5_pt_0"]
    ctx = _ctx()
    for case in ("large_pt_0", "L1.5_pt_6"):
        spec = rv.A_CASES[case]
        budget, source = rv.paired_budget(ctx, spec["mode"], spec["instance"], spec["day"], 1)
        if source is not None:                 # the SO-HGASA-SP runs are in the repository
            assert budget > 0 and "/enhanced/" in source


def test_phi_jobs_and_rows():
    ctx = _ctx(cases="po,joint")
    jobs = rv.phi_jobs(ctx)
    assert len(jobs) == 17 * len(rv.PHI_VALUES) * 10
    j = next(x for x in jobs if x["tag"] == "phi1" and x["instance"] == "wang_base" and x["run"] == 1)
    assert j["params"]["seed_fraction"] == 1.0 and j["params"]["polish"] == 1
    assert j["seed"] == run_phase1.job_seed(rv.BASE_SEED, PO, "wang_base", 0, 1, "enhanced")   # paired with the paper
    groups = [{"group": "po", "method": "so_hgasa", "cases": 10}, {"group": "po", "method": "phi0.4", "cases": 10},
              {"group": "po", "method": "msls", "cases": 10}, {"group": "po", "method": "phi0", "cases": 10},
              {"group": "ftonly", "method": "so_hgasa", "cases": 14}]      # no phi runs: no row
    rows = rv.phi_rows(groups)
    assert [(r["group"], r["phi"]) for r in rows] == [("po", 0.0), ("po", 0.2), ("po", 0.4)]
    # wang_high has only 10 distinct load-based seeds, so phi >= 0.2 cannot seed more than 10 plans there
    ops = hgasa.Operators(PO, instances.get_instance("wang_high"))
    np.random.seed(1)
    assert len(hgasa.load_based_seeds(PO, instances.get_instance("wang_high"), 0, ops, 50)) < 50
    inst = instances.get_instance("wang_base")
    res, _ = hgasa.run_hgasa(PO, inst, 0, dict(TINY, population_size=6, num_generation=1, final_temperature=50.0,
                                               cooling_rate=0.5, seed_fraction=1.0, polish=0), 3, n_eval=3)
    assert res["seeded"] >= 1


def test_nopt_row():
    def run(r, plan, n=100):
        return {"run": r, "best_chromosome": plan, "unique_evaluations": n}
    a, b, c = [[1, 1, 1]], [[2, 2, 2]], [[3, 3, 3]]
    plans = {json.dumps(a): {"objective": 100.0}, json.dumps(b): {"objective": 101.0},
             json.dumps(c): {"objective": 102.0}}
    so = [run(1, b), run(2, c), run(3, a)]
    ms = [run(1, a), run(2, c), run(3, b)]
    row = rv.nopt_row("x", "large_pt", so, ms, plans)
    assert row["best_known"] == 100.0 and row["so_sp_best_gap_pct"] == 0.0 and row["msls_best_gap_pct"] == 0.0
    assert row["so_sp_runs_at_best_known"] == 1 and row["msls_runs_at_best_known"] == 1
    assert (row["msls_better"], row["equal"], row["msls_worse"]) == (1, 1, 1) and row["msls_minus_so_mean"] == 0.0
    g = rv.nopt_groups([row, dict(row, case="y")])[0]
    assert g["days"] == 2 and g["so_sp_days_best_known"] == 2 and g["paired_runs"] == 6


def test_local_search_respects_budget():
    random.seed(3)
    np.random.seed(3)
    for mode, name in ((NP, "medium__ft"), (NP, "medium"), (PO, "wang_base")):
        inst = instances.get_instance(name)
        ops = hgasa.Operators(mode, inst)
        ev = hgasa.Evaluator(mode, inst, 0, 3, 5)
        start = hgasa.load_based_seeds(mode, inst, 0, ops, 1)[0]
        s, e = ev(start)
        for budget in (1, 9, 25):
            x, sx, ex, passes, moves, exhausted = rv.local_search(ev, ops, start, s, e, max(budget, len(ev.cache)))
            assert len(ev.cache) <= max(budget, 25)
            assert ops.valid(x) and sx <= s + 1e-12
            assert abs(ev(x)[0] - sx) < 1e-12, "returned objective is not the plan's estimate"


def test_local_search_reaches_local_optimum():
    inst = instances.get_instance("medium__ft")
    ops = hgasa.Operators(NP, inst)
    ev = hgasa.Evaluator(NP, inst, 0, 3, 7)
    start = np.array([[5, 5, 3], [4, 4, 2]])
    s, e = ev(start)
    x, sx, _, _, _, exhausted = rv.local_search(ev, ops, start, s, e, 10 ** 6)
    assert not exhausted
    for idx in np.ndindex(x.shape):        # no feasible +/-1 neighbour improves
        for step in (-1, 1):
            c = x.copy()
            c[idx] += step
            if ops.valid(c):
                assert ev(c)[0] >= sx - 1e-9


def test_run_msls_tiny():
    for mode, name, starts in ((NP, "medium", "seeded"), (NP, "large__ft", "random"), (PO, "wang_base", "seeded")):
        inst = instances.get_instance(name)
        res = rv.run_msls(mode, inst, 0, TINY, 11, 20, starts, n_eval=5)
        assert res["unique_evaluations"] <= 20
        assert hgasa.Operators(mode, inst).valid(np.asarray(res["best_chromosome"]))
        assert res["local_searches"] >= 1 and res["reevaluation"]["n_reps"] == 5
        assert (res["seeded_starts"] > 0) == (starts == "seeded")
        again = rv.run_msls(mode, inst, 0, TINY, 11, 20, starts, n_eval=5)
        assert again["best_chromosome"] == res["best_chromosome"], "run is not reproducible from its seed"


def test_pairing_with_manuscript_runs():
    ctx = _ctx()
    spec = rv.A_CASES["wang_base"]
    path = run_phase1.out_paths(PO, "wang_base", "enhanced", 0, 1, rv.PAPER)[1]
    if not os.path.exists(path):
        return
    r = json.load(open(path))
    assert r["job_seed"] == run_phase1.job_seed(rv.BASE_SEED, PO, "wang_base", 0, 1, "msls")
    budget, source = rv.paired_budget(ctx, spec["mode"], spec["instance"], spec["day"], 1)
    assert budget == r["unique_evaluations"] and source.endswith("day0_run01.json")


def test_cases_and_enumeration_settings():
    assert len(rv.expand_cases(rv.A_DEFAULT)) == 31 and len(rv.expand_cases("all")) == 59
    ctx = _ctx()
    for case in rv.expand_cases("all"):
        spec = rv.A_CASES[case]
        if not os.path.exists(spec["enum"]):
            continue
        e = json.load(open(spec["enum"]))
        assert e["day"] == spec["day"] and e.get("instance", spec["instance"]) == spec["instance"], case
        reps, seed = rv.enum_eval_settings(ctx, e)
        assert reps == 5000 and seed == e["seed"] + 7
    assert rv.enum_eval_settings(_ctx(smoke=True), {"final_reps": 5000, "seed": 1}) == (40, 8)


def test_seq_groups():
    ctx = _ctx()
    names = [s[1] for s in rv.seq_settings()]
    assert names.count("beta2") == 2 and names.count("triage7") == 2
    assert all(names.count(f"nurse_share{x:g}") == 2 for x in rv.NURSE_SHARES)
    sel = rv.sequential_physicians()
    if not sel:
        return
    # the plan choice on common replications (selection.py) simulates every final plan; the test only checks the
    # structure of the groups, so the first run of each set stands in for the chosen plan
    orig = rv.best_of

    def first_run(c, instance, tag, day):
        rs = rv.runs_of(c.run_roots, NP, instance, tag, day)
        return np.asarray(rs[0]["best_chromosome"], dtype=int) if rs else None
    rv.best_of = first_run
    try:
        groups = rv.seq_groups(ctx)
    finally:
        rv.best_of = orig
    for g in groups:
        inst = instances.get_instance(g["instance"])
        ops = hgasa.Operators(NP, inst)
        for label in ("seq_equal", "seq_plus1", "seq_load"):
            assert len(g["plans"][label]) == 7, (g["name"], label)
            for d, c in g["plans"][label].items():
                assert ops.valid(c) and list(c[1]) == list(sel[g["name"].split("_")[1]][str(d)]["plan"])
        if g["name"] == "seq_large_beta1.2" and any(rv.runs_of(ctx.run_roots, NP, "large", "w_beta1.2", d)
                                                    for d in range(7)):
            assert len(g["plans"].get("joint", {})) == 7       # joint plans of the weight block are reused
        if g["name"].endswith("triage7"):
            assert inst.config(True).triage_mean == 7.0


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name, flush=True)
    print("all review tests passed")
