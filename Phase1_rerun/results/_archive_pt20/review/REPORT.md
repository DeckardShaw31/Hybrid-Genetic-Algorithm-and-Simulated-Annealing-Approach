# Review experiments: summary

Generated 2026-12-03 16:39 from Phase1_rerun/results/review.

## A. Multi-start local search (no GA, no SA) with the budget of the paired SO-HGASA run

Gaps (%) to the optimum of the complete enumeration, all final plans evaluated on the enumeration's common replications (5,000). msls: load-based starting plans; msls_random: random starting plans; so_hgasa / so_hgasa_basic: the runs of the manuscript (Tables 12-14).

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
| wang_high | so_hgasa_basic | 10 | 167.118 | True | 7.929 | 20.994 | 57.572 | 0 | 253.5 | 1597.5 |  |
| wang_high | so_hgasa | 10 | 167.118 | True | 0.0 | 0.0 | 0.0 | 10 | 135 | 604.4 |  |
| wang_high | msls | 10 | 167.1176 | True | 0.0 | 0.0 | 0.0 | 10 | 135 | 857.8 | 12 |
| wang_high | msls_random | 10 | 167.1176 | True | 3.105 | 27.479 | 57.28 | 0 | 135 | 860.8 | 2.5 |
| wang_high | phi0 | 10 | 167.1176 | True | 7.93 | 20.184 | 57.573 | 0 | 260 | 2198.2 |  |
| wang_high | phi0.1 | 10 | 167.1176 | True | 0.0 | 0.0 | 0.0 | 10 | 146.6 | 978.7 |  |
| wang_high | phi0.4 | 10 | 167.1176 | True | 0.0 | 0.0 | 0.0 | 10 | 126.9 | 752.0 |  |
| wang_high | phi0.6 | 10 | 167.1176 | True | 0.0 | 0.0 | 0.0 | 10 | 128.9 | 866.5 |  |
| wang_high | phi1 | 10 | 167.1176 | True | 0.0 | 0.0 | 0.0 | 10 | 130.1 | 1019.7 |  |
| wang_problem2 | so_hgasa_basic | 10 | 156.953 | True | 0.0 | 2.522 | 8.292 | 1 | 199.9 | 1250.8 |  |
| wang_problem2 | so_hgasa | 10 | 156.953 | True | 0.0 | 0.088 | 0.219 | 5 | 169.2 | 728.6 |  |
| wang_problem2 | msls | 10 | 156.9534 | True | 0.0 | 0.011 | 0.112 | 9 | 169.2 | 1111.9 | 7.6 |
| wang_problem2 | msls_random | 10 | 156.9534 | True | 0.0 | 2.043 | 5.887 | 2 | 169.2 | 1089.4 | 1.9 |
| wang_problem2 | phi0 | 10 | 156.9534 | True | 0.0 | 0.883 | 2.287 | 3 | 232.7 | 1752.2 |  |
| wang_problem2 | phi0.1 | 10 | 156.9534 | True | 0.0 | 0.11 | 0.219 | 4 | 196.7 | 1074.4 |  |
| wang_problem2 | phi0.4 | 10 | 156.9534 | True | 0.0 | 0.087 | 0.219 | 6 | 152.7 | 789.7 |  |
| wang_problem2 | phi0.6 | 10 | 156.9534 | True | 0.0 | 0.077 | 0.219 | 5 | 150 | 1014.2 |  |
| wang_problem2 | phi1 | 10 | 156.9534 | True | 0.0 | 0.088 | 0.219 | 5 | 141 | 993.8 |  |
| medium_po_0 | so_hgasa_basic | 10 | 91.322 | True | 0.0 | 3.837 | 8.576 | 1 | 207.8 | 497.7 |  |
| medium_po_0 | so_hgasa | 10 | 91.322 | True | 0.0 | 0.375 | 1.03 | 6 | 169 | 482.4 |  |
| medium_po_0 | msls | 10 | 91.322 | True | 0.0 | 0.0 | 0.0 | 10 | 169 | 556.2 | 10.6 |
| medium_po_0 | msls_random | 10 | 91.322 | True | 0.0 | 2.468 | 4.165 | 1 | 169 | 560.7 | 2.3 |
| medium_po_0 | phi0 | 10 | 91.322 | True | 0.0 | 1.591 | 3.492 | 1 | 228.9 | 641.1 |  |
| medium_po_0 | phi0.1 | 10 | 91.322 | True | 0.0 | 0.297 | 1.031 | 7 | 188.1 | 554.4 |  |
| medium_po_0 | phi0.4 | 10 | 91.322 | True | 0.0 | 0.091 | 0.905 | 9 | 139.7 | 456.4 |  |
| medium_po_0 | phi0.6 | 10 | 91.322 | True | 0.0 | 0.091 | 0.905 | 9 | 133.2 | 436.8 |  |
| medium_po_0 | phi1 | 10 | 91.322 | True | 0.0 | 0.0 | 0.0 | 10 | 129.5 | 360.9 |  |
| medium_po_1 | so_hgasa_basic | 10 | 90.322 | True | 0.559 | 3.364 | 7.562 | 0 | 188.7 | 440.2 |  |
| medium_po_1 | so_hgasa | 10 | 90.322 | True | 0.0 | 0.118 | 0.626 | 8 | 162.5 | 430.9 |  |
| medium_po_1 | msls | 10 | 90.3215 | True | 0.0 | 0.0 | 0.0 | 10 | 162.5 | 529.5 | 9.5 |
| medium_po_1 | msls_random | 10 | 90.3215 | True | 0.0 | 2.683 | 3.835 | 1 | 162.5 | 515.4 | 2.4 |
| medium_po_1 | phi0 | 10 | 90.3215 | True | 0.559 | 1.853 | 3.17 | 0 | 209.9 | 621.9 |  |
| medium_po_1 | phi0.1 | 10 | 90.3215 | True | 0.0 | 0.244 | 0.626 | 6 | 179.1 | 611.6 |  |
| medium_po_1 | phi0.4 | 10 | 90.3215 | True | 0.0 | 0.256 | 2.559 | 9 | 149.8 | 542.3 |  |
| medium_po_1 | phi0.6 | 10 | 90.3215 | True | 0.0 | 0.0 | 0.0 | 10 | 133.9 | 414.8 |  |
| medium_po_1 | phi1 | 10 | 90.3215 | True | 0.0 | 0.0 | 0.0 | 10 | 129.2 | 468.4 |  |
| medium_po_2 | so_hgasa_basic | 10 | 90.314 | True | 0.0 | 2.003 | 3.776 | 2 | 209.6 | 488.7 |  |
| medium_po_2 | so_hgasa | 10 | 90.314 | True | 0.0 | 0.235 | 0.626 | 6 | 162.9 | 425.5 |  |
| medium_po_2 | msls | 10 | 90.3138 | True | 0.0 | 0.063 | 0.626 | 9 | 162.9 | 528.5 | 9.2 |
| medium_po_2 | msls_random | 10 | 90.3138 | True | 0.0 | 1.945 | 3.826 | 1 | 162.9 | 501.5 | 2.3 |
| medium_po_2 | phi0 | 10 | 90.3138 | True | 0.0 | 0.592 | 2.55 | 3 | 228.9 | 717.5 |  |
| medium_po_2 | phi0.1 | 10 | 90.3138 | True | 0.0 | 0.488 | 3.083 | 6 | 193.7 | 560.0 |  |
| medium_po_2 | phi0.4 | 10 | 90.3138 | True | 0.0 | 0.117 | 0.626 | 8 | 136.4 | 352.7 |  |
| medium_po_2 | phi0.6 | 10 | 90.3138 | True | 0.0 | 0.117 | 0.626 | 8 | 135.4 | 491.0 |  |
| medium_po_2 | phi1 | 10 | 90.3138 | True | 0.0 | 0.0 | 0.0 | 10 | 124.4 | 473.1 |  |
| medium_po_3 | so_hgasa_basic | 10 | 90.284 | True | 0.534 | 3.021 | 6.235 | 0 | 212.8 | 496.7 |  |
| medium_po_3 | so_hgasa | 10 | 90.284 | True | 0.0 | 0.0 | 0.0 | 10 | 155.9 | 445.9 |  |
| medium_po_3 | msls | 10 | 90.2842 | True | 0.0 | 0.0 | 0.0 | 10 | 155.9 | 491.2 | 9.6 |
| medium_po_3 | msls_random | 10 | 90.2842 | True | 0.0 | 2.932 | 9.563 | 2 | 155.9 | 482.0 | 2 |
| medium_po_3 | phi0 | 10 | 90.2842 | True | 0.534 | 1.51 | 4.869 | 0 | 232 | 851.9 |  |
| medium_po_3 | phi0.1 | 10 | 90.2842 | True | 0.0 | 0.481 | 3.129 | 6 | 188.4 | 515.5 |  |
| medium_po_3 | phi0.4 | 10 | 90.2842 | True | 0.0 | 0.0 | 0.0 | 10 | 136.6 | 386.5 |  |
| medium_po_3 | phi0.6 | 10 | 90.2842 | True | 0.0 | 0.0 | 0.0 | 10 | 134.1 | 409.2 |  |
| medium_po_3 | phi1 | 10 | 90.2842 | True | 0.0 | 0.0 | 0.0 | 10 | 124.2 | 458.6 |  |
| medium_po_4 | so_hgasa_basic | 10 | 90.294 | True | 0.556 | 4.561 | 9.336 | 0 | 198.2 | 456.8 |  |
| medium_po_4 | so_hgasa | 10 | 90.294 | True | 0.0 | 0.307 | 0.615 | 5 | 164 | 475.1 |  |
| medium_po_4 | msls | 10 | 90.2937 | True | 0.0 | 0.0 | 0.0 | 10 | 164 | 523.3 | 9.3 |
| medium_po_4 | msls_random | 10 | 90.2937 | True | 0.0 | 2.465 | 8.555 | 2 | 164 | 537.9 | 2.2 |
| medium_po_4 | phi0 | 10 | 90.2937 | True | 0.556 | 2.627 | 8.555 | 0 | 223.8 | 820.3 |  |
| medium_po_4 | phi0.1 | 10 | 90.2937 | True | 0.0 | 0.609 | 3.074 | 4 | 192.8 | 523.8 |  |
| medium_po_4 | phi0.4 | 10 | 90.2937 | True | 0.0 | 0.061 | 0.614 | 9 | 147.7 | 403.9 |  |
| medium_po_4 | phi0.6 | 10 | 90.2937 | True | 0.0 | 0.0 | 0.0 | 10 | 128.9 | 398.6 |  |
| medium_po_4 | phi1 | 10 | 90.2937 | True | 0.0 | 0.0 | 0.0 | 10 | 129.3 | 498.9 |  |
| medium_po_5 | so_hgasa_basic | 10 | 88.418 | True | 0.0 | 4.863 | 8.294 | 1 | 205.4 | 408.6 |  |
| medium_po_5 | so_hgasa | 10 | 88.418 | True | 0.0 | 0.041 | 0.066 | 2 | 163.7 | 334.9 |  |
| medium_po_5 | msls | 10 | 88.4177 | True | 0.0 | 0.011 | 0.066 | 4 | 163.7 | 520.3 | 9.9 |
| medium_po_5 | msls_random | 10 | 88.4177 | True | 0.0 | 1.039 | 3.115 | 2 | 163.7 | 487.8 | 2.6 |
| medium_po_5 | phi0 | 10 | 88.4177 | True | 0.0 | 0.487 | 2.384 | 3 | 240.9 | 769.3 |  |
| medium_po_5 | phi0.1 | 10 | 88.4177 | True | 0.0 | 0.036 | 0.066 | 2 | 177.9 | 554.2 |  |
| medium_po_5 | phi0.4 | 10 | 88.4177 | True | 0.0 | 0.036 | 0.066 | 2 | 143.3 | 364.2 |  |
| medium_po_5 | phi0.6 | 10 | 88.4177 | True | 0.0 | 0.03 | 0.066 | 2 | 146.3 | 421.1 |  |
| medium_po_5 | phi1 | 10 | 88.4177 | True | 0.0 | 0.017 | 0.066 | 4 | 138.5 | 461.8 |  |
| medium_po_6 | so_hgasa_basic | 10 | 88.37 | True | 0.0 | 3.841 | 10.449 | 1 | 192.6 | 387.4 |  |
| medium_po_6 | so_hgasa | 10 | 88.37 | True | 0.0 | 0.048 | 0.089 | 3 | 163 | 327.2 |  |
| medium_po_6 | msls | 10 | 88.3696 | True | 0.0 | 0.01 | 0.016 | 4 | 163 | 512.1 | 9.8 |
| medium_po_6 | msls_random | 10 | 88.3696 | True | 0.0 | 2.353 | 7.435 | 3 | 163 | 499.6 | 1.9 |
| medium_po_6 | phi0 | 10 | 88.3696 | True | 0.0 | 1.515 | 5.532 | 3 | 218.1 | 720.6 |  |
| medium_po_6 | phi0.1 | 10 | 88.3696 | True | 0.0 | 0.269 | 2.391 | 4 | 170.1 | 499.2 |  |
| medium_po_6 | phi0.4 | 10 | 88.3696 | True | 0.0 | 0.032 | 0.09 | 4 | 147.9 | 437.1 |  |
| medium_po_6 | phi0.6 | 10 | 88.3696 | True | 0.0 | 0.028 | 0.09 | 2 | 147.4 | 474.2 |  |
| medium_po_6 | phi1 | 10 | 88.3696 | True | 0.0 | 0.008 | 0.016 | 5 | 143.7 | 491.6 |  |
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
| joint_medium_1 | so_hgasa_basic | 10 | 177.8146 | True | 1.611 | 4.002 | 9.112 | 0 | 247.6 | 1232.1 |  |
| joint_medium_1 | so_hgasa | 10 | 177.8146 | True | 0.0 | 0.153 | 0.253 | 3 | 258.9 | 728.7 |  |
| joint_medium_1 | msls | 10 | 177.8146 | True | 0.0 | 0.113 | 0.467 | 6 | 258.9 | 993.2 | 3.3 |
| joint_medium_1 | msls_random | 10 | 177.8146 | True | 0.128 | 3.029 | 8.047 | 0 | 258.9 | 981.4 | 1.3 |
| joint_medium_1 | phi0 | 10 | 177.8146 | True | 0.0 | 0.579 | 2.366 | 3 | 338.1 | 1242.8 |  |
| joint_medium_1 | phi0.1 | 10 | 177.8146 | True | 0.205 | 0.25 | 0.531 | 0 | 263 | 979.0 |  |
| joint_medium_1 | phi0.4 | 10 | 177.8146 | True | 0.0 | 0.269 | 0.708 | 2 | 237.3 | 879.5 |  |
| joint_medium_1 | phi0.6 | 10 | 177.8146 | True | 0.0 | 0.401 | 2.935 | 4 | 245.6 | 913.3 |  |
| joint_medium_1 | phi1 | 10 | 177.8146 | True | 0.0 | 0.159 | 0.268 | 3 | 220.3 | 812.1 |  |
| joint_medium_2 | so_hgasa_basic | 10 | 177.7853 | True | 0.22 | 1.582 | 3.349 | 0 | 251.4 | 1253.0 |  |
| joint_medium_2 | so_hgasa | 10 | 177.7853 | True | 0.0 | 0.575 | 2.976 | 2 | 249.8 | 688.2 |  |
| joint_medium_2 | msls | 10 | 177.7853 | True | 0.0 | 0.151 | 0.27 | 3 | 249.8 | 978.2 | 2.9 |
| joint_medium_2 | msls_random | 10 | 177.7853 | True | 0.136 | 7.012 | 23.389 | 0 | 249.8 | 963.0 | 1.2 |
| joint_medium_2 | phi0 | 10 | 177.7853 | True | 0.0 | 0.428 | 2.42 | 2 | 295.7 | 1091.3 |  |
| joint_medium_2 | phi0.1 | 10 | 177.7853 | True | 0.0 | 0.286 | 1.35 | 2 | 258.5 | 952.3 |  |
| joint_medium_2 | phi0.4 | 10 | 177.7853 | True | 0.0 | 0.232 | 0.573 | 2 | 225.1 | 830.3 |  |
| joint_medium_2 | phi0.6 | 10 | 177.7853 | True | 0.0 | 0.151 | 0.27 | 3 | 225.8 | 839.4 |  |
| joint_medium_2 | phi1 | 10 | 177.7853 | True | 0.0 | 0.169 | 0.27 | 3 | 223.5 | 836.6 |  |
| joint_medium_3 | so_hgasa_basic | 10 | 177.6049 | True | 0.282 | 1.973 | 5.038 | 0 | 238.1 | 1166.0 |  |
| joint_medium_3 | so_hgasa | 10 | 177.6049 | True | 0.127 | 0.318 | 0.572 | 0 | 247.9 | 690.2 |  |
| joint_medium_3 | msls | 10 | 177.6049 | True | 0.0 | 0.19 | 0.412 | 3 | 247.9 | 958.0 | 2.8 |
| joint_medium_3 | msls_random | 10 | 177.6049 | True | 0.229 | 2.239 | 10.905 | 0 | 247.9 | 901.1 | 1.6 |
| joint_medium_3 | phi0 | 10 | 177.6049 | True | 0.0 | 0.256 | 0.613 | 3 | 300.7 | 1110.5 |  |
| joint_medium_3 | phi0.1 | 10 | 177.6049 | True | 0.0 | 0.48 | 1.982 | 1 | 267.1 | 998.7 |  |
| joint_medium_3 | phi0.4 | 10 | 177.6049 | True | 0.0 | 0.349 | 1.194 | 1 | 247.8 | 907.6 |  |
| joint_medium_3 | phi0.6 | 10 | 177.6049 | True | 0.0 | 0.547 | 2.647 | 1 | 230.4 | 848.2 |  |
| joint_medium_3 | phi1 | 10 | 177.6049 | True | 0.0 | 0.211 | 0.573 | 3 | 219.1 | 815.0 |  |
| joint_medium_4 | so_hgasa_basic | 10 | 177.6589 | True | 0.954 | 3.526 | 7.196 | 0 | 236.5 | 1140.1 |  |
| joint_medium_4 | so_hgasa | 10 | 177.6589 | True | 0.0 | 0.248 | 0.508 | 1 | 251.3 | 686.2 |  |
| joint_medium_4 | msls | 10 | 177.6589 | True | 0.0 | 0.171 | 0.508 | 4 | 251.3 | 955.4 | 2.9 |
| joint_medium_4 | msls_random | 10 | 177.6589 | True | 0.0 | 4.459 | 19.394 | 2 | 251.3 | 943.6 | 1.4 |
| joint_medium_4 | phi0 | 10 | 177.6589 | True | 0.0 | 0.558 | 2.82 | 2 | 312.9 | 1179.8 |  |
| joint_medium_4 | phi0.1 | 10 | 177.6589 | True | 0.0 | 0.227 | 0.508 | 2 | 267.3 | 985.1 |  |
| joint_medium_4 | phi0.4 | 10 | 177.6589 | True | 0.0 | 0.298 | 1.638 | 3 | 233.7 | 934.8 |  |
| joint_medium_4 | phi0.6 | 10 | 177.6589 | True | 0.0 | 0.299 | 0.573 | 2 | 223.3 | 848.7 |  |
| joint_medium_4 | phi1 | 10 | 177.6589 | True | 0.0 | 0.403 | 2.193 | 2 | 215 | 821.2 |  |
| joint_medium_5 | so_hgasa_basic | 10 | 172.761 | True | 0.785 | 3.633 | 7.059 | 0 | 242.7 | 947.2 |  |
| joint_medium_5 | so_hgasa | 10 | 172.761 | True | 0.0 | 0.816 | 2.381 | 1 | 256.9 | 632.1 |  |
| joint_medium_5 | msls | 10 | 172.761 | True | 0.0 | 0.558 | 0.937 | 3 | 256.9 | 968.8 | 3.1 |
| joint_medium_5 | msls_random | 10 | 172.761 | True | 0.0 | 2.32 | 5.496 | 1 | 256.9 | 920.1 | 1.6 |
| joint_medium_5 | phi0 | 10 | 172.761 | True | 0.0 | 0.786 | 2.468 | 3 | 302.3 | 1128.3 |  |
| joint_medium_5 | phi0.1 | 10 | 172.761 | True | 0.0 | 0.412 | 0.937 | 3 | 269.9 | 820.1 |  |
| joint_medium_5 | phi0.4 | 10 | 172.761 | True | 0.0 | 0.329 | 0.936 | 4 | 254.9 | 847.2 |  |
| joint_medium_5 | phi0.6 | 10 | 172.761 | True | 0.0 | 0.424 | 0.816 | 3 | 230 | 847.9 |  |
| joint_medium_5 | phi1 | 10 | 172.761 | True | 0.0 | 0.506 | 0.937 | 3 | 222.1 | 835.1 |  |
| joint_medium_6 | so_hgasa_basic | 10 | 172.6125 | True | 0.83 | 2.879 | 6.589 | 0 | 233.2 | 842.5 |  |
| joint_medium_6 | so_hgasa | 10 | 172.6125 | True | 0.073 | 0.642 | 0.884 | 0 | 239.5 | 567.3 |  |
| joint_medium_6 | msls | 10 | 172.6125 | True | 0.0 | 0.46 | 0.884 | 4 | 239.5 | 903.0 | 3 |
| joint_medium_6 | msls_random | 10 | 172.6125 | True | 0.073 | 4.547 | 13.51 | 0 | 239.5 | 900.2 | 1.2 |
| joint_medium_6 | phi0 | 10 | 172.6125 | True | 0.0 | 0.889 | 3.882 | 2 | 283.2 | 1191.2 |  |
| joint_medium_6 | phi0.1 | 10 | 172.6125 | True | 0.0 | 0.682 | 2.26 | 1 | 258.8 | 1043.1 |  |
| joint_medium_6 | phi0.4 | 10 | 172.6125 | True | 0.073 | 0.739 | 0.884 | 0 | 215.8 | 678.8 |  |
| joint_medium_6 | phi0.6 | 10 | 172.6125 | True | 0.0 | 0.563 | 0.884 | 1 | 215.2 | 625.5 |  |
| joint_medium_6 | phi1 | 10 | 172.6125 | True | 0.0 | 0.726 | 0.884 | 1 | 206.6 | 736.6 |  |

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
| large_pt | 7 | 2126.32 | 6 | 14 | 70 | 0.022 | 0.38 | 0.729 | 4 | 9 | 70 | 0.013 | 1.057 | 1.613 | 70 | 13 | 21 | 36 |
| loadpt | 28 | 8502.7 | 23 | 55 | 280 | 0.019 | 0.376 | 1.135 | 22 | 61 | 280 | 0.041 | 0.524 | 1.398 | 280 | 79 | 100 | 101 |

