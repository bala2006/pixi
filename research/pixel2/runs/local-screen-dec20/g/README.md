# G • Local screen from 12,544

[Frozen protocol](protocol.md) · [Reproduction](REPRODUCE.md) · [Actual generations](answers-G.json) · [Scores](scores-G.json) · [Training](throughput-G.json)

| Run | Final step | Seconds | Updates | Examples | Supervised tokens/s | Allocated GiB | Reserved GiB | Padding | E Android domains seen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E | 13723 | 600.31 | 1179 | 9432 | 257.35 | 3.727 | 4.164 | 3.31% | 3012 |
| F | 13685 | 601.52 | 1141 | 9128 | 143.83 | 3.626 | 4.045 | 3.61% | 1026 |
| G | 13316 | 601.64 | 772 | 6176 | 169.50 | 3.727 | 4.164 | 4.68% | 1957 |

Exposure counts include only the seven E Android domains. F also uses other Android domains. The time budget includes the last completed update.

| Mode | Total /80 | Android /40 | Actions /16 | Screen /16 | Plan /8 | General /40 | Reading | Math | Logic | Code | Instructions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E Pro | 12 | 9 | 7 | 2 | 0 | 3 | 0 | 0 | 2 | 0 | 1 |
| E Flash | 13 | 10 | 7 | 3 | 0 | 3 | 0 | 0 | 2 | 0 | 1 |
| F Pro | 15 | 10 | 3 | 7 | 0 | 5 | 0 | 0 | 3 | 1 | 1 |
| F Flash | 15 | 9 | 3 | 6 | 0 | 6 | 1 | 0 | 3 | 1 | 1 |
| G Pro | 15 | 11 | 6 | 5 | 0 | 4 | 0 | 0 | 3 | 0 | 1 |
| G Flash | 16 | 12 | 7 | 5 | 0 | 4 | 0 | 0 | 3 | 0 | 1 |

Each general category has eight questions. This panel differs from the previous panel. Results apply to one seed and these prompt formats.

## Paired changes

- G Flash versus E gained 5 and lost 2.
- G Flash versus F gained 6 and lost 5.
- G Pro versus E gained 4 and lost 1.
- G Pro versus F gained 3 and lost 3.

Screening rule passed — False. See [decision](decision.md).
