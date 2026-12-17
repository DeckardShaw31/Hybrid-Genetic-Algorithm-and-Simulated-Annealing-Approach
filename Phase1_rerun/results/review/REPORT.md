# Review experiments: summary

Generated 2026-12-17 00:46 from Phase1_rerun/results/review.

## A. Multi-start local search (no GA, no SA) with the budget of the paired SO-HGASA run

Gaps (%) to the optimum of the complete enumeration, all final plans evaluated on the enumeration's common replications (5,000). msls: load-based starting plans; msls_random: random starting plans; so_hgasa / so_hgasa_basic: the runs of the manuscript (Table 4 and Tables D.5-D.8 of the online supplement).

| group | method | cases | cases_best_run_optimal | runs_at_optimum_plan | runs | max_best_gap_pct | max_mean_gap_pct | avg_mean_gap_pct | worst_run_gap_pct |
|---|---|---|---|---|---|---|---|---|---|
| po | so_hgasa_basic | 10 | 5 | 6 | 100 | 7.929 | 20.994 | 5.168 | 57.572 |
| po | so_hgasa | 10 | 10 | 62 | 100 | 0.0 | 0.375 | 0.153 | 2.314 |
| po | msls | 10 | 10 | 85 | 100 | 0.0 | 0.063 | 0.014 | 0.626 |
| po | msls_random | 10 | 9 | 15 | 100 | 3.105 | 27.479 | 4.863 | 57.28 |
| po | phi0 | 10 | 5 | 13 | 100 | 7.93 | 20.184 | 3.286 | 57.573 |
| po | phi0.1 | 10 | 10 | 56 | 100 | 0.0 | 0.609 | 0.292 | 3.129 |
| po | phi0.4 | 10 | 10 | 75 | 100 | 0.0 | 0.256 | 0.076 | 2.559 |
| po | phi0.6 | 10 | 10 | 76 | 100 | 0.0 | 0.117 | 0.034 | 0.905 |
| po | phi1 | 10 | 10 | 83 | 100 | 0.0 | 0.088 | 0.016 | 0.459 |
| po | seedonly | 10 | 10 | 56 | 100 | 0.0 | 0.968 | 0.483 | 4.461 |
| ftonly | so_hgasa | 14 | 14 | 101 | 140 | 0.0 | 0.122 | 0.044 | 0.535 |
| ftonly | msls | 14 | 14 | 101 | 140 | 0.0 | 0.072 | 0.025 | 0.296 |
| ftonly | msls_random | 14 | 14 | 102 | 140 | 0.0 | 1.626 | 0.373 | 14.406 |
| joint | so_hgasa_basic | 7 | 0 | 0 | 70 | 1.611 | 4.002 | 2.863 | 9.112 |
| joint | so_hgasa | 7 | 5 | 12 | 70 | 0.127 | 0.816 | 0.415 | 2.976 |
| joint | msls | 7 | 7 | 31 | 70 | 0.0 | 0.558 | 0.238 | 0.937 |
| joint | msls_random | 7 | 2 | 3 | 70 | 0.229 | 7.012 | 4.073 | 23.389 |
| joint | phi0 | 7 | 7 | 19 | 70 | 0.0 | 0.889 | 0.561 | 3.882 |
| joint | phi0.1 | 7 | 6 | 15 | 70 | 0.205 | 0.682 | 0.369 | 2.26 |
| joint | phi0.4 | 7 | 6 | 19 | 70 | 0.073 | 0.739 | 0.33 | 1.638 |
| joint | phi0.6 | 7 | 7 | 19 | 70 | 0.0 | 0.563 | 0.356 | 2.935 |
| joint | phi1 | 7 | 7 | 21 | 70 | 0.0 | 0.726 | 0.321 | 2.193 |
| joint | seedonly | 7 | 4 | 5 | 70 | 0.937 | 2.988 | 2.21 | 6.674 |

### Per case