### Per day

| case | best_known | so_sp_best_gap_pct | so_sp_mean_gap_pct | so_sp_runs_at_best_known | msls_best_gap_pct | msls_mean_gap_pct | msls_runs_at_best_known | msls_minus_so_mean | msls_better | equal | msls_worse |
|---|---|---|---|---|---|---|---|---|---|---|---|
| large_pt_0 | 309.5364 | 0.153 | 0.195 | 0 | 0.0 | 0.762 | 2 | 1.7557 | 3 | 1 | 6 |
| large_pt_1 | 305.7395 | 0.0 | 0.673 | 2 | 0.0 | 0.959 | 2 | 0.8754 | 4 | 2 | 4 |
| large_pt_2 | 305.7142 | 0.0 | 0.506 | 1 | 0.0 | 1.563 | 1 | 3.2336 | 1 | 3 | 6 |
| large_pt_3 | 305.4468 | 0.0 | 0.729 | 1 | 0.033 | 0.611 | 0 | -0.36 | 3 | 2 | 5 |
| large_pt_4 | 305.5539 | 0.0 | 0.377 | 1 | 0.035 | 1.613 | 0 | 3.7743 | 1 | 3 | 6 |
| large_pt_5 | 297.3344 | 0.0 | 0.157 | 8 | 0.0 | 1.383 | 4 | 3.6466 | 1 | 4 | 5 |
| large_pt_6 | 296.993 | 0.0 | 0.022 | 1 | 0.024 | 0.511 | 0 | 1.4545 | 0 | 6 | 4 |
| L0.5_pt_0 | 177.9198 | 0.0 | 1.135 | 2 | 0.0 | 0.636 | 4 | -0.888 | 5 | 4 | 1 |
| L0.5_pt_1 | 175.4262 | 0.0 | 0.409 | 1 | 0.0 | 0.293 | 3 | -0.2027 | 4 | 2 | 4 |
| L0.5_pt_2 | 175.366 | 0.0 | 0.32 | 2 | 0.0 | 0.222 | 3 | -0.1714 | 5 | 4 | 1 |
| L0.5_pt_3 | 175.2829 | 0.0 | 0.522 | 2 | 0.0 | 0.321 | 4 | -0.3522 | 5 | 4 | 1 |
| L0.5_pt_4 | 175.3126 | 0.144 | 0.583 | 0 | 0.0 | 0.199 | 3 | -0.6742 | 4 | 6 | 0 |
| L0.5_pt_5 | 171.2826 | 0.079 | 0.706 | 0 | 0.0 | 0.508 | 2 | -0.3398 | 8 | 0 | 2 |
| L0.5_pt_6 | 171.1812 | 0.0 | 0.82 | 4 | 0.0 | 0.561 | 3 | -0.4425 | 2 | 5 | 3 |
| L0.75_pt_0 | 246.3627 | 0.0 | 0.36 | 3 | 0.0 | 0.292 | 2 | -0.1681 | 4 | 3 | 3 |
| L0.75_pt_1 | 243.0383 | 0.0 | 0.342 | 2 | 0.0 | 0.7 | 3 | 0.8688 | 2 | 3 | 5 |
| L0.75_pt_2 | 243.0316 | 0.0 | 0.272 | 1 | 0.05 | 0.83 | 0 | 1.3564 | 2 | 1 | 7 |
| L0.75_pt_3 | 242.7781 | 0.0 | 0.151 | 2 | 0.0 | 0.462 | 3 | 0.7569 | 3 | 2 | 5 |
| L0.75_pt_4 | 241.9219 | 0.478 | 0.839 | 0 | 0.0 | 1.398 | 1 | 1.3533 | 4 | 1 | 5 |
| L0.75_pt_5 | 235.4668 | 0.0 | 0.419 | 3 | 0.0 | 0.785 | 2 | 0.8611 | 1 | 5 | 4 |
| L0.75_pt_6 | 235.08 | 0.0 | 0.279 | 1 | 0.0 | 0.41 | 1 | 0.3074 | 2 | 5 | 3 |
| L1.25_pt_0 | 373.0416 | 0.0 | 0.198 | 3 | 0.313 | 0.76 | 0 | 2.0978 | 0 | 3 | 7 |
| L1.25_pt_1 | 368.6048 | 0.0 | 0.118 | 2 | 0.0 | 0.195 | 1 | 0.2853 | 2 | 4 | 4 |
| L1.25_pt_2 | 368.5415 | 0.006 | 0.05 | 0 | 0.0 | 0.164 | 1 | 0.4216 | 1 | 4 | 5 |
| L1.25_pt_3 | 368.3687 | 0.01 | 0.286 | 0 | 0.0 | 0.187 | 1 | -0.3625 | 3 | 4 | 3 |
| L1.25_pt_4 | 368.442 | 0.0 | 0.131 | 2 | 0.0 | 0.23 | 1 | 0.3628 | 2 | 3 | 5 |
| L1.25_pt_5 | 359.6231 | 0.0 | 0.117 | 1 | 0.064 | 0.926 | 0 | 2.9084 | 1 | 3 | 6 |
| L1.25_pt_6 | 357.5771 | 0.0 | 0.543 | 1 | 0.221 | 1.005 | 0 | 1.6527 | 3 | 3 | 4 |
| L1.5_pt_0 | 443.364 | 0.0 | 0.187 | 5 | 0.0 | 0.355 | 6 | 0.7444 | 2 | 5 | 3 |
| L1.5_pt_1 | 435.7634 | 0.0 | 0.236 | 1 | 0.183 | 0.301 | 0 | 0.2842 | 1 | 7 | 2 |
| L1.5_pt_2 | 436.0658 | 0.0 | 0.23 | 1 | 0.095 | 0.783 | 0 | 2.4106 | 2 | 4 | 4 |
| L1.5_pt_3 | 436.171 | 0.0 | 0.0 | 10 | 0.0 | 0.162 | 9 | 0.7056 | 0 | 9 | 1 |
| L1.5_pt_4 | 435.8151 | 0.0 | 0.104 | 2 | 0.0 | 0.728 | 1 | 2.7201 | 3 | 3 | 4 |
| L1.5_pt_5 | 421.0455 | 0.0 | 0.707 | 1 | 0.0 | 0.849 | 2 | 0.5977 | 4 | 0 | 6 |
| L1.5_pt_6 | 420.8227 | 0.0 | 0.453 | 3 | 0.0 | 0.406 | 5 | -0.1999 | 4 | 3 | 3 |

