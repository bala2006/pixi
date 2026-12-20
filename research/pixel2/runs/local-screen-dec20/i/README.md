# Experiment I • E weighting and H paired lessons

[Protocol](protocol.md) · [Predictions](answers-I.json) · [Scores](scores-I.json) · [Runtime](runtime-I.json) · [Reproduction](REPRODUCE.md) · [Decision](decision.md)

| Arm | Step | Seconds | Updates | Examples | Distinct prompts | Target tokens/s | Peak GiB | Reserved GiB | Padding |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E | 13723 | 600.31 | 1179 | 9432 | 6360 | 257.35 | 3.727 | 4.164 | 3.31% |
| F | 13685 | 601.52 | 1141 | 9128 | 9128 | 143.83 | 3.626 | 4.045 | 3.61% |
| G | 13316 | 601.64 | 772 | 6176 | 6176 | 169.50 | 3.727 | 4.164 | 4.68% |
| H | 13114 | 600.08 | 570 | 4560 | 4402 | 116.63 | 3.728 | 4.137 | 6.28% |
| I | 13072 | 600.12 | 528 | 4224 | 4092 | 108.77 | 3.733 | 4.143 | 4.68% |

Throughput uses historical target positions including terminators for consistency. H masks final newline loss. I uses uniform weights including newline. Different wall-time runs do not isolate causal speed effects.

| Updates | E seconds | F | G | H | I |
|---|---:|---:|---:|---:|---:|
| 1 | 2.02 | 1.58 | 4.08 | 4.78 | 0.91 |
| 100 | 92.45 | 72.25 | 94.52 | 204.33 | 202.25 |
| 200 | 134.02 | 129.08 | 135.95 | 284.67 | 302.24 |
| 300 | 172.86 | 202.47 | 179.3 | 359.02 | 399.06 |
| 400 | 208.36 | 252.48 | 268.58 | 451.14 | 489.02 |
| 500 | 261.84 | 333.66 | 351.97 | 539.44 | 578.0 |

## Main panel and offline simulator

| Mode | Total /80 | Android /40 | Action /16 | Screen /16 | Path /8 | General /40 | Logic /8 | Empty actions /16 | Invalid screens /16 | Ranked screen /16 | Raw goals /8 | Ranked goals /8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E Flash | 15 | 12 | 9 | 3 | 0 | 3 | 2 | 0 | 12 | 11 | 0 | 1 |
| E Pro | 14 | 11 | 9 | 2 | 0 | 3 | 2 | 0 | 13 | 10 | 0 | 1 |
| F Flash | 17 | 13 | 6 | 7 | 0 | 4 | 1 | 0 | 8 | 12 | 0 | 1 |
| F Pro | 14 | 11 | 5 | 6 | 0 | 3 | 1 | 0 | 8 | 13 | 0 | 1 |
| G Flash | 16 | 13 | 11 | 2 | 0 | 3 | 1 | 0 | 13 | 9 | 0 | 1 |
| G Pro | 14 | 11 | 9 | 2 | 0 | 3 | 1 | 0 | 12 | 9 | 0 | 1 |
| H Flash | 10 | 6 | 2 | 4 | 0 | 4 | 3 | 2 | 10 | 8 | 0 | 1 |
| H Pro | 10 | 6 | 2 | 4 | 0 | 4 | 3 | 2 | 8 | 9 | 0 | 1 |
| I Flash | 13 | 9 | 4 | 5 | 0 | 4 | 3 | 0 | 9 | 10 | 0 | 1 |
| I Pro | 13 | 9 | 4 | 5 | 0 | 4 | 3 | 0 | 8 | 10 | 0 | 1 |
| H300 Flash | 9 | 5 | 0 | 5 | 0 | 4 | 3 | 1 | 10 | 9 | 0 | 1 |
| H300 Pro | 9 | 5 | 0 | 5 | 0 | 4 | 3 | 3 | 10 | 9 | 0 | 1 |
| I300 Flash | 8 | 4 | 0 | 4 | 0 | 4 | 3 | 13 | 10 | 9 | 0 | 1 |
| I300 Pro | 9 | 4 | 0 | 4 | 0 | 5 | 3 | 11 | 11 | 10 | 0 | 1 |

## Independent transfer and acquisition checks

For pairs, both answers must be correct. The last column uses intentionally familiar I prompts for all checkpoints. These are separate from the main test.

| Mode | Age pairs /6 | Polarity pairs /6 | Equation pairs /6 | Left side /12 | Number /12 | Familiar labels /8 | Acquisition |
|---|---:|---:|---:|---:|---:|---:|---:|
| E Flash | 0 | 0 | 0 | 0 | 0 | 0 | 16/40 |
| E Pro | 0 | 0 | 0 | 0 | 0 | 0 | 16/40 |
| F Flash | 0 | 0 | 0 | 1 | 0 | 0 | 16/40 |
| F Pro | 0 | 0 | 0 | 1 | 0 | 0 | 15/40 |
| G Flash | 0 | 1 | 0 | 0 | 0 | 0 | 15/40 |
| G Pro | 0 | 0 | 0 | 0 | 0 | 0 | 15/40 |
| H Flash | 0 | 6 | 0 | 12 | 0 | 0 | 14/40 |
| H Pro | 0 | 6 | 0 | 12 | 0 | 0 | 14/40 |
| I Flash | 0 | 6 | 0 | 12 | 0 | 0 | 17/40 |
| I Pro | 0 | 6 | 0 | 12 | 0 | 0 | 18/40 |
| H300 Flash | 0 | 0 | 0 | 12 | 0 | 0 | 13/40 |
| H300 Pro | 0 | 0 | 0 | 12 | 0 | 0 | 13/40 |
| I300 Flash | 0 | 0 | 0 | 12 | 0 | 0 | 18/40 |
| I300 Pro | 0 | 0 | 0 | 12 | 0 | 0 | 15/40 |

## Paired changes on the main panel

- I versus E Flash gained 5 and lost 7.
- I versus F Flash gained 4 and lost 8.
- I versus G Flash gained 5 and lost 8.
- I versus H Flash gained 3 and lost 0.
- I versus E Pro gained 5 and lost 6.
- I versus F Pro gained 5 and lost 6.
- I versus G Pro gained 5 and lost 6.
- I versus H Pro gained 3 and lost 0.