| case | method | runs | optimum | optimum_reproduced | best_gap_pct | mean_gap_pct | max_gap_pct | runs_at_optimum_plan | mean_distinct_plans | mean_runtime_s | mean_starts |
|---|---|---|---|---|---|---|---|---|---|---|---|
| wang_base | so_hgasa_basic | 10 | 89.877 | True | 0.409 | 2.676 | 5.205 | 0 | 201.2 | 692.3 |  |
| wang_base | so_hgasa | 10 | 89.877 | True | 0.0 | 0.323 | 2.314 | 7 | 160.6 | 338.8 |  |
| wang_base | msls | 10 | 89.8772 | True | 0.0 | 0.046 | 0.459 | 9 | 160.6 | 364.0 | 8.6 |
| wang_base | msls_random | 10 | 89.8772 | True | 0.0 | 3.224 | 8.294 | 1 | 160.6 | 428.5 | 2.3 |
| wang_base | phi0 | 10 | 89.8772 | True | 0.409 | 1.614 | 2.989 | 0 | 217.7 | 680.8 |  |
| wang_base | phi0.1 | 10 | 89.8772 | True | 0.0 | 0.386 | 2.989 | 7 | 183 | 489.5 |  |
| wang_base | phi0.4 | 10 | 89.8772 | True | 0.0 | 0.082 | 0.409 | 8 | 147.6 | 375.6 |  |
| wang_base | phi0.6 | 10 | 89.8772 | True | 0.0 | 0.0 | 0.0 | 10 | 137.7 | 403.5 |  |
| wang_base | phi1 | 10 | 89.8772 | True | 0.0 | 0.046 | 0.459 | 9 | 133.3 | 363.3 |  |
| wang_base | seedonly | 10 | 89.8772 | True | 0.0 | 0.632 | 3.085 | 6 | 152.6 | 470.9 |  |
| wang_high | so_hgasa_basic | 10 | 167.118 | True | 7.929 | 20.994 | 57.572 | 0 | 253.5 | 1597.5 |  |
| wang_high | so_hgasa | 10 | 167.118 | True | 0.0 | 0.0 | 0.0 | 10 | 135 | 604.4 |  |
| wang_high | msls | 10 | 167.1176 | True | 0.0 | 0.0 | 0.0 | 10 | 135 | 857.8 | 12 |
| wang_high | msls_random | 10 | 167.1176 | True | 3.105 | 27.479 | 57.28 | 0 | 135 | 860.8 | 2.5 |
| wang_high | phi0 | 10 | 167.1176 | True | 7.93 | 20.184 | 57.573 | 0 | 260 | 2198.2 |  |
| wang_high | phi0.1 | 10 | 167.1176 | True | 0.0 | 0.0 | 0.0 | 10 | 146.6 | 978.7 |  |
| wang_high | phi0.4 | 10 | 167.1176 | True | 0.0 | 0.0 | 0.0 | 10 | 126.9 | 752.0 |  |
| wang_high | phi0.6 | 10 | 167.1176 | True | 0.0 | 0.0 | 0.0 | 10 | 128.9 | 866.5 |  |
| wang_high | phi1 | 10 | 167.1176 | True | 0.0 | 0.0 | 0.0 | 10 | 130.1 | 1019.7 |  |
| wang_high | seedonly | 10 | 167.1176 | True | 0.0 | 0.0 | 0.0 | 10 | 134.4 | 1146.4 |  |
| wang_problem2 | so_hgasa_basic | 10 | 156.953 | True | 0.0 | 2.522 | 8.292 | 1 | 199.9 | 1250.8 |  |
| wang_problem2 | so_hgasa | 10 | 156.953 | True | 0.0 | 0.088 | 0.219 | 5 | 169.2 | 728.6 |  |
| wang_problem2 | msls | 10 | 156.9534 | True | 0.0 | 0.011 | 0.112 | 9 | 169.2 | 1111.9 | 7.6 |
| wang_problem2 | msls_random | 10 | 156.9534 | True | 0.0 | 2.043 | 5.887 | 2 | 169.2 | 1089.4 | 1.9 |
| wang_problem2 | phi0 | 10 | 156.9534 | True | 0.0 | 0.883 | 2.287 | 3 | 232.7 | 1752.2 |  |
| wang_problem2 | phi0.1 | 10 | 156.9534 | True | 0.0 | 0.11 | 0.219 | 4 | 196.7 | 1074.4 |  |
| wang_problem2 | phi0.4 | 10 | 156.9534 | True | 0.0 | 0.087 | 0.219 | 6 | 152.7 | 789.7 |  |
| wang_problem2 | phi0.6 | 10 | 156.9534 | True | 0.0 | 0.077 | 0.219 | 5 | 150 | 1014.2 |  |
| wang_problem2 | phi1 | 10 | 156.9534 | True | 0.0 | 0.088 | 0.219 | 5 | 141 | 993.8 |  |
| wang_problem2 | seedonly | 10 | 156.9534 | True | 0.0 | 0.546 | 1.686 | 3 | 153.1 | 1189.7 |  |
| medium_po_0 | so_hgasa_basic | 10 | 91.322 | True | 0.0 | 3.837 | 8.576 | 1 | 207.8 | 497.7 |  |
| medium_po_0 | so_hgasa | 10 | 91.322 | True | 0.0 | 0.375 | 1.03 | 6 | 169 | 482.4 |  |
| medium_po_0 | msls | 10 | 91.322 | True | 0.0 | 0.0 | 0.0 | 10 | 169 | 556.2 | 10.6 |
| medium_po_0 | msls_random | 10 | 91.322 | True | 0.0 | 2.468 | 4.165 | 1 | 169 | 560.7 | 2.3 |
| medium_po_0 | phi0 | 10 | 91.322 | True | 0.0 | 1.591 | 3.492 | 1 | 228.9 | 641.1 |  |
| medium_po_0 | phi0.1 | 10 | 91.322 | True | 0.0 | 0.297 | 1.031 | 7 | 188.1 | 554.4 |  |
| medium_po_0 | phi0.4 | 10 | 91.322 | True | 0.0 | 0.091 | 0.905 | 9 | 139.7 | 456.4 |  |
| medium_po_0 | phi0.6 | 10 | 91.322 | True | 0.0 | 0.091 | 0.905 | 9 | 133.2 | 436.8 |  |
| medium_po_0 | phi1 | 10 | 91.322 | True | 0.0 | 0.0 | 0.0 | 10 | 129.5 | 360.9 |  |
| medium_po_0 | seedonly | 10 | 91.322 | True | 0.0 | 0.877 | 3.475 | 5 | 158.6 | 709.2 |  |
| medium_po_1 | so_hgasa_basic | 10 | 90.322 | True | 0.559 | 3.364 | 7.562 | 0 | 188.7 | 440.2 |  |
| medium_po_1 | so_hgasa | 10 | 90.322 | True | 0.0 | 0.118 | 0.626 | 8 | 162.5 | 430.9 |  |
| medium_po_1 | msls | 10 | 90.3215 | True | 0.0 | 0.0 | 0.0 | 10 | 162.5 | 529.5 | 9.5 |
| medium_po_1 | msls_random | 10 | 90.3215 | True | 0.0 | 2.683 | 3.835 | 1 | 162.5 | 515.4 | 2.4 |
| medium_po_1 | phi0 | 10 | 90.3215 | True | 0.559 | 1.853 | 3.17 | 0 | 209.9 | 621.9 |  |
| medium_po_1 | phi0.1 | 10 | 90.3215 | True | 0.0 | 0.244 | 0.626 | 6 | 179.1 | 611.6 |  |
| medium_po_1 | phi0.4 | 10 | 90.3215 | True | 0.0 | 0.256 | 2.559 | 9 | 149.8 | 542.3 |  |
| medium_po_1 | phi0.6 | 10 | 90.3215 | True | 0.0 | 0.0 | 0.0 | 10 | 133.9 | 414.8 |  |
| medium_po_1 | phi1 | 10 | 90.3215 | True | 0.0 | 0.0 | 0.0 | 10 | 129.2 | 468.4 |  |
| medium_po_1 | seedonly | 10 | 90.3215 | True | 0.0 | 0.473 | 3.543 | 7 | 154.4 | 710.5 |  |
| medium_po_2 | so_hgasa_basic | 10 | 90.314 | True | 0.0 | 2.003 | 3.776 | 2 | 209.6 | 488.7 |  |
| medium_po_2 | so_hgasa | 10 | 90.314 | True | 0.0 | 0.235 | 0.626 | 6 | 162.9 | 425.5 |  |
| medium_po_2 | msls | 10 | 90.3138 | True | 0.0 | 0.063 | 0.626 | 9 | 162.9 | 528.5 | 9.2 |
| medium_po_2 | msls_random | 10 | 90.3138 | True | 0.0 | 1.945 | 3.826 | 1 | 162.9 | 501.5 | 2.3 |
| medium_po_2 | phi0 | 10 | 90.3138 | True | 0.0 | 0.592 | 2.55 | 3 | 228.9 | 717.5 |  |
| medium_po_2 | phi0.1 | 10 | 90.3138 | True | 0.0 | 0.488 | 3.083 | 6 | 193.7 | 560.0 |  |
| medium_po_2 | phi0.4 | 10 | 90.3138 | True | 0.0 | 0.117 | 0.626 | 8 | 136.4 | 352.7 |  |
| medium_po_2 | phi0.6 | 10 | 90.3138 | True | 0.0 | 0.117 | 0.626 | 8 | 135.4 | 491.0 |  |
| medium_po_2 | phi1 | 10 | 90.3138 | True | 0.0 | 0.0 | 0.0 | 10 | 124.4 | 473.1 |  |
| medium_po_2 | seedonly | 10 | 90.3138 | True | 0.0 | 0.851 | 3.427 | 5 | 150.3 | 703.2 |  |
| medium_po_3 | so_hgasa_basic | 10 | 90.284 | True | 0.534 | 3.021 | 6.235 | 0 | 212.8 | 496.7 |  |
| medium_po_3 | so_hgasa | 10 | 90.284 | True | 0.0 | 0.0 | 0.0 | 10 | 155.9 | 445.9 |  |
| medium_po_3 | msls | 10 | 90.2842 | True | 0.0 | 0.0 | 0.0 | 10 | 155.9 | 491.2 | 9.6 |
| medium_po_3 | msls_random | 10 | 90.2842 | True | 0.0 | 2.932 | 9.563 | 2 | 155.9 | 482.0 | 2 |
| medium_po_3 | phi0 | 10 | 90.2842 | True | 0.534 | 1.51 | 4.869 | 0 | 232 | 851.9 |  |
| medium_po_3 | phi0.1 | 10 | 90.2842 | True | 0.0 | 0.481 | 3.129 | 6 | 188.4 | 515.5 |  |
| medium_po_3 | phi0.4 | 10 | 90.2842 | True | 0.0 | 0.0 | 0.0 | 10 | 136.6 | 386.5 |  |
| medium_po_3 | phi0.6 | 10 | 90.2842 | True | 0.0 | 0.0 | 0.0 | 10 | 134.1 | 409.2 |  |
| medium_po_3 | phi1 | 10 | 90.2842 | True | 0.0 | 0.0 | 0.0 | 10 | 124.2 | 458.6 |  |
| medium_po_3 | seedonly | 10 | 90.2842 | True | 0.0 | 0.0 | 0.0 | 10 | 149.8 | 596.8 |  |
| medium_po_4 | so_hgasa_basic | 10 | 90.294 | True | 0.556 | 4.561 | 9.336 | 0 | 198.2 | 456.8 |  |
| medium_po_4 | so_hgasa | 10 | 90.294 | True | 0.0 | 0.307 | 0.615 | 5 | 164 | 475.1 |  |
| medium_po_4 | msls | 10 | 90.2937 | True | 0.0 | 0.0 | 0.0 | 10 | 164 | 523.3 | 9.3 |
| medium_po_4 | msls_random | 10 | 90.2937 | True | 0.0 | 2.465 | 8.555 | 2 | 164 | 537.9 | 2.2 |
| medium_po_4 | phi0 | 10 | 90.2937 | True | 0.556 | 2.627 | 8.555 | 0 | 223.8 | 820.3 |  |
| medium_po_4 | phi0.1 | 10 | 90.2937 | True | 0.0 | 0.609 | 3.074 | 4 | 192.8 | 523.8 |  |
| medium_po_4 | phi0.4 | 10 | 90.2937 | True | 0.0 | 0.061 | 0.614 | 9 | 147.7 | 403.9 |  |
| medium_po_4 | phi0.6 | 10 | 90.2937 | True | 0.0 | 0.0 | 0.0 | 10 | 128.9 | 398.6 |  |
| medium_po_4 | phi1 | 10 | 90.2937 | True | 0.0 | 0.0 | 0.0 | 10 | 129.3 | 498.9 |  |
| medium_po_4 | seedonly | 10 | 90.2937 | True | 0.0 | 0.968 | 4.461 | 5 | 152.4 | 591.4 |  |
| medium_po_5 | so_hgasa_basic | 10 | 88.418 | True | 0.0 | 4.863 | 8.294 | 1 | 205.4 | 408.6 |  |
| medium_po_5 | so_hgasa | 10 | 88.418 | True | 0.0 | 0.041 | 0.066 | 2 | 163.7 | 334.9 |  |
| medium_po_5 | msls | 10 | 88.4177 | True | 0.0 | 0.011 | 0.066 | 4 | 163.7 | 520.3 | 9.9 |
| medium_po_5 | msls_random | 10 | 88.4177 | True | 0.0 | 1.039 | 3.115 | 2 | 163.7 | 487.8 | 2.6 |
| medium_po_5 | phi0 | 10 | 88.4177 | True | 0.0 | 0.487 | 2.384 | 3 | 240.9 | 769.3 |  |
| medium_po_5 | phi0.1 | 10 | 88.4177 | True | 0.0 | 0.036 | 0.066 | 2 | 177.9 | 554.2 |  |
| medium_po_5 | phi0.4 | 10 | 88.4177 | True | 0.0 | 0.036 | 0.066 | 2 | 143.3 | 364.2 |  |
| medium_po_5 | phi0.6 | 10 | 88.4177 | True | 0.0 | 0.03 | 0.066 | 2 | 146.3 | 421.1 |  |
| medium_po_5 | phi1 | 10 | 88.4177 | True | 0.0 | 0.017 | 0.066 | 4 | 138.5 | 461.8 |  |
| medium_po_5 | seedonly | 10 | 88.4177 | True | 0.0 | 0.433 | 2.362 | 2 | 152.2 | 578.2 |  |
| medium_po_6 | so_hgasa_basic | 10 | 88.37 | True | 0.0 | 3.841 | 10.449 | 1 | 192.6 | 387.4 |  |
| medium_po_6 | so_hgasa | 10 | 88.37 | True | 0.0 | 0.048 | 0.089 | 3 | 163 | 327.2 |  |
| medium_po_6 | msls | 10 | 88.3696 | True | 0.0 | 0.01 | 0.016 | 4 | 163 | 512.1 | 9.8 |
| medium_po_6 | msls_random | 10 | 88.3696 | True | 0.0 | 2.353 | 7.435 | 3 | 163 | 499.6 | 1.9 |
| medium_po_6 | phi0 | 10 | 88.3696 | True | 0.0 | 1.515 | 5.532 | 3 | 218.1 | 720.6 |  |
| medium_po_6 | phi0.1 | 10 | 88.3696 | True | 0.0 | 0.269 | 2.391 | 4 | 170.1 | 499.2 |  |
| medium_po_6 | phi0.4 | 10 | 88.3696 | True | 0.0 | 0.032 | 0.09 | 4 | 147.9 | 437.1 |  |
| medium_po_6 | phi0.6 | 10 | 88.3696 | True | 0.0 | 0.028 | 0.09 | 2 | 147.4 | 474.2 |  |
| medium_po_6 | phi1 | 10 | 88.3696 | True | 0.0 | 0.008 | 0.016 | 5 | 143.7 | 491.6 |  |
| medium_po_6 | seedonly | 10 | 88.3696 | True | 0.0 | 0.048 | 0.09 | 3 | 154.2 | 559.8 |  |
| ftonly_medium_0 | so_hgasa | 10 | 180.4462 | True | 0.0 | 0.0 | 0.0 | 10 | 228.5 | 1393.3 |  |
| ftonly_medium_0 | msls | 10 | 180.4462 | True | 0.0 | 0.0 | 0.0 | 10 | 228.5 | 922.9 | 8.4 |
| ftonly_medium_0 | msls_random | 10 | 180.4462 | True | 0.0 | 0.0 | 0.0 | 10 | 228.5 | 877.9 | 3.1 |
| ftonly_medium_1 | so_hgasa | 10 | 178.1794 | True | 0.0 | 0.026 | 0.261 | 9 | 220.8 | 1331.1 |  |
| ftonly_medium_1 | msls | 10 | 178.1794 | True | 0.0 | 0.026 | 0.261 | 9 | 220.8 | 852.2 | 8.8 |
| ftonly_medium_1 | msls_random | 10 | 178.1794 | True | 0.0 | 0.026 | 0.261 | 9 | 220.8 | 831.2 | 3.2 |
| ftonly_medium_2 | so_hgasa | 10 | 178.1764 | True | 0.0 | 0.0 | 0.0 | 10 | 224.6 | 1248.0 |  |
| ftonly_medium_2 | msls | 10 | 178.1764 | True | 0.0 | 0.0 | 0.0 | 10 | 224.6 | 869.7 | 7.8 |
| ftonly_medium_2 | msls_random | 10 | 178.1764 | True | 0.0 | 0.0 | 0.0 | 10 | 224.6 | 836.6 | 3 |
| ftonly_medium_3 | so_hgasa | 10 | 178.012 | True | 0.0 | 0.059 | 0.296 | 8 | 220.5 | 1253.5 |  |
| ftonly_medium_3 | msls | 10 | 178.012 | True | 0.0 | 0.059 | 0.296 | 8 | 220.5 | 848.1 | 7.8 |
| ftonly_medium_3 | msls_random | 10 | 178.012 | True | 0.0 | 0.059 | 0.296 | 8 | 220.5 | 843.3 | 3.3 |
| ftonly_medium_4 | so_hgasa | 10 | 178.0347 | True | 0.0 | 0.059 | 0.296 | 8 | 226.8 | 1138.4 |  |
| ftonly_medium_4 | msls | 10 | 178.0347 | True | 0.0 | 0.059 | 0.296 | 8 | 226.8 | 877.2 | 8.7 |
| ftonly_medium_4 | msls_random | 10 | 178.0347 | True | 0.0 | 0.059 | 0.296 | 8 | 226.8 | 845.8 | 2.8 |
| ftonly_medium_5 | so_hgasa | 10 | 174.1714 | True | 0.0 | 0.024 | 0.12 | 8 | 228.6 | 945.5 |  |
| ftonly_medium_5 | msls | 10 | 174.1714 | True | 0.0 | 0.072 | 0.12 | 4 | 228.6 | 868.0 | 9.4 |
| ftonly_medium_5 | msls_random | 10 | 174.1714 | True | 0.0 | 0.048 | 0.12 | 6 | 228.6 | 832.5 | 3.8 |
| ftonly_medium_6 | so_hgasa | 10 | 174.0455 | True | 0.0 | 0.032 | 0.054 | 4 | 225.2 | 924.9 |  |
| ftonly_medium_6 | msls | 10 | 174.0455 | True | 0.0 | 0.032 | 0.054 | 4 | 225.2 | 853.9 | 9.4 |
| ftonly_medium_6 | msls_random | 10 | 174.0455 | True | 0.0 | 0.027 | 0.054 | 5 | 225.2 | 824.5 | 2.7 |
| ftonly_large_0 | so_hgasa | 10 | 317.7433 | True | 0.0 | 0.0 | 0.0 | 10 | 250.4 | 3279.8 |  |
| ftonly_large_0 | msls | 10 | 317.7433 | True | 0.0 | 0.0 | 0.0 | 10 | 250.4 | 1928.2 | 5 |
| ftonly_large_0 | msls_random | 10 | 317.7433 | True | 0.0 | 0.0 | 0.0 | 10 | 250.4 | 1850.5 | 2.2 |
| ftonly_large_1 | so_hgasa | 10 | 314.2554 | True | 0.0 | 0.09 | 0.516 | 3 | 244.6 | 3208.6 |  |
| ftonly_large_1 | msls | 10 | 314.2554 | True | 0.0 | 0.018 | 0.037 | 5 | 244.6 | 1840.7 | 5.7 |
| ftonly_large_1 | msls_random | 10 | 314.2554 | True | 0.0 | 1.626 | 14.406 | 5 | 244.6 | 1805.1 | 2.1 |
| ftonly_large_2 | so_hgasa | 10 | 314.1368 | True | 0.0 | 0.086 | 0.535 | 2 | 238.5 | 3121.9 |  |
| ftonly_large_2 | msls | 10 | 314.1368 | True | 0.0 | 0.028 | 0.047 | 4 | 238.5 | 1824.7 | 4.8 |
| ftonly_large_2 | msls_random | 10 | 314.1368 | True | 0.0 | 0.664 | 5.021 | 4 | 238.5 | 1779.7 | 2.1 |
| ftonly_large_3 | so_hgasa | 10 | 313.933 | True | 0.0 | 0.122 | 0.512 | 4 | 250 | 3180.7 |  |
| ftonly_large_3 | msls | 10 | 313.933 | True | 0.0 | 0.024 | 0.06 | 6 | 250 | 1938.5 | 6 |
| ftonly_large_3 | msls_random | 10 | 313.933 | True | 0.0 | 0.222 | 1.591 | 6 | 250 | 1971.2 | 2.4 |
| ftonly_large_4 | so_hgasa | 10 | 314.0615 | True | 0.0 | 0.117 | 0.525 | 5 | 255 | 3240.7 |  |
| ftonly_large_4 | msls | 10 | 314.0615 | True | 0.0 | 0.038 | 0.054 | 3 | 255 | 1939.5 | 5.2 |
| ftonly_large_4 | msls_random | 10 | 314.0615 | True | 0.0 | 1.411 | 13.894 | 5 | 255 | 1953.3 | 2.2 |
| ftonly_large_5 | so_hgasa | 10 | 303.2941 | True | 0.0 | 0.0 | 0.0 | 10 | 262.1 | 3254.8 |  |
| ftonly_large_5 | msls | 10 | 303.2941 | True | 0.0 | 0.0 | 0.0 | 10 | 262.1 | 1917.5 | 5.8 |
| ftonly_large_5 | msls_random | 10 | 303.2941 | True | 0.0 | 0.219 | 1.651 | 8 | 262.1 | 1811.2 | 2.4 |
| ftonly_large_6 | so_hgasa | 10 | 303.0572 | True | 0.0 | 0.0 | 0.0 | 10 | 266.3 | 2920.1 |  |
| ftonly_large_6 | msls | 10 | 303.0572 | True | 0.0 | 0.0 | 0.0 | 10 | 266.3 | 1971.1 | 5.8 |
| ftonly_large_6 | msls_random | 10 | 303.0572 | True | 0.0 | 0.861 | 8.052 | 8 | 266.3 | 2011.6 | 1.8 |
| joint_medium_0 | so_hgasa_basic | 10 | 180.4462 | True | 0.314 | 2.446 | 4.587 | 0 | 243.3 | 1228.5 |  |
| joint_medium_0 | so_hgasa | 10 | 180.4462 | True | 0.0 | 0.155 | 0.814 | 5 | 243.1 | 684.6 |  |
| joint_medium_0 | msls | 10 | 180.4462 | True | 0.0 | 0.02 | 0.102 | 8 | 243.1 | 980.0 | 2.6 |
| joint_medium_0 | msls_random | 10 | 180.4462 | True | 0.102 | 4.902 | 16.161 | 0 | 243.1 | 928.8 | 1.3 |
| joint_medium_0 | phi0 | 10 | 180.4462 | True | 0.0 | 0.433 | 1.728 | 4 | 317.4 | 1212.1 |  |
| joint_medium_0 | phi0.1 | 10 | 180.4462 | True | 0.0 | 0.248 | 1.606 | 6 | 256.9 | 974.7 |  |
| joint_medium_0 | phi0.4 | 10 | 180.4462 | True | 0.0 | 0.091 | 0.564 | 7 | 221.8 | 838.2 |  |
| joint_medium_0 | phi0.6 | 10 | 180.4462 | True | 0.0 | 0.108 | 0.532 | 5 | 226.6 | 853.8 |  |
| joint_medium_0 | phi1 | 10 | 180.4462 | True | 0.0 | 0.073 | 0.29 | 6 | 234.4 | 887.5 |  |
| joint_medium_0 | seedonly | 10 | 180.4462 | True | 0.0 | 1.496 | 4.525 | 1 | 195.5 | 1012.2 |  |
| joint_medium_1 | so_hgasa_basic | 10 | 177.8146 | True | 1.611 | 4.002 | 9.112 | 0 | 247.6 | 1232.1 |  |
| joint_medium_1 | so_hgasa | 10 | 177.8146 | True | 0.0 | 0.153 | 0.253 | 3 | 258.9 | 728.7 |  |
| joint_medium_1 | msls | 10 | 177.8146 | True | 0.0 | 0.113 | 0.467 | 6 | 258.9 | 993.2 | 3.3 |
| joint_medium_1 | msls_random | 10 | 177.8146 | True | 0.128 | 3.029 | 8.047 | 0 | 258.9 | 981.4 | 1.3 |
| joint_medium_1 | phi0 | 10 | 177.8146 | True | 0.0 | 0.579 | 2.366 | 3 | 338.1 | 1242.8 |  |
| joint_medium_1 | phi0.1 | 10 | 177.8146 | True | 0.205 | 0.25 | 0.531 | 0 | 263 | 979.0 |  |
| joint_medium_1 | phi0.4 | 10 | 177.8146 | True | 0.0 | 0.269 | 0.708 | 2 | 237.3 | 879.5 |  |
| joint_medium_1 | phi0.6 | 10 | 177.8146 | True | 0.0 | 0.401 | 2.935 | 4 | 245.6 | 913.3 |  |
| joint_medium_1 | phi1 | 10 | 177.8146 | True | 0.0 | 0.159 | 0.268 | 3 | 220.3 | 812.1 |  |
| joint_medium_1 | seedonly | 10 | 177.8146 | True | 0.0 | 1.987 | 4.921 | 2 | 203.2 | 1002.6 |  |
| joint_medium_2 | so_hgasa_basic | 10 | 177.7853 | True | 0.22 | 1.582 | 3.349 | 0 | 251.4 | 1253.0 |  |
| joint_medium_2 | so_hgasa | 10 | 177.7853 | True | 0.0 | 0.575 | 2.976 | 2 | 249.8 | 688.2 |  |
| joint_medium_2 | msls | 10 | 177.7853 | True | 0.0 | 0.151 | 0.27 | 3 | 249.8 | 978.2 | 2.9 |
| joint_medium_2 | msls_random | 10 | 177.7853 | True | 0.136 | 7.012 | 23.389 | 0 | 249.8 | 963.0 | 1.2 |
| joint_medium_2 | phi0 | 10 | 177.7853 | True | 0.0 | 0.428 | 2.42 | 2 | 295.7 | 1091.3 |  |
| joint_medium_2 | phi0.1 | 10 | 177.7853 | True | 0.0 | 0.286 | 1.35 | 2 | 258.5 | 952.3 |  |
| joint_medium_2 | phi0.4 | 10 | 177.7853 | True | 0.0 | 0.232 | 0.573 | 2 | 225.1 | 830.3 |  |
| joint_medium_2 | phi0.6 | 10 | 177.7853 | True | 0.0 | 0.151 | 0.27 | 3 | 225.8 | 839.4 |  |
| joint_medium_2 | phi1 | 10 | 177.7853 | True | 0.0 | 0.169 | 0.27 | 3 | 223.5 | 836.6 |  |
| joint_medium_2 | seedonly | 10 | 177.7853 | True | 0.0 | 2.238 | 5.637 | 1 | 200.6 | 1011.7 |  |
| joint_medium_3 | so_hgasa_basic | 10 | 177.6049 | True | 0.282 | 1.973 | 5.038 | 0 | 238.1 | 1166.0 |  |
| joint_medium_3 | so_hgasa | 10 | 177.6049 | True | 0.127 | 0.318 | 0.572 | 0 | 247.9 | 690.2 |  |
| joint_medium_3 | msls | 10 | 177.6049 | True | 0.0 | 0.19 | 0.412 | 3 | 247.9 | 958.0 | 2.8 |
| joint_medium_3 | msls_random | 10 | 177.6049 | True | 0.229 | 2.239 | 10.905 | 0 | 247.9 | 901.1 | 1.6 |
| joint_medium_3 | phi0 | 10 | 177.6049 | True | 0.0 | 0.256 | 0.613 | 3 | 300.7 | 1110.5 |  |
| joint_medium_3 | phi0.1 | 10 | 177.6049 | True | 0.0 | 0.48 | 1.982 | 1 | 267.1 | 998.7 |  |
| joint_medium_3 | phi0.4 | 10 | 177.6049 | True | 0.0 | 0.349 | 1.194 | 1 | 247.8 | 907.6 |  |
| joint_medium_3 | phi0.6 | 10 | 177.6049 | True | 0.0 | 0.547 | 2.647 | 1 | 230.4 | 848.2 |  |
| joint_medium_3 | phi1 | 10 | 177.6049 | True | 0.0 | 0.211 | 0.573 | 3 | 219.1 | 815.0 |  |
| joint_medium_3 | seedonly | 10 | 177.6049 | True | 0.229 | 2.407 | 5.529 | 0 | 191.3 | 945.9 |  |
| joint_medium_4 | so_hgasa_basic | 10 | 177.6589 | True | 0.954 | 3.526 | 7.196 | 0 | 236.5 | 1140.1 |  |
| joint_medium_4 | so_hgasa | 10 | 177.6589 | True | 0.0 | 0.248 | 0.508 | 1 | 251.3 | 686.2 |  |
| joint_medium_4 | msls | 10 | 177.6589 | True | 0.0 | 0.171 | 0.508 | 4 | 251.3 | 955.4 | 2.9 |
| joint_medium_4 | msls_random | 10 | 177.6589 | True | 0.0 | 4.459 | 19.394 | 2 | 251.3 | 943.6 | 1.4 |
| joint_medium_4 | phi0 | 10 | 177.6589 | True | 0.0 | 0.558 | 2.82 | 2 | 312.9 | 1179.8 |  |
| joint_medium_4 | phi0.1 | 10 | 177.6589 | True | 0.0 | 0.227 | 0.508 | 2 | 267.3 | 985.1 |  |
| joint_medium_4 | phi0.4 | 10 | 177.6589 | True | 0.0 | 0.298 | 1.638 | 3 | 233.7 | 934.8 |  |
| joint_medium_4 | phi0.6 | 10 | 177.6589 | True | 0.0 | 0.299 | 0.573 | 2 | 223.3 | 848.7 |  |
| joint_medium_4 | phi1 | 10 | 177.6589 | True | 0.0 | 0.403 | 2.193 | 2 | 215 | 821.2 |  |
| joint_medium_4 | seedonly | 10 | 177.6589 | True | 0.0 | 2.326 | 5.642 | 1 | 198.2 | 995.7 |  |
| joint_medium_5 | so_hgasa_basic | 10 | 172.761 | True | 0.785 | 3.633 | 7.059 | 0 | 242.7 | 947.2 |  |
| joint_medium_5 | so_hgasa | 10 | 172.761 | True | 0.0 | 0.816 | 2.381 | 1 | 256.9 | 632.1 |  |
| joint_medium_5 | msls | 10 | 172.761 | True | 0.0 | 0.558 | 0.937 | 3 | 256.9 | 968.8 | 3.1 |
| joint_medium_5 | msls_random | 10 | 172.761 | True | 0.0 | 2.32 | 5.496 | 1 | 256.9 | 920.1 | 1.6 |
| joint_medium_5 | phi0 | 10 | 172.761 | True | 0.0 | 0.786 | 2.468 | 3 | 302.3 | 1128.3 |  |
| joint_medium_5 | phi0.1 | 10 | 172.761 | True | 0.0 | 0.412 | 0.937 | 3 | 269.9 | 820.1 |  |
| joint_medium_5 | phi0.4 | 10 | 172.761 | True | 0.0 | 0.329 | 0.936 | 4 | 254.9 | 847.2 |  |
| joint_medium_5 | phi0.6 | 10 | 172.761 | True | 0.0 | 0.424 | 0.816 | 3 | 230 | 847.9 |  |
| joint_medium_5 | phi1 | 10 | 172.761 | True | 0.0 | 0.506 | 0.937 | 3 | 222.1 | 835.1 |  |
| joint_medium_5 | seedonly | 10 | 172.761 | True | 0.937 | 2.988 | 4.892 | 0 | 194.3 | 937.4 |  |
| joint_medium_6 | so_hgasa_basic | 10 | 172.6125 | True | 0.83 | 2.879 | 6.589 | 0 | 233.2 | 842.5 |  |
| joint_medium_6 | so_hgasa | 10 | 172.6125 | True | 0.073 | 0.642 | 0.884 | 0 | 239.5 | 567.3 |  |
| joint_medium_6 | msls | 10 | 172.6125 | True | 0.0 | 0.46 | 0.884 | 4 | 239.5 | 903.0 | 3 |
| joint_medium_6 | msls_random | 10 | 172.6125 | True | 0.073 | 4.547 | 13.51 | 0 | 239.5 | 900.2 | 1.2 |
| joint_medium_6 | phi0 | 10 | 172.6125 | True | 0.0 | 0.889 | 3.882 | 2 | 283.2 | 1191.2 |  |
| joint_medium_6 | phi0.1 | 10 | 172.6125 | True | 0.0 | 0.682 | 2.26 | 1 | 258.8 | 1043.1 |  |
| joint_medium_6 | phi0.4 | 10 | 172.6125 | True | 0.073 | 0.739 | 0.884 | 0 | 215.8 | 678.8 |  |
| joint_medium_6 | phi0.6 | 10 | 172.6125 | True | 0.0 | 0.563 | 0.884 | 1 | 215.2 | 625.5 |  |
| joint_medium_6 | phi1 | 10 | 172.6125 | True | 0.0 | 0.726 | 0.884 | 1 | 206.6 | 736.6 |  |
| joint_medium_6 | seedonly | 10 | 172.6125 | True | 0.567 | 2.027 | 6.674 | 0 | 193.8 | 859.6 |  |