## B. Joint versus sequential planning with costlier or busier nurses

Weekly sums, each plan evaluated on the same 2000 replications per day. joint: SO-HGASA with part-time shifts; seq_opt: physician-only plan, nurses by SO-HGASA; seq_equal, seq_plus1, seq_load: nurse rules of Table 18. vs_ref: paired difference to the joint plans. phys_rows_differ: days on which the physician row differs from the physician-only plan.

### seq_medium_beta2

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1102 | 254.818 | 1964.412 | 8.451 | 0.0 | 0.0 | 0.0 | 1.0 | 7 | 7 | 25 (14+11) |
| seq_equal | 1072 | 396.887 | 2023.178 | 14.471 | 58.766 | 7.517 | 2.992 | 3.02e-50 | 2 | 0 | 24 (12+12) |
| seq_plus1 | 1240 | 137.03 | 2090.535 | 4.808 | 126.122 | 4.292 | 6.42 | 0.0 | 2 | 0 | 28 (16+12) |
| seq_load | 1263 | 128.525 | 2127.989 | 4.533 | 163.576 | 4.581 | 8.327 | 0.0 | 2 | 0 | 28 (16+12) |
| seq_opt | 1127 | 241.194 | 1968.2 | 8.062 | 3.788 | 0.794 | 0.193 | 2.17e-20 | 2 | 0 | 26 (14+12) |

