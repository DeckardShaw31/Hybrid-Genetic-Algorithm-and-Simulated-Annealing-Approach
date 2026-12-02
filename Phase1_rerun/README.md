# Phase 1: staff planning (SO-HGASA)

This folder holds the emergency department simulation, the problem instances, SO-HGASA and the scripts for
every Phase-1 experiment in the paper. Phase 2 (weekly rostering) is in [`../Phase2`](../Phase2/README.md).

## Files

| File | Content |
|---|---|
| `ed_model.py` | Simulation of the emergency medical department: re-implementation of the physician model of Wang et al. (2025) and the nurse extension |
| `instances.py` | Instances `medium`, `large` and the physician-only benchmarks `wang_base`, `wang_high`, `wang_problem2` |
| `hgasa.py` | SO-HGASA: evaluator with common random numbers and a cache, operators, load-based seeding, polishing |
| `run_phase1.py` | Parallel, resumable runner for the optimization runs and the sensitivity grid |
| `run_all.py` | One command for all stages of both phases (see below) |
| `validate_wang.py`, `calibrate_truncation.py`, `validate_occupancy.py` | Validation against the published results of Wang et al. and calibration of the truncation point |
| `replication_analysis.py` | Number of replications needed for a precision target |
| `evaluate_plans.py` | Evaluation of fixed plans: Wang et al.'s plans, the best plans and the rule-based plans |
| `enumerate_plans.py` | Complete enumeration of the physician-only cases (exact benchmark) |
| `enumerate_joint.py` | Complete enumeration of the joint physician-nurse problem (full-time-only cases and the medium days with part-time shifts), with exact cost and partial-sum pruning |
| `extensions.py` | Extension experiments: optimized full-time-only staffing, sequential planning, load and cost-weight sensitivity, paired comparison, rosters (see `EXTENSIONS.md`) |
| `summarize.py` | Summary tables, weekly plans and the Phase-2 demand files |
| `tests/test_ed_model.py` | Tests of the simulation: capacity rule, queue policies, completion, common random numbers, truncation |
| `tests/test_extensions.py` | Tests of the extension code: instance variants, fixed physician row, operators without part-time shifts, weights, bounded evaluation |
| `tests/test_des.py` | Tests of the corrected original thesis simulation (`DES_phyNnurse.py`, `Code/ED_DES.py`), which the paper does not use |
| `benchmark_throughput.py` | Speed test for choosing the number of workers |
| `data_check.py`, `wang_alignment_check.py`, `wang_consistency.py` | Diagnostics from the move away from the thesis data (`Data/Data1.xlsx`, `Data/Data2.xlsx`); not needed for the paper |

## Simulation model (`ed_model.py`)

The physician part follows Wang et al. (2025) and the supplementary Appendices A and D of their paper:

- non-homogeneous Poisson arrivals with the hourly rates of their Table A1 (`Data/table_A1_arrival_rates.csv`);
- Category III patients (24.76%, waiting-time target 30 min) and Category IV patients (120 min);
- consultation times from truncated exponential distributions with scales 9 min (first visit) and 15 min
  (revisit);
- 60% of the patients need examinations; four test types with one unit each and fixed examination and
  turnaround times;
- the Slack-k queue policy with k = 15 min (TIT and TP-first are also available);
- full-time shifts 07–15, 15–22 and 22–07; part-time shifts of 3 h;
- each simulated day starts empty at 06:00.

Where the sources are silent, the model makes these choices:

- **Truncation point.** Consultation times are truncated at 3.5 × the scale. This is the one calibrated
  parameter, fitted to the published mean wait of 28.4 min (`calibrate_truncation.py`,
  `results/calibration_truncation.txt`).
- **Examination order.** A patient takes the required tests one at a time, choosing the shortest current
  queue first.
- **Shift changes.** When staffing drops at an hour boundary, staff who are with a patient finish that
  consultation first.