## A3. Seed share phi of SO-HGASA-SP (polishing on), enumerated cases

Ten runs per case and value of phi with the seeds of the manuscript's runs; final plans on the enumeration's 5,000 replications. phi = 0.2 is the manuscript's SO-HGASA-SP. mean_seeded: load-based seeds per initial population (fewer than phi x 50 when a case has fewer distinct seeds, e.g. 10 on wang_high).

| group | phi | mean_seeded | cases | cases_best_run_optimal | runs_at_optimum_plan | runs | max_best_gap_pct | avg_mean_gap_pct | max_mean_gap_pct | worst_run_gap_pct |
|---|---|---|---|---|---|---|---|---|---|---|
| joint | 0.0 | 0 | 7 | 7 | 19 | 70 | 0.0 | 0.561 | 0.889 | 3.882 |
| joint | 0.1 | 5 | 7 | 6 | 15 | 70 | 0.205 | 0.369 | 0.682 | 2.26 |
| joint | 0.2 | 10 | 7 | 5 | 12 | 70 | 0.127 | 0.415 | 0.816 | 2.976 |
| joint | 0.4 | 20 | 7 | 6 | 19 | 70 | 0.073 | 0.33 | 0.739 | 1.638 |
| joint | 0.6 | 30 | 7 | 7 | 19 | 70 | 0.0 | 0.356 | 0.563 | 2.935 |
| joint | 1.0 | 50 | 7 | 7 | 21 | 70 | 0.0 | 0.321 | 0.726 | 2.193 |
| po | 0.0 | 0 | 10 | 5 | 13 | 100 | 7.93 | 3.286 | 20.184 | 57.573 |
| po | 0.1 | 5 | 10 | 10 | 56 | 100 | 0.0 | 0.292 | 0.609 | 3.129 |
| po | 0.2 | 10 | 10 | 10 | 62 | 100 | 0.0 | 0.153 | 0.375 | 2.314 |
| po | 0.4 | 19 | 10 | 10 | 75 | 100 | 0.0 | 0.076 | 0.256 | 2.559 |
| po | 0.6 | 28 | 10 | 10 | 76 | 100 | 0.0 | 0.034 | 0.117 | 0.905 |
| po | 1.0 | 46 | 10 | 10 | 83 | 100 | 0.0 | 0.016 | 0.088 | 0.459 |

