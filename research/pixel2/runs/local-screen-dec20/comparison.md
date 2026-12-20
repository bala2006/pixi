# Pixi 50k laptop comparison

Lower held-out answer cross-entropy is better. The mean gives equal weight to each domain and each model mode. Each domain has 50 examples.

| Domain | Parent | A | B |
|---|---:|---:|---:|
| actions | 4.65590 | 0.46084 | 0.41748 |
| chat | 3.82159 | 3.71472 | 3.70676 |
| code | 3.57382 | 2.83548 | 2.79908 |
| instruction | 4.14505 | 3.94740 | 3.92967 |
| math | 3.83860 | 2.91207 | 2.89330 |
| navigation | 3.40526 | 2.25057 | 2.24238 |
| qa | 1.65503 | 1.57284 | 1.57812 |
| reasoning | 4.53888 | 0.67419 | 0.50577 |
| safety | 3.31785 | 0.23093 | 0.23076 |
| science | 2.11152 | 1.41170 | 1.38388 |
| story | 1.95581 | 1.70550 | 1.71459 |
| All | 3.36539 | 1.97420 | 1.94562 |
| Flash | 3.37350 | 1.99019 | 1.96013 |
| Pro | 3.35728 | 1.95822 | 1.93110 |

Both candidates use independent fresh AdamW optimizers and FP16 mixed precision. A weights examples equally. B doubles the relative weight of reasoning. Each uses a batch of eight via two microbatches. Equal time can result in different numbers of updates. Template overlap is possible. These losses do not measure free generation accuracy or Android task success.