### seq_medium_beta1.2

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1118 | 223.423 | 1484.362 | 7.372 | 0.0 | 0.0 | 0.0 | 1.0 | 6 | 7 | 25 (14+11) |
| seq_equal | 1072 | 396.887 | 1591.978 | 14.471 | 107.616 | 8.317 | 7.25 | 2.2e-123 | 2 | 0 | 24 (12+12) |
| seq_plus1 | 1240 | 137.03 | 1524.935 | 4.808 | 40.573 | 2.979 | 2.733 | 1.12e-134 | 2 | 0 | 28 (16+12) |
| seq_load | 1263 | 128.525 | 1543.989 | 4.533 | 59.627 | 3.243 | 4.017 | 9.47e-220 | 2 | 0 | 28 (16+12) |
| seq_opt | 1146 | 208.478 | 1491.375 | 7.124 | 7.013 | 0.795 | 0.472 | 1.19e-62 | 5 | 0 | 26 (14+12) |

### seq_medium_triage7

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1286 | 154.815 | 1297.237 | 5.26 | 0.0 | 0.0 | 0.0 | 1.0 | 3 | 3 | 29 (17+12) |
| seq_equal | 1072 | 765.867 | 1777.785 | 30.79 | 480.547 | 26.626 | 37.044 | 1.8e-213 | 2 | 0 | 24 (12+12) |
| seq_plus1 | 1240 | 204.088 | 1309.922 | 7.31 | 12.684 | 2.657 | 0.978 | 2.04e-20 | 2 | 0 | 28 (16+12) |
| seq_load | 1345 | 125.534 | 1314.628 | 4.517 | 17.391 | 1.487 | 1.341 | 1.57e-103 | 2 | 0 | 30 (18+12) |
| seq_opt | 1287 | 154.228 | 1298.152 | 5.278 | 0.915 | 0.288 | 0.071 | 5.86e-10 | 4 | 0 | 29 (17+12) |