## A2. Multi-start local search on the large instance with part-time shifts (no exact optimum)

Final plans of the ten MSLS runs (load-based starts, budget of the paired SO-HGASA-SP run) and of the ten SO-HGASA-SP runs of each day, evaluated on the same 5000 replications. Best-known: the best final plan of either method. *_sum_best_gap_pct: sum over the days of each method's best run relative to the sum of the best-known values. msls_better / equal / msls_worse: run r of MSLS against run r of SO-HGASA-SP (same seed and budget).

| group | days | best_known_sum | so_sp_days_best_known | so_sp_runs_at_best_known | so_sp_runs | so_sp_sum_best_gap_pct | so_sp_avg_mean_gap_pct | so_sp_max_mean_gap_pct | msls_days_best_known | msls_runs_at_best_known | msls_runs | msls_sum_best_gap_pct | msls_avg_mean_gap_pct | msls_max_mean_gap_pct | paired_runs | msls_better | equal | msls_worse |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| large_pt | 7 | 2170.6 | 6 | 23 | 70 | 0.001 | 0.166 | 0.358 | 4 | 12 | 70 | 0.063 | 0.673 | 2.023 | 70 | 13 | 22 | 35 |
| loadpt | 28 | 8615.61 | 27 | 88 | 280 | 0.0 | 0.178 | 0.845 | 24 | 86 | 280 | 0.006 | 0.286 | 0.786 | 280 | 75 | 118 | 87 |

