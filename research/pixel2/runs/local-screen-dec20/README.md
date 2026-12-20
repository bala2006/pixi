# Pixi 2 • December 20 laptop screens

## Scope and interpretation

Nine independent 600-second screens branch from private step 12,544. Flash and Pro share one checkpoint. Flash selects one of ten experts and Pro selects two of fifteen. The 12-layer model mixes convolutions and attention. Effective batch is eight. The clock includes optimizer updates and excludes data preparation, offline teacher cache, initialization, checkpoint export and evaluation. Reused task formats make these diagnostic results unsuitable as general intelligence estimates. Rows across panels differ. Compare models on the same panel only. Read [reproduction notes](REPRODUCE.md) for limitations.

[G results and all 480 answers](g/README.md) use a new panel. G improved both Android totals over E but missed the general score requirement against F. See the [decision](g/decision.md).

[Experiment H](h/README.md) compares E, F, G and H on a new frozen panel and offline Android episodes. [Decision](h/decision.md) records a failed screen.

[Experiment I](i/README.md) uses E weighting with H reasoning pairs. Its [decision](i/decision.md) covers matched evaluations and the 300-update comparison.

## Attempt sequence

- [Guarded v1](guarded-v1/README.md), [v2](guarded-v2/README.md), [v3](guarded-v3/README.md) and [dual v1](dual-v1/README.md), [v2](dual-v2/README.md) were cancelled. No confirmed optimizer progress. The local fallback uses sequential isolated workers.
- [A](a/README.md) vs [B](b/README.md) compared uniform CE with doubled reasoning weight. B had lower development loss yet weaker exact responses on the first panel. Cached targets were unavailable for this mixture.
- [C](c/README.md) introduced a 6,400-row mixed pool, action balancing and cached KD. The [routing audit](routing-audit.md) found a fragile difference between modes. Teacher start-token omission and unmasked padding affected training.
- [D](d/README.md) fixed teacher BOS and routing penalty masks. [Teacher evaluation](teacher-d/README.md) found 25/80 correct, with 5 and 4 overlapping correct responses for D Flash and Pro. This does not estimate causal transfer.
- [E](e/README.md) grouped expert operations on GPU. [Capacity probe](e-capacity/README.md) rejected truncation. [Full-capacity timings](e-full/README.md) supported a larger live test. E achieved 257.35 supervised tokens/s versus 89.39 for D, using more allocated memory. Both started independently. Much of E's advantage on generated answers was structured Android output.
- F combines [grouped routing](f-routing/README.md), selective checkpointing, graph replay, GPU caching and adaptive sampling. [Preflight failure](f-preflight/README.md) occurred before training and was corrected.

## Reading the files

Raw answer JSON has one record per prompt with reference, candidate text, exact score and cap flag. The first panel uses generated-answers.json, followed by answers-C, D and E. Greedy outputs use exact parsed JSON objects for actions, ordered labels for paths and normalized short answers with case retained for code and instruction tasks. Correct actions require matching arguments. Data sources and executable snapshots are [here](../../../../experiments/pixel2/local-screen-dec20). No production promotion or eight-hour continuation is implied.

## F closeout

Keep E as the baseline. F failed the [acceptance criteria](f/scores-F.json). Neither model is ready for autonomous control. No eight-hour run was started. The [F record](f/README.md) includes a verified checkpoint manifest, progress samples, domain losses and row order. The checkpoint remains private.

| Timed measurement | E | F |
|---|---:|---:|
| Final step | 13723 | 13685 |
| Seconds | 600.313 | 601.516 |
| Updates | 1179 | 1141 |
| Examples / unique | 9432 / 6360 | 9128 / 9128 |
| Supervised tokens | 154489 | 86515 |
| Supervised tokens/s | 257.35 | 143.83 |
| Examples/s | 15.71 | 15.17 |
| Peak allocated / reserved GiB | 3.727 / 4.164 | 3.626 / 4.045 |
| Padding | 3.31% | 3.61% |
| First token eligible for KD | 22.53% | 40.34% |

Both runs had zero skipped updates and zero OOM retries. F saved 2.7% peak allocated memory. Supervised throughput fell 44.1%, largely because target length fell from 16.38 to 9.48 tokens per example. Examples/s fell 3.4%. [Training comparison](f/throughput-F.json) covers one run each. Hold data order constant in a future routing benchmark and retain E's action coverage before changing other objectives.

| Model | Total /80 | Actions /16 | Screen /16 | Plan /8 | General /40 |
|---|---:|---:|---:|---:|---:|
| E Flash | 16 | 9 | 3 | 0 | 4 |
| F Flash | 14 | 3 | 4 | 0 | 7 |
| E Pro | 18 | 11 | 2 | 0 | 5 |
| F Pro | 12 | 4 | 4 | 0 | 4 |
| Teacher | 24 | 0 | 9 | 0 | 15 |

[Matched answers](f/answers-F.json) and [teacher outputs](f/teacher-F.json) use the [same panel](f/test-F.json). freeze_f.py checked prior panels and local data. overlap_f.py confirmed zero normalized prompt matches in either training pool. Pretraining exposure is unknown. Flash gained seven answers and lost nine. Pro gained three and lost nine. Both changed the slowest runner from Lira to Mina correctly, but changed the Python b count from 2 to bamboo. On item 5 both changed a correct click into open_app for Taste. Higher teacher eligibility did not establish better transfer. The teacher missed every strict action and plan.

The separate [constrained choice test](f/candidate-F.json) rotated three choices for each of 16 tasks. E Flash, E Pro, F Flash and F Pro scored 16, 15, 14 and 15 out of 48 respectively. No model kept the same semantic choice across all rotations on any item. These repeated prompts are dependent. Correctness near one third offers no reliable evidence of screen understanding.

[Post-G investigation and H proposal](g-audit/README.md) covers paired replay, 432 diagnostic outputs, distillation eligibility and limitations.

[Post-H diagnostics](h-audit/README.md) identify whitespace-only actions and measure loss weighting and GPU warm-up stability.
