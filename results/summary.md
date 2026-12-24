# E000025 results

| (Turns, constants) | Arm | Accuracy | Picked the stale (initial) value | Mean tokens | Tokens vs reread_full |
|---|---|---|---|---|---|
| (4, 24) | reread_full | 97.9% | 0.0% | 2934 | 100.0% |
| (4, 24) | latest_only | 98.5% | 0.0% | 582 | 19.8% |
| (4, 24) | diff | 99.6% | 0.0% | 742 | 25.3% |
| (4, 24) | unchanged_marker | 97.1% | 0.0% | 2293 | 78.2% |
| (8, 24) | reread_full | 97.3% | 0.0% | 5288 | 100.0% |
| (8, 24) | latest_only | 99.2% | 0.0% | 582 | 11.0% |
| (8, 24) | diff | 99.6% | 0.0% | 901 | 17.0% |
| (8, 24) | unchanged_marker | 97.3% | 0.0% | 3944 | 74.6% |
| (4, 48) | reread_full | 96.9% | 0.0% | 5553 | 100.0% |
| (4, 48) | latest_only | 93.5% | 0.0% | 1106 | 19.9% |
| (4, 48) | diff | 99.6% | 0.0% | 1264 | 22.8% |
| (4, 48) | unchanged_marker | 97.3% | 0.0% | 4281 | 77.1% |
| (8, 48) | reread_full | 94.0% | 0.2% | 9933 | 100.0% |
| (8, 48) | latest_only | 94.8% | 0.0% | 1098 | 11.1% |
| (8, 48) | diff | 99.6% | 0.0% | 1415 | 14.2% |
| (8, 48) | unchanged_marker | 93.1% | 0.0% | 7310 | 73.6% |

## Confirmatory (equivalence within ±5 pp, 90% bootstrap CI, per (turns, constants) group; family of 4)

- 4 turns, 24 constants: diff − reread_full = +1.7 pp (90% CI +0.6, +2.9); equivalent; tokens 25.3% of reread_full (≥50% saving).
- 8 turns, 24 constants: diff − reread_full = +2.3 pp (90% CI +1.0, +3.5); equivalent; tokens 17.0% of reread_full (≥50% saving).
- 4 turns, 48 constants: diff − reread_full = +2.7 pp (90% CI +1.2, +4.2); equivalent; tokens 22.8% of reread_full (≥50% saving).
- 8 turns, 48 constants: diff − reread_full = +5.6 pp (90% CI +3.8, +7.5); equivalence not shown; tokens 14.2% of reread_full (≥50% saving).

## Exploratory (95% bootstrap CI of the paired difference)

- 4 turns, 24 constants, latest_only − reread_full: +0.6 pp (-1.0, +2.3)
- 4 turns, 24 constants, diff − latest_only: +1.0 pp (+0.0, +2.3)
- 4 turns, 24 constants, unchanged_marker − reread_full: -0.8 pp (-1.9, +0.0)
- 8 turns, 24 constants, latest_only − reread_full: +1.9 pp (+0.2, +3.5)
- 8 turns, 24 constants, diff − latest_only: +0.4 pp (-0.6, +1.5)
- 8 turns, 24 constants, unchanged_marker − reread_full: +0.0 pp (-1.7, +1.7)
- 4 turns, 48 constants, latest_only − reread_full: -3.3 pp (-6.0, -0.8)
- 4 turns, 48 constants, diff − latest_only: +6.0 pp (+4.0, +8.3)
- 4 turns, 48 constants, unchanged_marker − reread_full: +0.4 pp (-0.8, +1.7)
- 8 turns, 48 constants, latest_only − reread_full: +0.8 pp (-1.9, +3.5)
- 8 turns, 48 constants, diff − latest_only: +4.8 pp (+2.7, +6.9)
- 8 turns, 48 constants, unchanged_marker − reread_full: -0.8 pp (-2.5, +0.8)