### Per day

| case | best_known | so_sp_best_gap_pct | so_sp_mean_gap_pct | so_sp_runs_at_best_known | msls_best_gap_pct | msls_mean_gap_pct | msls_runs_at_best_known | msls_minus_so_mean | msls_better | equal | msls_worse |
|---|---|---|---|---|---|---|---|---|---|---|---|
| large_pt_0 | 316.4398 | 0.004 | 0.19 | 0 | 0.0 | 0.193 | 1 | 0.0066 | 5 | 2 | 3 |
| large_pt_1 | 312.0959 | 0.0 | 0.27 | 1 | 0.206 | 0.471 | 0 | 0.6298 | 3 | 3 | 4 |
| large_pt_2 | 312.0158 | 0.0 | 0.358 | 1 | 0.202 | 0.949 | 0 | 1.8445 | 2 | 2 | 6 |
| large_pt_3 | 312.4575 | 0.0 | 0.111 | 4 | 0.0 | 0.227 | 2 | 0.3639 | 1 | 2 | 7 |
| large_pt_4 | 312.5847 | 0.0 | 0.191 | 1 | 0.032 | 2.023 | 0 | 5.7243 | 2 | 1 | 7 |
| large_pt_5 | 302.6692 | 0.0 | 0.01 | 9 | 0.0 | 0.63 | 3 | 1.8751 | 0 | 4 | 6 |
| large_pt_6 | 302.3377 | 0.0 | 0.029 | 7 | 0.0 | 0.22 | 6 | 0.5777 | 0 | 8 | 2 |
| L0.5_pt_0 | 180.1327 | 0.0 | 0.033 | 6 | 0.0 | 0.037 | 5 | 0.0071 | 1 | 7 | 2 |
| L0.5_pt_1 | 177.3684 | 0.0 | 0.212 | 2 | 0.0 | 0.162 | 4 | -0.0899 | 4 | 3 | 3 |
| L0.5_pt_2 | 177.3259 | 0.0 | 0.264 | 1 | 0.0 | 0.138 | 5 | -0.2226 | 6 | 4 | 0 |
| L0.5_pt_3 | 177.2294 | 0.0 | 0.274 | 2 | 0.0 | 0.178 | 5 | -0.1716 | 4 | 4 | 2 |
| L0.5_pt_4 | 177.23 | 0.0 | 0.215 | 2 | 0.0 | 0.535 | 3 | 0.5671 | 2 | 5 | 3 |
| L0.5_pt_5 | 172.4351 | 0.0 | 0.845 | 1 | 0.0 | 0.661 | 2 | -0.3172 | 5 | 1 | 4 |
| L0.5_pt_6 | 172.3234 | 0.0 | 0.711 | 2 | 0.0 | 0.786 | 3 | 0.1297 | 4 | 3 | 3 |
| L0.75_pt_0 | 249.4326 | 0.0 | 0.15 | 1 | 0.007 | 0.047 | 0 | -0.2552 | 2 | 5 | 3 |
| L0.75_pt_1 | 246.418 | 0.0 | 0.105 | 4 | 0.0 | 0.626 | 2 | 1.2849 | 0 | 4 | 6 |
| L0.75_pt_2 | 246.3405 | 0.0 | 0.071 | 3 | 0.018 | 0.148 | 0 | 0.1882 | 1 | 4 | 5 |
| L0.75_pt_3 | 246.1789 | 0.0 | 0.214 | 1 | 0.0 | 0.12 | 1 | -0.2311 | 3 | 4 | 3 |
| L0.75_pt_4 | 246.2767 | 0.0 | 0.125 | 1 | 0.0 | 0.692 | 1 | 1.3948 | 1 | 5 | 4 |
| L0.75_pt_5 | 240.1084 | 0.0 | 0.016 | 5 | 0.0 | 0.203 | 5 | 0.4498 | 2 | 6 | 2 |
| L0.75_pt_6 | 239.9094 | 0.007 | 0.101 | 0 | 0.0 | 0.053 | 2 | -0.1173 | 3 | 7 | 0 |
| L1.25_pt_0 | 380.7699 | 0.0 | 0.188 | 4 | 0.0 | 0.228 | 4 | 0.1531 | 3 | 3 | 4 |
| L1.25_pt_1 | 374.9486 | 0.0 | 0.157 | 3 | 0.0 | 0.18 | 2 | 0.0857 | 4 | 2 | 4 |
| L1.25_pt_2 | 374.8585 | 0.0 | 0.124 | 4 | 0.0 | 0.276 | 2 | 0.5716 | 3 | 2 | 5 |
| L1.25_pt_3 | 374.6654 | 0.0 | 0.138 | 2 | 0.0 | 0.25 | 1 | 0.4199 | 2 | 5 | 3 |
| L1.25_pt_4 | 374.7804 | 0.0 | 0.186 | 1 | 0.032 | 0.323 | 0 | 0.5127 | 2 | 1 | 7 |
| L1.25_pt_5 | 364.491 | 0.0 | 0.193 | 2 | 0.0 | 0.677 | 1 | 1.7625 | 3 | 1 | 6 |
| L1.25_pt_6 | 364.3483 | 0.0 | 0.151 | 1 | 0.0 | 0.395 | 1 | 0.8896 | 4 | 3 | 3 |
| L1.5_pt_0 | 446.6625 | 0.0 | 0.039 | 5 | 0.0 | 0.138 | 6 | 0.4415 | 3 | 4 | 3 |
| L1.5_pt_1 | 439.8445 | 0.0 | 0.073 | 8 | 0.0 | 0.265 | 6 | 0.8456 | 2 | 5 | 3 |
| L1.5_pt_2 | 439.7447 | 0.0 | 0.134 | 7 | 0.0 | 0.27 | 6 | 0.5966 | 3 | 5 | 2 |
| L1.5_pt_3 | 439.4033 | 0.0 | 0.093 | 7 | 0.0 | 0.168 | 8 | 0.3284 | 2 | 6 | 2 |
| L1.5_pt_4 | 439.537 | 0.0 | 0.0 | 10 | 0.0 | 0.262 | 9 | 1.1528 | 0 | 9 | 1 |
| L1.5_pt_5 | 426.5622 | 0.0 | 0.068 | 2 | 0.073 | 0.114 | 0 | 0.1981 | 1 | 5 | 4 |
| L1.5_pt_6 | 426.2842 | 0.0 | 0.097 | 1 | 0.0 | 0.063 | 2 | -0.1437 | 5 | 5 | 0 |

