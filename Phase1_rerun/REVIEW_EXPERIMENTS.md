# Review experiments (2026-11-30)

> Table numbers in this file refer to the manuscript before the revision of 2026-12. Since then: Table 16 →
> Tables 4 and 5, Table 18 → Table 10, Tables 12–14 → supplement Tables D.5–D.7, Table 21 → supplement Table D.9.
> The large-instance results of A2 and B are redone by `revision.py` with the part-time start 17:00 instead of 20:00.

Two experiments that a reviewer is likely to ask for, found in the pre-submission review of the manuscript. Both run
with one command (`python run_review.py`, or `python Phase1_rerun/run_all.py --phase review`) and write to
`Phase1_rerun/results/review/`. The results of the paper and of the extension experiments are only read.

| # | Question | Experiment | Code (`review_experiments.py`) |
|---|---|---|---|
| A | Does the GA and SA part of SO-HGASA matter, or would a local search from good starting plans do as well? | Multi-start local search (MSLS): the best-improvement ±1 search of the polishing step, restarted from new starting plans until it has simulated as many distinct plans as the paired SO-HGASA run. Starting plans: the load-based seeds of SO-HGASA (`msls`), or random feasible plans (`msls_random`). 31 enumerated cases × 10 runs: 10 physician-only, 14 joint full-time-only, 7 joint with part-time shifts (`--cases all` adds the 28 load variants). | `msls`, `msls_random`, `msls_eval` |
| B | Does joint planning gain over sequential planning when nurses cost more or work more? | β = 2.0 and β = 1.2 (nurse hour relative to a physician hour) and a mean triage time of 7 minutes, on the medium and the large instance. Joint: SO-HGASA with part-time shifts. Sequential: the physician plan of the physician-only model (as in Table 18), nurses by SO-HGASA with the physician row fixed, or by the three rules of Table 18. | `seq_joint`, `seq_nurse`, `seq_compare`, `seq_rosters` |

**Fair comparison in A.** MSLS run r uses the seed of SO-HGASA run r of the same case, so it sees the same simulated
patients (common random numbers within the run), and it stops at the number of distinct plans that this SO-HGASA run
simulated (`unique_evaluations`, which includes the polishing step). Its best plan is re-evaluated on 1,000
independent replications like an SO-HGASA run. `msls_eval` then evaluates every final plan on the common 5,000
replications of the case's complete enumeration (the enumeration's own seed + 7, as in `enumerate_plans.py` and
`enumerate_joint.py`), so the gaps and the number of runs that reach the optimal plan are directly comparable with
Tables 12–14. The check stage re-evaluates the optimum of `wang_base` on these replications and stops if it does not
reproduce the value in the enumeration file.

**Reuse in B.** The joint runs of the weight block (`results/extensions/runs/nurse_physician/large/w_beta1.2` and
`large__tri7/enhanced`) are reused; the other joint runs (medium: all three settings; large: β = 2.0) and all
sequential runs are new. Run r of every setting uses the seed of run r of the paper. All plans of a setting are
evaluated on the same 2,000 replications per day (seed of the extension comparison), with the setting's weights, and
rostered with the exact Phase-2 model. `tables/seq_physicians.csv` counts the days on which the physician row of the
joint plans differs from the physician-only plan.

## Blocks and run time on WS3 (61 workers)

Estimated from the run times of the paper's runs on WS3. A result bundle is written after each block.

| Block | Stages | Core-hours | Wall time |
|---|---|---|---|
| 1 | `rev_check`, A with load-based starts (310 runs), evaluation, report | ≈ 110 | ≈ 2–2.5 h |
| 2 | B: new joint runs (280), sequential runs (420), comparison, rosters, report | ≈ 295 | ≈ 5.5–6.5 h |
| 3 | A with random starts (310 runs), evaluation, report | ≈ 150–210 | ≈ 3–4 h |

## A2. Large instance with part-time shifts (added 2026-12-02)

