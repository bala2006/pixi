# Post-H diagnostics

No optimizer updates. Model and optimizer files are unchanged. All weights were loaded locally and checked against their recorded hashes. No new training experiment was launched.

## Empty actions

For all nine empty [H answers](../h/answers-H.json), the raw IDs are 707 (tab) followed by 7 (end of message). The evaluator drops the stop token and strips whitespace. Mean first-position stop probability was 0.0066% in Flash and 0.0116% in Pro. E and G opened with the correct JSON prefix on every prompt. H showed the error at update 300 already. Five Flash and three Pro cases persisted in FP32. Forcing only the correct first token left exact accuracy at 1/16 and 0/16. This is a learned output failure extending past the first token. No physical controls were operated.

| Checkpoint | JSON prefix Flash / Pro | Tab then stop Flash / Pro |
|---|---|---|
| E | 16 / 16 | 0 / 0 |
| G | 16 / 16 | 0 / 0 |
| H at 300 | 0 / 0 | 3 / 6 |
| H at 570 | 9 / 11 | 5 / 4 |

See [probabilities, IDs and forced answers](empty_audit.json). All 467 Android action targets seen by H begin with token 38685. No H target starts with a tab. On opening Basil Reader the Flash tab won 5.65% to 5.07% against the correct opening. Labels were verified using the exact same tokenizer as the scorer.

## Isolating weighting

The [coefficient analysis](weight_mass.json) holds H's 4,560 rows and order fixed. Values are percent of normalized target weight, before splitting CE and KD. Each example has total mass one. Bonuses double the first new-lesson token and final numeric token on equations.

| Policy | All first tokens | New lesson openings | JSON action openings | End token | Newline |
|---|---:|---:|---:|---:|---:|
| Uniform | 17.43 | 6.75 | 0.502 | 17.43 | 17.43 |
| Newline mask only | 23.55 | 9.34 | 0.529 | 23.55 | 0 |
| Bonuses only | 21.30 | 10.62 | 0.502 | 15.99 | 15.99 |
| Both as in H | 27.64 | 13.42 | 0.529 | 20.93 | 0 |

The first-token weighting balance shifted toward short answers. JSON opening mass actually increased slightly. At fixed final H weights, ten sampled mixed batches in each mode produced mean logit gradient norms 0.06885, 0.08488, 0.07952 and 0.09599 in table order. Under all four policies all 20 gradients favored reducing the tab-minus-JSON margin when projected through only the two output rows. A local derivative cannot reconstruct the training trajectory. The specific source of the representation drift remains unproven. Hold input order, number of updates, teacher targets, seed and hardware conditions fixed if comparing actual training trajectories later.

## GPU

The laptop had approximately 2.7 GiB used before the initial model probe. During the probe a competing renderer held 1,623 MiB and used 62–78% of a 3D engine in three samples. It was already absent on the requested shutdown check. Current contention is documented independently of historical H. No power settings changed and no unrelated programs were terminated.

After closure GPU use dropped to 974 MiB. The first [uncontended replay](clean_replay.json) took 21.50, 9.02 and 5.88 seconds on the same twelve batches. GPU clock medians were 780 MHz in all three passes, while mean sampled utilization rose from 23 to 47 to 68 percent. Idle VRAM alone cannot certify timing stability. The readiness script checks five samples of power source, available physical memory, free VRAM and GPU load. Desktop activity at idle clocks and below four watts is exempt from the utilization check. Thresholds are conservative local screening choices.

The [CUDA graph trial](graph_check.json) covers six short batches, with eager and graph order alternating. Four blocks took 2.481, 1.088, 1.211 and 1.108 seconds eager versus 1.169, 0.988, 1.170 and 1.002 seconds captured. The first eager timing distorts the mean. Captured and equally padded eager gradients agreed on two checks. Against original unpadded computation, relative gradient errors were 0.052% and 0.510%. Only 345 of H's 570 batches fit this bucket. Keep this experimental optimization disabled by default. No optimizer step, clipping to a finite norm, or end-to-end speedup is claimed.

## Timing control for subsequent runs

The [stability replay](stable_replay.json) took 28.35, 8.25, 5.28, 6.47, 5.07, 4.99 and 5.01 seconds on the same set of twelve H batches. The first pass averaged 17% sampled GPU utilization and the final three averaged 86%, 87% and 81% respectively, with clock medians close to 780 MHz. Final elapsed spread was about 1.6%. Warming the worker and measuring convergence addresses a reproducible source of timing noise. These timings exclude optimizer steps and do not prove sustained training speed. The exact source of historical variability remains unmeasured.

Keep gpu_ready.py and worker_ready.py together. Use the former before GPU allocation and the latter in the same fresh process as the future optimizer loop, before the clock starts. worker_check.py demonstrates this on the archived H code and exits without training. Checkpoint artifacts and historical trainers remain unchanged. A standalone warm-up does not carry across processes. Keep the graph disabled. For action evaluation preserve raw IDs, report whitespace separately and reject any invalid or unapproved command.

The [independent worker test](worker_check.json) confirmed a 29.00 second first pass and final passes of 5.02, 5.01 and 5.07 seconds. It checked unchanged parameter version counters, cleared gradients and empty AdamW state. Mid-run spikes of 7.11 and 7.32 seconds show why continuing telemetry is still necessary.