## B. Joint versus sequential planning with costlier or busier nurses

Weekly sums, each plan evaluated on the same 2000 replications per day. joint: SO-HGASA with part-time shifts; seq_opt: physician-only plan, nurses by SO-HGASA; seq_equal, seq_plus1, seq_load: nurse rules of Table 10. vs_ref: paired difference to the joint plans. phys_rows_differ: days on which the physician row differs from the physician-only plan.

### seq_medium_beta2

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1098 | 259.588 | 1964.226 | 8.599 | 0.0 | 0.0 | 0.0 | 1.0 | 7 | 7 | 28 (15+13) |
| seq_equal | 1072 | 396.887 | 2023.178 | 14.471 | 58.952 | 7.283 | 3.001 | 1.53e-53 | 2 | 0 | 28 (14+14) |
| seq_plus1 | 1240 | 137.03 | 2090.535 | 4.808 | 126.308 | 4.438 | 6.43 | 0.0 | 2 | 0 | 32 (18+14) |
| seq_load | 1263 | 128.525 | 2127.989 | 4.533 | 163.762 | 4.731 | 8.337 | 0.0 | 2 | 0 | 33 (19+14) |
| seq_opt | 1123 | 246.126 | 1968.187 | 8.219 | 3.96 | 0.787 | 0.202 | 1.84e-22 | 2 | 0 | 29 (15+14) |

