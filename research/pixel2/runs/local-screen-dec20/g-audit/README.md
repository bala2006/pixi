# Why G slowed down and where it fails

Exploratory diagnostics after G, before any H training. Parent 12,544 for timing. Model 13,316 for behavioral probes. Both local checkpoints verified by SHA-256. All observations use the RTX 4050 laptop. No weights were persisted by the probes.

## Throughput

The [original comparison](../g/README.md) reports 257.35 versus 169.50 supervised tokens/s, a 34.1% decrease. E completed 1,179 updates, G 772. Tokens per update were 131.03 and 132.09. G actually did slightly more supervised work per update. G fell behind because its wall time per update rose. Neither run skipped updates or retried OOMs.

[At matched positions](../g/prefix.json) both executed 1,384 microbatches through update 772. Total padded positions rose from 346,504 to 352,760 (+1.8%). Supervised tokens rose from 100,969 to 101,977 (+1.0%). The expert grids use full capacity regardless of which experts win. The engine evaluates Flash and Pro every microbatch. The two real passes, full expert buffers and synchronous transfers are common costs.

The gap changed sign across intervals. Updates 301–400 took 35.50 seconds for E and 89.28 for G. Updates 501–600 took 72.88 and 56.65 respectively. Updates 601–700 took 65.64 and 108.85. Compare [E](../e/execution.log.txt) with [G](../g/execution.log.txt). G did 1,957 Android examples against E's 3,012. This exposure difference limits causal conclusions about accuracy.

The G weighting code recomputes sum(ws) per token. A CPU microbenchmark isolating normalization across 6,176 rows measured about 0.045 seconds versus 0.007 with a cached denominator. The isolated status writer averaged 1.11 ms for 100 writes. At two per second the projection is about 1.33 seconds in 10 minutes. Historical file stalls or interference from the dashboard were not measured.

## Learning failures

[432 diagnostic generations](probes_h.json) include exact training examples, controlled edits and variants of earlier prompts. These are diagnostic checks only. They must be excluded from future independent evaluations.

| Prompt type | Flash | Pro |
|---|---:|---:|
| Sampled training paths | 5/32 | 6/32 |
| Identical paths with evaluation wording | 0/32 | 0/32 |
| G panel paths with training wording | 1/8 | 1/8 |
| Training age questions asking youngest | 18/24 | 18/24 |
| Same facts asking oldest | 1/24 | 0/24 |
| Training arithmetic | 0/24 | 0/24 |
| Training worked products | 0/24 | 0/24 |
| Training extraction | 16/24 | 17/24 |
| Opposite yes/no questions, both correct | 0/12 | 0/12 |

Both answered yes on all 24 binary probes. The age answers stayed unchanged on 23 of 24 Flash and 22 of 24 Pro pairs. Training always asks youngest for descending age chains. Other synthetic questions repeatedly associate All with yes and No with no. This allows shortcuts. Each replacement appeared once. Both modes generated 28 * 31 = 31 on a training example. One pass has not taught reliable computation even on sampled training rows. Per-example normalization dilutes the contribution of a long answer's individual positions. Lower teacher-forced loss cannot certify free generation.

Only four of 30 path label occurrences on the G panel were in the 43-label synthetic training vocabulary. All eight G outputs in each mode had the wrong number of steps and none reached the cap. On familiar training prompts Flash and Pro got the first path label right 18 and 17 times, respectively, and exact sequences only five and six times. Both copying and sequencing are weak. The test measures reversing supplied lists. True goal-directed Android planning with screen observations, transitions and success checks is still unmeasured. On the 16 screen prompts both G modes emitted 11 labels outside the offered list under a case-insensitive exact check.

## Distillation

[Teacher agreement](kd_h.json) and [top openings](first_tokens_h.json) show that the teacher's highest-probability first token never matches any of 475 path, 184 navigation or 150 worked targets. For paths it prefers To 470 times and Here five times. This is a format mismatch. The 20% soft term requires top-one agreement at probability at least 0.5. It correctly shuts off on those first tokens. All positions retain supervised cross-entropy. Later tokens have the gold prefix available. About 54% of path content positions qualify, including separators. This cannot establish successful transfer. Screen first-token eligibility of 547/600 also fails to predict success on unfamiliar requests.

Weighting detail — all 6,176 answers end with tokens 7 then 708 (end of message then newline). The quarter weight on the final token affects the newline. It leaves the actual stop token intact. No evidence identifies the stop token as the sole cause.

## Paired runtime results

The first zero-learning-rate replay of 30 sampled batches twice per arm took 90.30 seconds for E and 86.43 for G. [Initial status-writer failure](../g-replay-initial/README.md) occurred after those totals were printed. The [repeat](replay_h.json) took 89.94 and 85.97 seconds respectively. The median of paired G/E ratios was 1.014. The ratio of totals was 0.956 with a wide descriptive paired bootstrap interval of 0.70–1.33 (2.5th to 97.5th percentiles). Twenty sampled batches had unchanged examples, ten included replacements. A repeat of the same batch in the same arm varied by a factor of at least 1.5 in 29/60 comparisons, with a maximum factor of 5.4.

GPU samples during the repeat ranged from 3% to 69% utilization with median 22.5%. Temperature was 45–52 C. Process CPU time divided by elapsed time had median 0.95, roughly one core, potentially including busy waiting. This suggests checking host dispatch and synchronization stalls first. It does not prove CPU saturation, GPU throttling or a specific historical machine state. The historical 34% throughput deficit is real. A persistent G-specific penalty of this size did not reproduce. The original runs lack adequate telemetry to isolate the underlying stall.

See the [H proposal](H-plan.md), [reproduction notes](REPRODUCE.md), [timing summary](timing_h.log.txt) and [audit](audit_h.log.txt). No H training or promotion.
