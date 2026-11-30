# Extension experiments

These experiments answer four questions a reviewer is likely to ask about the paper, plus two exact checks.
Everything runs with one command (`run_all.py --phase extend`) and writes to `Phase1_rerun/results/extensions/`.
The paper's results are only read, with one exception: the re-ranking stage (`enumerate`) rewrites the seven
enumeration files still in the version-1 format (`results/enumeration/*.json`) and `enumeration_summary.csv`.

| # | Question | Experiment | Code |
|---|---|---|---|
| 1 | How large is the value of part-time shifts against the **best** full-time-only staffing, not only against the rule-based plans? | SO-HGASA without part-time shifts (`medium__ft`, `large__ft`), 7 days × 10 runs, and the **exact** full-time-only optimum of every day by complete enumeration | `extensions.py ftonly`, `enumerate_joint.py --cases ftonly` |
| 2 | What does joint physician–nurse planning gain over planning physicians first? | Physicians from the physician-only model (enumeration optimum for medium, best of 10 physician-only runs for large), then nurses by three rules (as many as physicians; one more per full-time shift; offered nurse load at 80% utilization) and by SO-HGASA with the physician row fixed | `seq_po`, `seq_select`, `seq_nurse` |
| 3 | Does the effect of part-time shifts grow with load when rooms and the part-time menu stay fixed? | Large instance (10 rooms, 9 part-time shifts) at 0.5, 0.75, 1.25 and 1.5 times its arrival rates, with and without part-time shifts, 7 days × 10 runs; exact full-time-only optima of these variants | `load`, `enumerate_joint.py --cases ftonly_load` |
| 4 | How do the plans depend on the cost weights and the nurse assumptions? | One-at-a-time grid on the large instance: α ∈ {1.25, 1.75, 2, 2.5, 3}, β ∈ {0.6, 1.0, 1.2}, γ ∈ {0.5, 2}, δ ∈ {1, 6}, mean triage time ∈ {3, 7} min; with and without part-time shifts (α: with only, since the full-time-only objective does not depend on α); 7 days × 10 runs | `weights` |
| E1 | Is SO-HGASA optimal on the **joint** (two-row) problem? | The exact full-time-only optima of #1 and #3 also give the optimality gap of SO-HGASA on the joint physician–nurse model; the joint enumeration with part-time shifts (below) gives it with part-time shifts | `enumerate_joint.py` |
| E2 | Exact joint optimum with part-time shifts | Complete enumeration of the medium days with part-time shifts (caps: ≤ 1 PT staff per start time and ≤ 2 per group; nurses per full-time shift up to the physicians + 3) | `enumerate_joint.py --cases joint` |
| – | Re-ranking of the older enumeration files | `enumerate_plans.py` re-runs the 7 physician-only cases still in the version-1 format | `enumerate` stage |

**Comparison and rosters.** `extensions.py compare` evaluates every plan set on the same 2,000 replications per
day (common random numbers), stores every replication (`compare/replications/*.npz`) and writes daily and weekly
tables with paired 95% confidence intervals and p-values for every pair of plan sets. `extensions.py rosters`
solves the exact Phase-2 model for every weekly plan set, so the head counts can be compared as well.

**Exact enumeration.** `enumerate_joint.py` uses two exact pruning rules: the staffing-cost bound of the paper and a
new partial-sum bound (replications are simulated one at a time, and a plan stops as soon as its partial sum
reaches the 10th best complete estimate, because the remaining terms are non-negative). The 10 best plans over the
enumerated set are exact; they are re-evaluated on 5,000 independent replications as in the paper.

**Pairing with the paper's runs.** Run r of every new case uses the random seed of run r of the paper's runs on
the same base instance and day, so the comparisons with the paper's plans are paired.

## Running on the workstation

See `RUN_ON_WS3.md` in the package, or in short, from the repository root:

```
python run_extensions.py --workers 90
```

which runs the tests and then `python Phase1_rerun/run_all.py --phase extend --workers 90`.

## Expected run time on WS3 (90 workers)

Estimated from the paper's run times (one SO-HGASA run: about 11 min medium, 32 min large) and a timing sample of the
enumeration. Each block ends with a result bundle (`results_bundle_<host>_<time>.zip` in the repository root,
overwritten by the next block with a superset), so the results of finished blocks can be sent back early.

| Block | Content | Core-hours | Wall time |
|---|---|---|---|
| 1 | #1 and #2: FT-only runs (140) and exact FT-only optima (14 days), sequential planning (70 + 140 runs), comparison, rosters | ≈ 170 | ≈ 3 h |
| 2 | #3: load variants (560 runs) | ≈ 290 | ≈ 4 h |
| 3 | #4: cost weights and triage time (1,610 runs) | ≈ 760 | ≈ 9–10 h |
| 4 | Exact FT-only optima of the load variants (28 days), re-ranking (7 cases), exact joint optimum with part-time shifts (7 medium days) | – | ≈ 2–4 days |

Measured on WS3 with 61 workers (2026-11-23/24): block 1 ≈ 22 h (of which the exact FT-only optima 18.3 h: 0.3 h per
medium day, 1.2–4.0 h per large day), block 2 6.4 h, block 3 ≈ 19 h. In that run the threshold of the enumeration
started at infinity, because the 10 SO-HGASA runs of a day gave fewer than 10 distinct plans, and the final
5,000-replication re-evaluations ran one plan at a time. Since 2026-11-24 the enumeration first evaluates the
enumerated plans closest to the SO-HGASA plans completely (warm-up), so the threshold is near the optimum from the
first wave on, and the re-evaluations run in parallel. The results are unchanged (same enumerated set, same
replications, same pruning rules); the block 4 time above assumes these changes. The heavier loads (1.25×, 1.5×) and
the joint enumeration have the most uncertain times. Every stage resumes
where it stopped, so the command can be started again after an interruption or a reboot.