### seq_medium_beta1.2

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1115 | 227.487 | 1483.917 | 7.446 | 0.0 | 0.0 | 0.0 | 1.0 | 5 | 7 | 29 (16+13) |
| seq_equal | 1072 | 396.887 | 1591.978 | 14.471 | 108.061 | 8.302 | 7.282 | 1.18e-124 | 2 | 0 | 28 (14+14) |
| seq_plus1 | 1240 | 137.03 | 1524.935 | 4.808 | 41.018 | 3.081 | 2.764 | 1.52e-129 | 2 | 0 | 32 (18+14) |
| seq_load | 1263 | 128.525 | 1543.989 | 4.533 | 60.072 | 3.345 | 4.048 | 7.81e-212 | 2 | 0 | 33 (19+14) |
| seq_opt | 1146 | 207.873 | 1490.756 | 7.107 | 6.839 | 1.006 | 0.461 | 6.98e-39 | 7 | 0 | 30 (16+14) |

### seq_medium_triage7

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1275 | 162.539 | 1296.46 | 5.447 | 0.0 | 0.0 | 0.0 | 1.0 | 6 | 6 | 33 (20+13) |
| seq_equal | 1072 | 765.867 | 1777.785 | 30.79 | 481.325 | 26.493 | 37.126 | 1.05e-215 | 2 | 0 | 28 (14+14) |
| seq_plus1 | 1240 | 204.088 | 1309.922 | 7.31 | 13.462 | 2.721 | 1.038 | 8.75e-22 | 2 | 0 | 32 (18+14) |
| seq_load | 1345 | 125.534 | 1314.628 | 4.517 | 18.168 | 1.808 | 1.401 | 3.7e-79 | 2 | 0 | 35 (21+14) |
| seq_opt | 1275 | 159.818 | 1297.76 | 5.445 | 1.299 | 0.891 | 0.1 | 0.0043 | 6 | 0 | 33 (19+14) |

### seq_medium_nurse_share0.5

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1072 | 135.521 | 1106.299 | 4.63 | 0.0 | 0.0 | 0.0 | 1.0 | 2 | 0 | 28 (14+14) |
| seq_equal | 1072 | 135.521 | 1106.299 | 4.63 | 0.0 | 0.0 | 0.0 | 1.0 | 2 | 0 | 28 (14+14) |
| seq_plus1 | 1240 | 98.585 | 1203.416 | 3.438 | 97.117 | 1.42 | 8.779 | 0.0 | 2 | 0 | 32 (18+14) |
| seq_load | 1072 | 135.521 | 1106.299 | 4.63 | 0.0 | 0.0 | 0.0 | 1.0 | 2 | 0 | 28 (14+14) |
| seq_opt | 1072 | 135.521 | 1106.299 | 4.63 | 0.0 | 0.0 | 0.0 | 1.0 | 2 | 0 | 28 (14+14) |

### seq_medium_nurse_share0.6

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1082 | 149.491 | 1126.07 | 5.166 | 0.0 | 0.0 | 0.0 | 1.0 | 2 | 2 | 28 (14+14) |
| seq_equal | 1072 | 155.257 | 1126.248 | 5.267 | 0.178 | 0.422 | 0.016 | 0.409 | 2 | 0 | 28 (14+14) |
| seq_plus1 | 1240 | 101.91 | 1206.756 | 3.551 | 80.686 | 1.869 | 7.165 | 0.0 | 2 | 0 | 32 (18+14) |
| seq_load | 1088 | 147.839 | 1131.616 | 5.129 | 5.546 | 0.246 | 0.493 | 9.87e-299 | 2 | 0 | 28 (14+14) |
| seq_opt | 1072 | 155.257 | 1126.248 | 5.267 | 0.178 | 0.422 | 0.016 | 0.409 | 2 | 0 | 28 (14+14) |

### seq_medium_nurse_share0.7

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1097 | 156.429 | 1151.098 | 5.144 | 0.0 | 0.0 | 0.0 | 1.0 | 7 | 2 | 28 (14+14) |
| seq_equal | 1072 | 183.682 | 1155.122 | 6.254 | 4.024 | 1.446 | 0.35 | 5.44e-08 | 2 | 0 | 28 (14+14) |
| seq_plus1 | 1240 | 106.729 | 1211.574 | 3.709 | 60.477 | 1.701 | 5.254 | 0.0 | 2 | 0 | 32 (18+14) |
| seq_load | 1133 | 156.964 | 1176.617 | 5.433 | 25.519 | 1.175 | 2.217 | 1.22e-282 | 2 | 0 | 29 (15+14) |
| seq_opt | 1097 | 157.194 | 1151.856 | 5.176 | 0.758 | 0.218 | 0.066 | 1.1e-11 | 7 | 0 | 28 (14+14) |

### seq_medium_nurse_share0.8

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1108 | 175.541 | 1177.17 | 5.695 | 0.0 | 0.0 | 0.0 | 1.0 | 5 | 5 | 28 (15+13) |
| seq_equal | 1072 | 226.316 | 1198.696 | 7.721 | 21.527 | 2.8 | 1.829 | 9.71e-49 | 2 | 0 | 28 (14+14) |
| seq_plus1 | 1240 | 113.262 | 1218.159 | 3.94 | 40.989 | 2.188 | 3.482 | 3.67e-226 | 2 | 0 | 32 (18+14) |
| seq_load | 1208 | 129.033 | 1208.333 | 4.315 | 31.164 | 1.663 | 2.647 | 2.47e-226 | 2 | 0 | 31 (17+14) |
| seq_opt | 1123 | 166.365 | 1178.492 | 5.515 | 1.322 | 0.519 | 0.112 | 6.39e-07 | 2 | 0 | 29 (15+14) |

