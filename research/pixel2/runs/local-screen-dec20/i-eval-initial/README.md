# Initial I evaluation • stopped by batch check

Training and checkpoint verification succeeded. The first evaluation stopped at I Flash on prompt 17. First token from the single-row FP16 reference differed from the 16-row greedy batch. The check used different shapes. A diagnostic replay returned Archive for the single prompt and Ref for the batch. Both missed Reply. Batched reference and batched selected positions agreed on the top token, as did a separate FP32 reference. The second evaluation restarted from E. See [I](../i/README.md). No extra training.
