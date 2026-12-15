# Revision results

Generated 2026-12-12 20:01.

Medium timing runs that reproduce the paper's medium plans: 140 of 140.

Timing sessions: [{'started': '2026-12-11 14:22:39', 'hours': 2.359, 'jobs': 280, 'workers': 61, 'host': 'WS3'}]

## ablation_main

| instance | version | best_week | mean_week | mean_sd | mean_runtime_s | mean_distinct_plans |
|---|---|---|---|---|---|---|
| medium | SO-HGASA | 1244.4 | 1271.2 | 3.38 | 1000.0 | 242.0 |
| medium | SO-HGASA-SP | 1236.7 | 1241.7 | 0.65 | 1020.0 | 250.0 |
| large | SO-HGASA | 2192.2 | 2237.0 | 4.96 | 2018.0 | 253.0 |
| large | SO-HGASA-SP | 2175.8 | 2179.4 | 0.39 | 2416.0 | 302.0 |

## gap_shares

| group | method | cases | runs | runs_at_optimal_plan | runs_within_0.1pct | runs_within_0.3pct | runs_within_0.5pct | runs_within_1pct |
|---|---|---|---|---|---|---|---|---|
| ftonly | SO-HGASA-SP | 14 | 140 | 101 | 126 | 134 | 136 | 140 |
| ftonly | msls | 14 | 140 | 101 | 129 | 140 | 140 | 140 |
| ftonly | msls_random | 14 | 140 | 102 | 116 | 128 | 128 | 133 |
| joint | SO-HGASA | 7 | 70 | 0 | 0 | 5 | 6 | 18 |
| joint | SO-HGASA-SP | 7 | 70 | 12 | 15 | 46 | 46 | 67 |
| joint | msls | 7 | 70 | 31 | 31 | 54 | 56 | 70 |
| joint | msls_random | 7 | 70 | 3 | 4 | 13 | 14 | 22 |
| joint | phi0 | 7 | 70 | 19 | 21 | 42 | 43 | 61 |
| joint | phi0.1 | 7 | 70 | 15 | 19 | 49 | 49 | 66 |
| joint | phi0.4 | 7 | 70 | 19 | 22 | 49 | 49 | 68 |
| joint | phi0.6 | 7 | 70 | 19 | 23 | 49 | 49 | 68 |
| joint | phi1 | 7 | 70 | 21 | 21 | 51 | 51 | 69 |
| joint | seedonly | 7 | 70 | 5 | 5 | 11 | 12 | 22 |
| load | SO-HGASA-SP | 28 | 280 | 227 | 253 | 278 | 279 | 279 |
| po | SO-HGASA | 10 | 100 | 6 | 7 | 8 | 11 | 21 |
| po | SO-HGASA-SP | 10 | 100 | 62 | 77 | 82 | 84 | 98 |
| po | msls | 10 | 100 | 85 | 97 | 98 | 99 | 100 |
| po | msls_random | 10 | 100 | 15 | 19 | 20 | 22 | 33 |
| po | phi0 | 10 | 100 | 13 | 20 | 22 | 27 | 52 |
| po | phi0.1 | 10 | 100 | 56 | 69 | 75 | 77 | 93 |
| po | phi0.4 | 10 | 100 | 75 | 89 | 93 | 95 | 99 |
| po | phi0.6 | 10 | 100 | 76 | 92 | 97 | 97 | 100 |
| po | phi1 | 10 | 100 | 83 | 94 | 99 | 100 | 100 |
| po | seedonly | 10 | 100 | 56 | 69 | 72 | 74 | 85 |

## service_levels