Experiment A showed that, on the 31 enumerated cases, MSLS with load-based starting plans reaches the optimum at
least as often as SO-HGASA-SP. A2 asks whether the GA and SA part helps where the search space is larger: the large
instance with part-time shifts (two rows of 3 full-time and 9 part-time genes), which has no exact optimum. MSLS with
load-based starts is run 10 times per day, paired with the SO-HGASA-SP runs of the paper (same seed and budget).
`msls_compare` evaluates the final plans of both methods on the same 5,000 replications per day (seed 20261203) and
reports, per day, the gaps to the best-known plan (the best final plan of either method), the runs that reach it, and
run-by-run paired differences. Block 1 covers the actual load (7 days); block 2 the load factors 0.5, 0.75, 1.25 and
1.5 (28 days), whose SO-HGASA-SP runs are in `results/extensions/runs/`.

| Block | Stages (`--phase review2`) | Core-hours | Wall time (61 workers) |
|---|---|---|---|
| 1 | `rev2_check`, `rev2_msls_large` (70 runs), `rev2_compare`, `rev_report`, bundle | ≈ 37 | ≈ 1 h |
| 2 | `rev2_msls_loadpt` (280 runs), `rev2_compare`, `rev_report`, bundle | ≈ 215 | ≈ 3.5–4 h |

Outputs: `tables/baseline_ls_nopt.csv` (per day) and `tables/baseline_ls_nopt_groups.csv` (per block), and a section
A2 in `REPORT.md`.

## A3. Seed share φ of SO-HGASA-SP (added 2026-12-03)

The manuscript uses φ = 0.2 (10 of 50 initial plans are load-based seeds) without testing other values. A3 runs
SO-HGASA-SP with φ ∈ {0, 0.1, 0.4, 0.6, 1.0} (polishing on, all other parameters as in Table 6) on the 17 enumerated
cases where its search differs most: the ten physician-only cases and the seven medium days with PT shifts. Run r of
every φ uses the seed of the paper's run r, so all values see the same simulated patients; φ = 0.2 is the paper's
SO-HGASA-SP (tag `enhanced`). `msls_eval` evaluates the final plans on the enumeration's 5,000 replications, and
`tables/phi_sensitivity.csv` reports, per group of cases and φ: the seeds actually placed in the initial population
(`mean_seeded`), cases whose best run is optimal, runs at the optimal plan, and the mean and worst gaps. The seeds
are distinct plans, so a case can have fewer than φ·50 of them: `wang_high` has only 10, so on that case every
φ ≥ 0.2 seeds 10 plans and differs from φ = 0.2 only through the random numbers. Command:
`python run_review.py --phase review3 --workers 61` (850 runs, about 130–145 core-hours, 2.5–3 h on WS3). Check of
the pairing (2026-12-03): run 1 of `wang_base`, re-run with φ = 0.2 and the current code on the laptop, reproduces the
paper's run exactly (plan 4/4/2, CRN objective 89.6925, 197 distinct plans, re-evaluated 89.0361), so φ = 0.2 needs no
new runs.

**Result (WS3 bundle of 2026-12-03, manuscript Section 5.14 and Table 21).** Physician-only (100 runs per φ): runs
at the optimal plan 13 / 56 / 62 / 75 / 76 / 83 for φ = 0 / 0.1 / 0.2 / 0.4 / 0.6 / 1; without seeds the best run is
optimal in 5 of 10 cases (`wang_high`: best 7.9 %, mean 20.2 %, worst 57.6 %); paired difference of the run gaps to
φ = 0.2: +3.13 ± 1.47, +0.14 ± 0.13, −0.08 ± 0.07, −0.12 ± 0.07, −0.14 ± 0.07 percentage points (95 % half-widths).
Joint with PT shifts (70 runs per φ): no value differs significantly from φ = 0.2 (−0.09 to +0.15 pp, half-widths
0.13–0.21); best run optimal in 5–7 of 7 cases for every φ. Distinct plans per run fall with φ (physician-only 229 →
132, joint 307 → 220). Run times are not compared: the φ = 0.2 runs are the paper's runs from another session.

## Outputs

- `results/review/REPORT.md`: all tables.
- `tables/baseline_ls.csv` (per case and method: gaps of the best, mean and worst run, runs at the optimal plan,
  distinct plans and run time) and `tables/baseline_ls_groups.csv` (per group of cases).
- `tables/compare_weekly.csv`, `compare_daily.csv`, `compare_pairs.csv`, `rosters.csv`, `seq_physicians.csv` for B.
- `runs/`: one JSON per run (same layout as the paper's runs; MSLS runs also store the trace of their local searches).