- **End of the day.** After the last arrival, the run continues with the staffing pattern repeating until
  every patient has left.
- **Objective.** Waiting counts the waits for triage, the first consultation and the revisit. Delay is
  measured on the first consultation. These are `WAIT_INCLUDES_REVISIT = True` and `DELAY_ON = "first"` in
  `instances.py`; `validate_wang.py` also reports the other readings.

With these settings the model reproduces six published costs of Wang et al. within 1.4–6.8%
(`results/validation_wang_calibrated.csv`).

**Nurse extension** (`nurses=True`):

- a nurse triages every patient, with exponential triage times (mean 5 min), first come, first served;
- every consultation needs a physician and a nurse at the same time;
- a dispatcher assigns both together, so no one holds a resource while waiting for the other;
- a nurse who becomes free takes a patient waiting for triage first.

## Instances (`instances.py`)

| Name | Arrival rates | Rooms | Part-time start times | Use |
|---|---|---|---|---|
| `medium` | 0.5 × each weekday | 6 | 8, 9, 10, 14, 15, 19 | Main experiment |
| `large` | 1.0 × each weekday | 10 | 8, 9, 10, 13, 14, 15, 18, 19, 20 | Main experiment |
| `wang_base` | 0.5 × average day | 6 | 8, 9, 10, 14, 15, 19 | Physician-only benchmark (published optimum 86.656) |
| `wang_high` | 1.0 × average day | 6 | 8, 9, 10, 14, 15, 19 | Physician-only benchmark (published optimum 160.502) |
| `wang_problem2` | 1.0 × average day | 10 | 8, 9, 10, 14, 15, 19 | Physician-only benchmark (ESB&B-AP average 143.458) |

Wang et al. do not report the nine part-time start times of their real case, so the `large` set is an
assumption of this study.

## SO-HGASA (`hgasa.py`)

- **Parameters.** The baseline parameters are in `common.BASELINE`: population 50, 200 generations,
  tournament size 3, crossover probability 1.0, mutation probability 0.3, T0 = 100, Tf = 1, cooling rate
  0.95 and 500 replications. The value of 500 comes from `replication_analysis.py`: a relative 95%
  half-width of 1% needs 523 replications on the medium instance and 420 on the large instance.
- **Common random numbers.** All plans of a run are evaluated on the same simulated days, and a plan that
  has already been evaluated is read from the cache.
- **Re-evaluation.** The best plan of each run is re-evaluated on 1,000 independent replications, and the
  tables report this estimate.
- **Variants.** SO-HGASA (tag `baseline`) is the GA followed by the SA. SO-HGASA-SP (tag `enhanced`,
  `--set seed_fraction=0.2 --set polish=1`), the version reported as the proposed method in the paper, adds
  load-based seeding of 20% of the initial population and a final ±1 polishing search.

## Running

Set up Python as described in the [main README](../README.md). From the repository root:

```bash
python Phase1_rerun/run_all.py --workers N                     # SO-HGASA and HGASA, both phases
python Phase1_rerun/run_all.py --workers N --phase improve     # SO-HGASA-SP and HGASA-SE, both phases
python Phase1_rerun/run_all.py --workers N --phase enumerate   # complete enumeration (about 8-9 h on 48 cores)
python Phase1_rerun/run_all.py --workers N --phase extend      # extension experiments (EXTENSIONS.md, about 1.5-2 days on WS3)
```

The three commands together produce every result in the paper. On the 48-core workstation they take about
a day in total. The docstring of `run_all.py` lists the stages. Finished runs are skipped, so an interrupted
command can simply be started again. Logs go to `results/logs/`.

You can also run single experiments, for example:

```bash
python Phase1_rerun/tests/test_ed_model.py
python Phase1_rerun/run_phase1.py --smoke
python Phase1_rerun/run_phase1.py --instance medium --days 0-6 --runs 10 --set seed_fraction=0.2 --set polish=1 --tag enhanced
python Phase1_rerun/run_phase1.py --mode physician_only --instance wang_base,wang_high,wang_problem2 --days 0 --runs 10
python Phase1_rerun/run_phase1.py --sensitivity --instance medium --days 0 --runs 10
python Phase1_rerun/summarize.py --to-manuscript --plan-tag enhanced
python Phase1_rerun/evaluate_plans.py --from-results --all-days --plan-tag enhanced --label results_alldays_enhanced
python Phase1_rerun/enumerate_plans.py --cases wang_base --workers N
```

`python tools/machine_info.py --bench` suggests a value for `N`.

## Results (`results/`)

| File | Content | Used in the paper for |
|---|---|---|
| `<mode>/<instance>/<tag>/day<d>_run<r>.json`, `_history.csv` | One optimization run: best plan, run statistics, re-evaluation, convergence | All Phase-1 results |
| `summary_runs.csv`, `summary_days.csv` | One row per run; best and mean per day | Monday runs, benchmark against Wang et al., SO-HGASA versus SO-HGASA-SP |
| `weekly_plan_<instance>.csv` | Best plan of each day | Weekly plans |
| `phase2_demand_<instance>.csv` | Weekly plan as shift demands | Input of Phase 2 |
| `validation_wang_calibrated.csv`, `calibration_truncation.txt` | Validation and calibration | Validation table |
| `replications_<instance>_day0_aligned.csv` | Half-width as a function of the number of replications | Number of replications |
| `plan_evaluations_wang.csv` | Wang et al.'s plans in this model, 1,000 replications | Not reported (the paper uses the 600-replication validation and the 5,000-replication enumeration values) |
| `plan_evaluations_results_alldays_enhanced.csv` | Best plans and rule-based plans of every day on common replications | Value of part-time shifts |
| `enumeration/<case>.json`, `enumeration/<case>_all_plans.csv.gz`, `enumeration_summary.csv` | Enumeration optimum, the best plans on 5,000 replications, every SO-HGASA plan on the same replications, and (version 2) every evaluated plan | Comparison with complete enumeration and with the algorithms of Wang et al. |
| `sensitivity_planning.csv` | One-at-a-time parameter grid of SO-HGASA | Sensitivity figure and appendix table |
| `plan_evaluations_results.csv`, `plan_evaluations_results_alldays.csv` | The same comparison for the plans of SO-HGASA (some days and all days) | Not reported |

## History: fixes to the original thesis code

The paper uses `ed_model.py`. The original thesis simulation (`DES_phyNnurse.py`, `Code/ED_DES.py`) was
corrected as listed below and is kept for reference. `hgasa.py` reuses the corrected GA and SA operators from
`Code/`.

| File | Problem in the original | Fix |
|---|---|---|
| `DES_phyNnurse.py`, `Code/ED_DES.py` | A new staff pool was created every hour, so each hourly cohort of patients had its own staff and capacity was several times the staffing level | One shared pool per staff group whose capacity follows the hourly staffing level; reductions are non-preemptive |
| `DES_phyNnurse.py` | The joint physician and nurse request deadlocked once the pools were shared | The physician is acquired first, then the nurse |
| `DES_phyNnurse.py`, `Code/ED_DES.py` | Patients still in the ED after midnight kept the capacity of their arrival hour; no control over randomness | The 24-h staffing pattern repeats; optional seeded random streams with common random numbers |
| `Code/penalty.py`, `Code/penalty_phyNnurse.py` | Objective multiplied by 0.9; 100 replications in `penalty.py` | Factor removed; replications are a parameter |
| `Code/GA_phyNnurse.py` | Room and nurse constraints off by one; crossover returned two identical children; mutation applied two swaps | Aligned with the paper |
| `Code/SA.py`, `Code/SA_phyNnurse.py` | Some neighbourhood moves could loop forever or changed the wrong genes | Attempt caps and corrected gene ranges |