| group | label | reps | within_target_cat3_pct | within_target_cat4_pct | within_target_all_pct | mean_first_wait_min | mean_first_wait_min_cat3 | mean_total_wait_min | util_physicians_pct | util_nurses_pct |
|---|---|---|---|---|---|---|---|---|---|---|
| main_medium | joint | 500 | 99.38 | 99.73 | 99.64 | 8.2 | 3.44 | 10.25 | 57.0 | 61.2 |
| main_medium | ftonly_exact | 500 | 99.4 | 99.74 | 99.65 | 6.75 | 2.91 | 8.58 | 53.8 | 58.5 |
| main_medium | ftonly_so | 500 | 99.37 | 99.72 | 99.64 | 8.03 | 3.27 | 10.06 | 55.5 | 59.9 |
| main_medium | rule1 | 500 | 99.28 | 99.66 | 99.56 | 11.13 | 4.11 | 13.67 | 59.0 | 63.0 |
| main_medium | rule2 | 500 | 99.96 | 100.0 | 99.99 | 2.35 | 1.32 | 2.92 | 44.1 | 49.5 |
| main_medium | seq_opt | 500 | 99.39 | 99.73 | 99.65 | 7.18 | 3.08 | 9.08 | 54.8 | 59.4 |
| main_medium | seq_plus1 | 500 | 99.83 | 99.93 | 99.91 | 5.81 | 2.56 | 7.17 | 54.8 | 54.8 |
| main_medium | joint_exact | 500 | 99.38 | 99.73 | 99.65 | 8.2 | 3.43 | 10.24 | 57.0 | 61.2 |
| main_large | joint | 500 | 99.92 | 99.95 | 99.94 | 6.51 | 2.13 | 7.69 | 64.3 | 65.0 |
| main_large | ftonly_exact | 500 | 99.94 | 99.96 | 99.96 | 6.9 | 2.19 | 8.03 | 64.0 | 64.8 |
| main_large | ftonly_so | 500 | 99.94 | 99.96 | 99.96 | 6.9 | 2.19 | 8.03 | 64.0 | 64.8 |
| main_large | rule1 | 500 | 99.91 | 99.92 | 99.91 | 8.03 | 2.44 | 9.44 | 65.8 | 66.2 |
| main_large | rule2 | 500 | 99.99 | 100.0 | 100.0 | 2.62 | 1.12 | 3.11 | 55.4 | 57.9 |
| main_large | seq_opt | 500 | 99.95 | 99.97 | 99.96 | 5.6 | 1.91 | 6.61 | 62.8 | 63.7 |
| main_large | seq_plus1 | 500 | 99.93 | 99.91 | 99.92 | 9.43 | 2.83 | 11.03 | 62.8 | 69.9 |
| main_large | hospital_plus1 | 500 | 99.33 | 92.6 | 94.27 | 54.57 | 8.93 | 103.67 | 79.6 | 85.3 |
| main_large | hospital_opt | 500 | 99.9 | 98.65 | 98.96 | 27.85 | 4.93 | 36.41 | 82.3 | 61.6 |

## decomposition

| group | label | weekly_reps | daily_reps | continuous_objective | daily_model_objective | difference | difference_hw | difference_pct | continuous_waiting | daily_model_waiting | patients_at_06_mean | patients_at_06_max_day_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main_medium | joint | 2000 | 2000 | 1238.13 | 1231.55 | 6.58 | 6.53 | 0.534 | 199.63 | 193.51 | 1.17 | 1.5 |
| main_medium | ftonly_exact | 2000 | 2000 | 1242.22 | 1235.56 | 6.66 | 5.93 | 0.539 | 166.01 | 159.73 | 1.17 | 1.5 |
| main_large | joint | 2000 | 2000 | 2169.78 | 2166.1 | 3.68 | 8.69 | 0.17 | 283.28 | 279.71 | 2.28 | 2.85 |
| main_large | ftonly_exact | 2000 | 2000 | 2176.84 | 2171.94 | 4.9 | 9.55 | 0.226 | 300.36 | 295.57 | 2.26 | 2.85 |

## precision

| case | reps | objective | objective_hw_pct | waiting | waiting_hw_pct | paired_diff | paired_diff_hw | paired_diff_hw_pct_of_objective | unpaired_diff_hw |
|---|---|---|---|---|---|---|---|---|---|
| joint_medium_0 | 100 | 183.29 | 1.83 | 23.65 | 14.14 | 0.934 | 1.546 | 0.844 | 5.363 |
| joint_medium_0 | 200 | 181.43 | 1.29 | 21.79 | 10.75 | 0.215 | 0.976 | 0.538 | 3.75 |
| joint_medium_0 | 500 | 179.51 | 0.72 | 19.87 | 6.45 | -0.289 | 0.552 | 0.308 | 2.052 |
| joint_medium_0 | 1000 | 179.43 | 0.51 | 19.78 | 4.56 | -0.189 | 0.38 | 0.212 | 1.431 |
| ftonly_large_0 | 100 | 319.35 | 1.38 | 34.33 | 12.79 | 0.536 | 1.114 | 0.349 | 5.741 |
| ftonly_large_0 | 200 | 317.57 | 1.1 | 32.56 | 10.72 | 0.936 | 0.787 | 0.248 | 4.56 |
| ftonly_large_0 | 500 | 317.25 | 0.68 | 32.25 | 6.68 | 1.034 | 0.509 | 0.16 | 2.789 |
| ftonly_large_0 | 1000 | 317.8 | 0.49 | 32.79 | 4.74 | 0.897 | 0.382 | 0.12 | 2.004 |