### seq_large_beta2

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 1955 | 394.39 | 3470.759 | 11.966 | 0.0 | 0.0 | 0.0 | 1.0 | 7 | 5 | 42 (22+20) |
| seq_equal | 1836 | 1099.849 | 3934.342 | 40.066 | 463.583 | 30.13 | 13.357 | 3.77e-165 | 7 | 0 | 40 (20+20) |
| seq_plus1 | 2004 | 352.352 | 3505.74 | 11.253 | 34.981 | 2.744 | 1.008 | 2.7e-120 | 7 | 0 | 43 (23+20) |
| seq_load | 2395 | 148.43 | 4083.463 | 4.511 | 612.704 | 8.016 | 17.653 | 0.0 | 7 | 0 | 52 (32+20) |
| seq_opt | 1964 | 382.168 | 3471.935 | 11.622 | 1.176 | 0.601 | 0.034 | 0.000127 | 7 | 0 | 42 (22+20) |

### seq_large_beta1.2

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 2037 | 292.796 | 2590.245 | 8.678 | 0.0 | 0.0 | 0.0 | 1.0 | 7 | 7 | 45 (25+20) |
| seq_equal | 1836 | 1099.849 | 3183.142 | 40.066 | 592.897 | 33.223 | 22.89 | 9.91e-210 | 7 | 0 | 40 (20+20) |
| seq_plus1 | 2004 | 352.352 | 2620.14 | 11.253 | 29.895 | 3.962 | 1.154 | 4.34e-47 | 7 | 0 | 43 (23+20) |
| seq_load | 2395 | 148.43 | 2885.063 | 4.511 | 294.818 | 4.688 | 11.382 | 0.0 | 7 | 0 | 52 (32+20) |
| seq_opt | 2050 | 278.887 | 2594.817 | 8.407 | 4.572 | 0.743 | 0.177 | 2.12e-32 | 7 | 0 | 45 (25+20) |

### seq_large_triage7

| label | paid_hours | waiting_h | objective | objective_hw | vs_ref_diff | vs_ref_diff_hw | vs_ref_diff_pct | vs_ref_p_value | pt_days | phys_rows_differ | roster |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint | 2192 | 254.283 | 2231.859 | 7.781 | 0.0 | 0.0 | 0.0 | 1.0 | 7 | 5 | 47 (27+20) |
| seq_equal | 1836 | 2812.507 | 4634.847 | 94.44 | 2402.988 | 88.973 | 107.668 | 0.0 | 7 | 0 | 40 (20+20) |
| seq_plus1 | 2004 | 758.229 | 2586.769 | 27.735 | 354.91 | 21.67 | 15.902 | 7.02e-183 | 7 | 0 | 43 (23+20) |
| seq_load | 2484 | 157.295 | 2365.932 | 4.841 | 134.073 | 3.388 | 6.007 | 0.0 | 7 | 0 | 54 (34+20) |
| seq_opt | 2193 | 249.743 | 2231.883 | 7.653 | 0.024 | 0.497 | 0.001 | 0.926 | 7 | 0 | 47 (27+20) |