### seq_medium_nurse_share0.9

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1126 | 183.528 | 1204.242 | 6.045 | 0.0 | 0.0 | 0.0 | 1.0 | 7 | 6 | 29 (16+13) |
| seq_equal | 1072 | 291.41 | 1265.938 | 10.163 | 61.696 | 4.928 | 5.123 | 1.41e-116 | 2 | 0 | 28 (14+14) |
| seq_plus1 | 1240 | 122.413 | 1227.354 | 4.256 | 23.112 | 2.16 | 1.919 | 1.62e-88 | 2 | 0 | 32 (18+14) |
| seq_load | 1256 | 118.812 | 1236.549 | 4.172 | 32.307 | 2.267 | 2.683 | 2.28e-145 | 2 | 0 | 33 (19+14) |
| seq_opt | 1146 | 173.239 | 1207.961 | 5.893 | 3.719 | 0.612 | 0.309 | 1.03e-31 | 7 | 0 | 30 (16+14) |

### seq_large_beta2

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 2006 | 388.322 | 3537.627 | 11.34 | 0.0 | 0.0 | 0.0 | 1.0 | 7 | 7 | 51 (28+23) |
| seq_equal | 1878 | 1227.967 | 4091.734 | 41.943 | 554.108 | 32.881 | 15.663 | 1.79e-191 | 6 | 0 | 48 (24+24) |
| seq_plus1 | 2046 | 414.251 | 3594.888 | 13.171 | 57.261 | 4.065 | 1.619 | 1.45e-142 | 6 | 0 | 52 (28+24) |
| seq_load | 2392 | 172.872 | 4044.938 | 5.499 | 507.311 | 6.548 | 14.34 | 0.0 | 6 | 0 | 61 (37+24) |
| seq_opt | 2027 | 381.972 | 3542.665 | 11.63 | 5.038 | 1.79 | 0.142 | 3.83e-08 | 7 | 0 | 51 (27+24) |

### seq_large_beta1.2

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 2043 | 335.805 | 2635.07 | 9.362 | 0.0 | 0.0 | 0.0 | 1.0 | 7 | 7 | 52 (29+23) |
| seq_equal | 1878 | 1227.967 | 3333.334 | 41.943 | 698.264 | 35.012 | 26.499 | 5.56e-249 | 6 | 0 | 48 (24+24) |
| seq_plus1 | 2046 | 414.251 | 2702.088 | 13.171 | 67.018 | 6.331 | 2.543 | 7.43e-87 | 6 | 0 | 52 (28+24) |
| seq_load | 2392 | 172.872 | 2875.338 | 5.499 | 240.268 | 4.933 | 9.118 | 0.0 | 6 | 0 | 61 (37+24) |
| seq_opt | 2072 | 330.066 | 2641.922 | 9.93 | 6.852 | 2.373 | 0.26 | 1.71e-08 | 6 | 0 | 53 (29+24) |

### seq_large_triage7

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 2264 | 266.808 | 2279.396 | 8.103 | 0.0 | 0.0 | 0.0 | 1.0 | 5 | 7 | 58 (34+24) |
| seq_equal | 1878 | 2961.292 | 4805.96 | 92.963 | 2526.564 | 87.0 | 110.844 | 0.0 | 6 | 0 | 48 (24+24) |
| seq_plus1 | 2046 | 871.755 | 2717.984 | 30.221 | 438.588 | 23.608 | 19.241 | 2.45e-223 | 6 | 0 | 52 (28+24) |
| seq_load | 2481 | 185.952 | 2374.804 | 5.95 | 95.407 | 3.18 | 4.186 | 0.0 | 6 | 0 | 63 (39+24) |
| seq_opt | 2266 | 267.345 | 2284.454 | 8.43 | 5.058 | 1.688 | 0.222 | 4.91e-09 | 7 | 0 | 58 (34+24) |

### seq_large_nurse_share0.5

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1856 | 238.541 | 1922.605 | 6.99 | 0.0 | 0.0 | 0.0 | 1.0 | 5 | 5 | 48 (24+24) |
| seq_equal | 1878 | 218.237 | 1924.798 | 6.65 | 2.194 | 0.921 | 0.114 | 3.16e-06 | 6 | 0 | 48 (24+24) |
| seq_plus1 | 2046 | 173.521 | 2014.366 | 5.397 | 91.761 | 1.987 | 4.773 | 0.0 | 6 | 0 | 52 (28+24) |
| seq_load | 1896 | 209.882 | 1930.762 | 6.435 | 8.157 | 1.008 | 0.424 | 1.63e-53 | 6 | 0 | 48 (24+24) |
| seq_opt | 1878 | 218.237 | 1924.798 | 6.65 | 2.194 | 0.921 | 0.114 | 3.16e-06 | 6 | 0 | 48 (24+24) |

### seq_large_nurse_share0.6

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1945 | 207.634 | 1968.572 | 6.247 | 0.0 | 0.0 | 0.0 | 1.0 | 7 | 7 | 49 (25+24) |
| seq_equal | 1878 | 262.56 | 1969.25 | 7.956 | 0.678 | 1.974 | 0.034 | 0.501 | 6 | 0 | 48 (24+24) |
| seq_plus1 | 2046 | 186.212 | 2027.074 | 5.793 | 58.502 | 1.25 | 2.972 | 0.0 | 6 | 0 | 52 (28+24) |
| seq_load | 1951 | 223.087 | 1988.017 | 7.047 | 19.446 | 1.348 | 0.988 | 2.11e-148 | 6 | 0 | 50 (26+24) |
| seq_opt | 1887 | 251.658 | 1969.088 | 7.499 | 0.516 | 1.62 | 0.026 | 0.532 | 7 | 0 | 48 (24+24) |

### seq_large_nurse_share0.7

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1984 | 220.36 | 2013.708 | 6.472 | 0.0 | 0.0 | 0.0 | 1.0 | 7 | 7 | 50 (26+24) |
| seq_equal | 1878 | 339.309 | 2046.325 | 10.301 | 32.617 | 4.275 | 1.62 | 4.73e-48 | 6 | 0 | 48 (24+24) |
| seq_plus1 | 2046 | 207.382 | 2048.28 | 6.455 | 34.572 | 1.383 | 1.717 | 0.0 | 6 | 0 | 52 (28+24) |
| seq_load | 2078 | 198.523 | 2065.021 | 6.274 | 51.313 | 1.683 | 2.548 | 0.0 | 6 | 0 | 53 (29+24) |
| seq_opt | 1967 | 244.565 | 2017.507 | 7.345 | 3.799 | 1.181 | 0.189 | 3.52e-10 | 6 | 0 | 51 (27+24) |

### seq_large_nurse_share0.8

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 2008 | 255.447 | 2066.758 | 7.467 | 0.0 | 0.0 | 0.0 | 1.0 | 5 | 7 | 51 (27+24) |
| seq_equal | 1878 | 475.842 | 2183.788 | 14.692 | 117.031 | 7.812 | 5.663 | 5.09e-158 | 6 | 0 | 48 (24+24) |
| seq_plus1 | 2046 | 243.157 | 2084.135 | 7.537 | 17.377 | 1.349 | 0.841 | 1.94e-122 | 6 | 0 | 52 (28+24) |
| seq_load | 2169 | 185.924 | 2125.192 | 5.815 | 58.434 | 2.36 | 2.827 | 0.0 | 6 | 0 | 55 (31+24) |
| seq_opt | 2004 | 260.167 | 2068.821 | 7.977 | 2.063 | 1.459 | 0.1 | 0.00561 | 7 | 0 | 51 (27+24) |

### seq_large_nurse_share0.9

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 2067 | 263.259 | 2116.803 | 7.746 | 0.0 | 0.0 | 0.0 | 1.0 | 7 | 7 | 53 (29+24) |
| seq_equal | 1878 | 729.95 | 2441.457 | 23.769 | 324.654 | 17.503 | 15.337 | 8.81e-223 | 6 | 0 | 48 (24+24) |
| seq_plus1 | 2046 | 304.626 | 2145.737 | 9.499 | 28.934 | 2.915 | 1.367 | 1.99e-77 | 6 | 0 | 52 (28+24) |
| seq_load | 2275 | 177.347 | 2201.408 | 5.54 | 84.606 | 2.642 | 3.997 | 0.0 | 6 | 0 | 58 (34+24) |
| seq_opt | 2072 | 262.317 | 2119.374 | 7.893 | 2.571 | 0.59 | 0.121 | 2.49e-17 | 6 | 0 | 53 (29+24) |
