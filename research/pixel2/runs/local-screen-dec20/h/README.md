# Experiment H • Paired lessons and Android actions

[Protocol](protocol.md) · [Predictions](answers-H.json) · [Scores](scores-H.json) · [Runtime](runtime-H.json) · [Reproduction](REPRODUCE.md) · [Decision](decision.md)

| Arm | Step | Seconds | Updates | Examples | Distinct prompts | Target tokens/s | Peak GiB | Reserved GiB | Padding |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E | 13723 | 600.31 | 1179 | 9432 | 6360 | 257.35 | 3.727 | 4.164 | 3.31% |
| F | 13685 | 601.52 | 1141 | 9128 | 9128 | 143.83 | 3.626 | 4.045 | 3.61% |
| G | 13316 | 601.64 | 772 | 6176 | 6176 | 169.50 | 3.727 | 4.164 | 4.68% |
| H | 13114 | 600.08 | 570 | 4560 | 4402 | 116.63 | 3.728 | 4.137 | 6.28% |

Throughput uses historical target positions including terminators for consistency. H masks final newline loss. Different wall-time runs do not isolate causal speed effects.

| Updates | E seconds | F | G | H |
|---|---:|---:|---:|---:|
| 1 | 2.02 | 1.58 | 4.08 | 4.78 |
| 100 | 92.45 | 72.25 | 94.52 | 204.33 |
| 200 | 134.02 | 129.08 | 135.95 | 284.67 |
| 300 | 172.86 | 202.47 | 179.3 | 359.02 |
| 400 | 208.36 | 252.48 | 268.58 | 451.14 |
| 500 | 261.84 | 333.66 | 351.97 | 539.44 |

## Main panel and offline simulator

| Mode | Total /80 | Android /40 | Action /16 | Screen /16 | Path /8 | General /40 | Logic /8 | Invalid screens /16 | Ranked screen /16 | Raw goals /8 | Ranked goals /8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E Flash | 14 | 12 | 10 | 2 | 0 | 2 | 1 | 11 | 9 | 0 | 1 |
| E Pro | 15 | 13 | 10 | 3 | 0 | 2 | 1 | 11 | 8 | 0 | 1 |
| F Flash | 11 | 10 | 6 | 4 | 0 | 1 | 1 | 10 | 10 | 0 | 1 |
| F Pro | 14 | 12 | 5 | 7 | 0 | 2 | 1 | 8 | 11 | 0 | 1 |
| G Flash | 18 | 15 | 9 | 6 | 0 | 3 | 2 | 8 | 8 | 0 | 1 |
| G Pro | 14 | 12 | 8 | 4 | 0 | 2 | 1 | 11 | 7 | 0 | 1 |
| H Flash | 9 | 6 | 1 | 5 | 0 | 3 | 2 | 8 | 7 | 0 | 0 |
| H Pro | 9 | 6 | 0 | 6 | 0 | 3 | 2 | 7 | 8 | 0 | 0 |

## Independent transfer and acquisition checks

For pairs, both answers must be correct. The last column uses intentionally familiar H prompts for all checkpoints. These are separate from the main test.

| Mode | Age pairs /6 | Polarity pairs /6 | Equation pairs /6 | Left side /12 | Number /12 | Familiar labels /8 | Acquisition |
|---|---:|---:|---:|---:|---:|---:|---:|
| E Flash | 0 | 0 | 0 | 0 | 0 | 0 | 8/40 |
| E Pro | 0 | 0 | 0 | 0 | 0 | 0 | 8/40 |
| F Flash | 0 | 0 | 0 | 1 | 0 | 0 | 7/40 |
| F Pro | 0 | 0 | 0 | 0 | 0 | 1 | 7/40 |
| G Flash | 0 | 1 | 0 | 0 | 0 | 0 | 11/40 |
| G Pro | 0 | 1 | 0 | 0 | 0 | 0 | 7/40 |
| H Flash | 0 | 4 | 0 | 12 | 0 | 0 | 16/40 |
| H Pro | 0 | 1 | 0 | 12 | 0 | 0 | 14/40 |

## Paired changes on the main panel

- H versus E Flash gained 5 and lost 10.
- H versus F Flash gained 4 and lost 6.
- H versus G Flash gained 1 and lost 10.
- H versus E Pro gained 4 and lost 10.
- H versus F Pro gained 3 and lost 8.
- H versus G Pro gained 3 and lost 8.
