"""Tests of the revision code of 2026-12 (fix.md): part-time window, day-specific staffing in the simulation,
service measures, common-replication selection, timing jobs, archive targets and repeating-week rosters.

  python Phase1_rerun/tests/test_revision.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "Phase2"))

import common  # noqa: E402,F401
import extensions  # noqa: E402
import instances  # noqa: E402
import revision  # noqa: E402
import run_phase1  # noqa: E402
import selection  # noqa: E402
from ed_model import EDModel, hourly_levels, service_levels, summarize  # noqa: E402
from instances import DELAY_ON, WAIT_INCLUDES_REVISIT  # noqa: E402


def test_pt_window():
    for name in ("medium", "large"):
        inst = instances.get_instance(name)
        assert all(instances.PT_WINDOW[0] <= s and s + 3 <= instances.PT_WINDOW[1] for s in inst.pt_starts), name
    assert instances.get_instance("large").pt_starts == [8, 9, 10, 13, 14, 15, 17, 18, 19]
    print("ok  every part-time shift lies within 07:00-22:00; large starts 8, 9, 10, 13, 14, 15, 17, 18, 19")


def test_calendar_staffing_equivalence():
    """Per-calendar-day staffing and calendar rates with seven identical days reproduce the one-day model."""
    inst = instances.get_instance("medium")
    cfg = inst.config(nurses=True)
    rates = inst.day_rates(0)
    chrom = np.array([[5, 5, 3, 0, 1, 0, 0, 0, 0], [4, 4, 2, 0, 1, 0, 0, 0, 0]])
    p_lv, n_lv = hourly_levels(chrom[1], inst.pt_starts), hourly_levels(chrom[0], inst.pt_starts)
    for seed in range(3):
        a = EDModel(cfg, [rates], p_lv, n_lv, rng=np.random.default_rng([seed, 0])).run()
        cfg2 = inst.config(nurses=True)
        cfg2.calendar_rates = True
        b = EDModel(cfg2, [rates] * 7, [p_lv] * 7, [n_lv] * 7, rng=np.random.default_rng([seed, 0])).run()
        assert summarize(a, WAIT_INCLUDES_REVISIT, DELAY_ON) == summarize(b, WAIT_INCLUDES_REVISIT, DELAY_ON)
    print("ok  day-specific staffing and calendar rates reproduce the one-day model on identical days")


def test_service_levels():
    inst = instances.get_instance("medium")
    cfg = inst.config(nurses=True)
    chrom = np.array([[5, 5, 3, 0, 0, 0, 0, 0, 0], [4, 4, 2, 0, 0, 0, 0, 0, 0]])
    p_lv, n_lv = hourly_levels(chrom[1], inst.pt_starts), hourly_levels(chrom[0], inst.pt_starts)
    for r in range(3):
        m = EDModel(cfg, [inst.day_rates(0)], p_lv, n_lv, rng=np.random.default_rng([7, r])).run()
        s = service_levels(m)
        assert 0 < s["util_physicians"] < 1 and 0 < s["util_nurses"] < 1, s
        assert s["util_nurses"] > s["util_physicians"] * 0.9          # nurses also triage
        for c in (3, 4):
            assert 0 <= s[f"within_target_cat{c}"] <= s[f"n_cat{c}"]
        w, _ = summarize(m, True, "first")
        total = (s["total_wait_min_cat3"] + s["total_wait_min_cat4"]) / 60
        assert abs(total - w) < 1e-6, (total, w)               # same waiting as the objective
    print("ok  service measures: shares within target, utilization in (0, 1), waits equal the objective's")


def test_nurse_share():
    """A nurse needed for half of each consultation is busy for less time; the option is set by the ns modifier."""
    inst = instances.get_instance("medium__ns0.5")
    assert inst.config(True).nurse_share == 0.5 and instances.get_instance("medium").config(True).nurse_share == 1.0
    chrom = np.array([[5, 5, 3, 0, 0, 0, 0, 0, 0], [4, 4, 2, 0, 0, 0, 0, 0, 0]])
    p_lv, n_lv = hourly_levels(chrom[1], inst.pt_starts), hourly_levels(chrom[0], inst.pt_starts)
    u_half = u_full = 0.0
    for r in range(3):
        for share_inst, acc in ((inst, "half"), (instances.get_instance("medium"), "full")):
            m = EDModel(share_inst.config(True), [share_inst.day_rates(0)], p_lv, n_lv,
                        rng=np.random.default_rng([11, r])).run()
            assert all(p.exit is not None for p in m.patients)
            if acc == "half":
                u_half += service_levels(m)["util_nurses"]
            else:
                u_full += service_levels(m)["util_nurses"]
    assert u_half < u_full, (u_half, u_full)
    print(f"ok  nurse needed for half of each consultation: nurse utilization {u_half / 3:.2f} against {u_full / 3:.2f}")


def test_calendar_levels_convention():
    """With the same plan on every day, the roster convention gives the same hourly levels on every day."""
    inst = instances.get_instance("large")
    row = np.array([[8, 9, 4, 0, 1, 0, 0, 0, 0, 0, 0, 1], [6, 7, 3, 0, 1, 0, 0, 0, 0, 0, 0, 1]])
    week = [row] * 7
    for r in (0, 1):
        lv = revision.calendar_levels(week, inst, r)
        ref = hourly_levels(row[r], inst.pt_starts)
        assert all(lv[d] == ref for d in range(7)), (lv[0], ref)
    # different night staffing: Tuesday 00:00-07:00 is covered by Monday's night shift
    week2 = [row.copy() for _ in range(7)]
    week2[0][1, 2] = 5
    lv = revision.calendar_levels(week2, inst, 1)
    assert lv[1][3] == 5 + 0 and lv[0][23] == 5 and lv[0][3] == 3, (lv[0][3], lv[0][23], lv[1][3])
    print("ok  calendar levels follow the roster convention (night of day d covers 00:00-07:00 of day d+1)")


def test_selection_and_hash():
    selection._check()
    c = np.zeros((2, 12), dtype=int)
    assert extensions._plan_hash(c, "large") != extensions._plan_hash(c), "start times must be part of the key"
    assert extensions._plan_hash(c, "large") == extensions._plan_hash(c.copy(), "large")
    print("ok  comparison cache keys include the part-time start times")


def test_timing_jobs():
    class A:
        workers, smoke = 4, False
    import tempfile
    ctx = revision.Ctx(A)
    tmp, old = tempfile.mkdtemp(), revision.PAPER
    revision.PAPER, ctx.root = tmp, tmp          # an empty results folder: every timing job is to do
    try:
        jobs = revision.timing_jobs(ctx)
    finally:
        revision.PAPER = old
    assert len(jobs) == 280, len(jobs)
    kinds = [(j["instance"], j["tag"]) for j in jobs[:4]]
    assert len(set(kinds)) == 4, kinds          # the four kinds of job alternate
    for j in jobs[:40]:
        assert j["seed"] == run_phase1.job_seed(extensions.BASE_SEED, j["mode"], j["instance"], j["day"], j["run"],
                                                j["tag"])
        if j["instance"] == "medium":
            assert "timing_runs" in j["root"]
        assert j["params"]["polish"] == (1 if j["tag"] == "enhanced" else 0)
    print(f"ok  timing jobs interleaved with the paper's seeds ({len(jobs)} to run)")


def test_archive_targets():
    import json
    import tempfile
    for path, kind in revision.archive_targets():
        assert "__ft" not in os.path.basename(path) or kind == "copy", path
        assert "_archive" not in path
    # runs without recorded start times (the paper's main runs) count as runs with the old start times
    tmp = tempfile.mkdtemp()
    os.makedirs(os.path.join(tmp, "enhanced"))
    with open(os.path.join(tmp, "enhanced", "day0_run01.json"), "w") as f:
        json.dump({"best_chromosome": [[1], [1]]}, f)
    assert revision._has_pt20(tmp)
    with open(os.path.join(tmp, "enhanced", "day0_run01.json"), "w") as f:
        json.dump({"pt_starts": [8, 9, 10, 13, 14, 15, 17, 18, 19]}, f)
    assert not revision._has_pt20(tmp)
    print(f"ok  archive targets ({len(revision.archive_targets())}) exclude full-time-only runs and include runs "
          "without recorded start times")


def test_cyclic_default():
    import ssp_model
    cats = ssp_model.load_instance("medium")
    assert all(c.cyclic for c in cats.values())
    assert all(c.max_days() == 5 for c in cats.values())
    assert not any(c.cyclic for c in ssp_model.load_instance("medium", cyclic=False).values())
    print("ok  Phase-2 instances repeat weekly by default (at most 5 working days per staff member)")


if __name__ == "__main__":
    test_pt_window()
    test_calendar_staffing_equivalence()
    test_service_levels()
    test_nurse_share()
    test_calendar_levels_convention()
    test_selection_and_hash()
    test_timing_jobs()
    test_archive_targets()
    test_cyclic_default()
    print("all revision tests passed")
