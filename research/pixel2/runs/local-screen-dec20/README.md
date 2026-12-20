# Pixi 2 • December 20 laptop screens

## Scope and interpretation

Six independent 600-second screens branch from private step 12,544. Flash and Pro share one checkpoint. Flash selects one of ten experts and Pro selects two of fifteen. The 12-layer model mixes convolutions and attention. Effective batch is eight. The clock includes optimizer updates and excludes data preparation, offline teacher cache, initialization, checkpoint export and evaluation. Reused task formats make these diagnostic results unsuitable as general intelligence estimates. Rows across panels differ. Compare models on the same panel only. Read [reproduction notes](REPRODUCE.md) for limitations.

## Attempt sequence

- [Guarded v1](guarded-v1/README.md), [v2](guarded-v2/README.md), [v3](guarded-v3/README.md) and [dual v1](dual-v1/README.md), [v2](dual-v2/README.md) were cancelled. No confirmed optimizer progress. The local fallback uses sequential isolated workers.
- [A](a/README.md) vs [B](b/README.md) compared uniform CE with doubled reasoning weight. B had lower development loss yet weaker exact responses on the first panel. Cached targets were unavailable for this mixture.
- [C](c/README.md) introduced a 6,400-row mixed pool, action balancing and cached KD. The [routing audit](routing-audit.md) found a fragile difference between modes. Teacher start-token omission and unmasked padding affected training.
- [D](d/README.md) fixed teacher BOS and routing penalty masks. [Teacher evaluation](teacher-d/README.md) found 25/80 correct, with 5 and 4 overlapping correct responses for D Flash and Pro. This does not estimate causal transfer.
- [E](e/README.md) grouped expert operations on GPU. [Capacity probe](e-capacity/README.md) rejected truncation. [Full-capacity timings](e-full/README.md) supported a larger live test. E achieved 257.35 supervised tokens/s versus 89.39 for D, using more allocated memory. Both started independently. Much of E's advantage on generated answers was structured Android output.
- F combines [grouped routing](f-routing/README.md), selective checkpointing, graph replay, GPU caching and adaptive sampling. [Preflight failure](f-preflight/README.md) occurred before training and was corrected.

## Reading the files

Raw answer JSON has one record per prompt with reference, candidate text, exact score and cap flag. The first panel uses generated-answers.json, followed by answers-C, D and E. Greedy outputs use exact parsed JSON objects for actions, ordered labels for paths and normalized short answers with case retained for code and instruction tasks. Correct actions require matching arguments. Data sources and executable snapshots are [here](../../../../experiments/pixel2/local-screen-dec20). No production promotion or eight-hour continuation is implied.
