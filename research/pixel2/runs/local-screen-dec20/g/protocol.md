# G • E training with selected F reasoning lessons

## Protocol frozen before generation

Start from the same private step 12,544 as E and F. Run one 600-second laptop screen with E full-capacity batched expert operations, fused AdamW, learning rate 0.00001, the original masked routing and teacher loss, effective batch eight, seed 42 and E length-bucket schedule. Time the optimizer loop including the last full update. Exclude initialization, cache preparation, checkpoint verification and decoding. Host load and GPU clocks are uncontrolled.

Use E ordering by original slot, including all Android actions, navigation, screen choices and paths. Of 6,360 accepted examples, replace 300 short and 300 calculation slots. Draw 200 relation, 100 extraction, 150 arithmetic and 150 worked examples without replacement from F using seed 1207. Apply F first-token weight 2 and final-token weight 0.25 only on these replacements with per-example normalization. Keep E uniform token weights elsewhere. Reuse the F BOS teacher table by exact input row. Slots excluded by E filtering are never sampled. The public g-map.json maps accepted original indices into the private F pool. Unused slots are placeholders. e-order.json is the original E sequence. Both are integer indices only.

The combined intervention tests lesson substitution and token weighting together. Reusing E buckets allows changed lengths to affect padding and speed. A time cap can change the total number of Android examples seen. Preserve the common prefix and compare exposure. No adaptive sampler, F dispatch or F graph loss is used.

## Screening rule

Use 80 fresh prompts and 480 greedy generations, Flash and Pro for each of E, F and G. Check the test file SHA-256 against bb6ec427f17cf429889fab47294a3d21b90f3b8cb0c3ebefe895050bb54aba0d. The test excludes normalized exact matches from local train and dev, E/F/G pools, earlier panels and paired probes. Familiar formats and possible pretraining overlap remain. Android tests are text simulations. Use the same 48/32/16 caps and scorer as F. For each mode require G to retain E's Android score, match or exceed the higher E/F general score and exceed both totals. This exploratory gate cannot establish broad capability or deployment readiness.

## Preparation checks

The first selection tried sampling the relation pool twice independently. A uniqueness assertion stopped it. Excluding already selected rows produced 6,360 different prompts. The first test draft also triggered a collision for a Python character count. A replacement passed the complete overlap check. Both happened before GPU training. The trainer checks the E order prefix, parent identity, teacher cache source, padding invariance, export reload and finiteness. Evaluation verifies checkpoint hashes.
