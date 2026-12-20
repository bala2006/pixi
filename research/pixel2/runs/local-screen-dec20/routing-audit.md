# Pixi C routing and training audit

All tests used checkpoint 12,900. No training or checkpoint changes. The routing test replays the two previous test panels. The paired probes are targeted diagnostics, with repeated formats. No task executed on a phone.

| Eligible experts / selected per token | Latest 80 | Earlier 80 |
|---|---:|---:|
| Flash 10 / 1 | 10 | 6 |
| 10 / 2 | 6 | 5 |
| 15 / 1 | 6 | 6 |
| Pro 15 / 2 | 4 | 6 |

Both standard modes reproduced 80/80 latest outputs. Hybrid settings use the same weights without retraining and only diagnose sensitivity. No expert went unused on the latest prompts. On non-padding prompt tokens across layers, the average selected gate mass rose from .478 to .552. In 51.8% of Pro token-layer decisions at least one of experts 11–15 was selected. The router uses probabilities before top-k without renormalizing selected weights (pixi/src/pixel2/model.py lines 41–80). Changing routes changes both content and residual scale. Neither factor in isolation explains the full gap.

| First divergence, Flash token versus Pro token | Flash logit difference | Pro logit difference |
|---|---:|---:|
| target vs long | .252 | -.173 |
| Block vs Stop | .122 | -.473 |
| S vs M | .252 | -.140 |
| G vs P | .176 | -.320 |
| black vs ent | .580 | -.007 |
| yes vs no | .028 | -.364 |

FP32 replay used identical prefixes and compared the two candidate logits. Five of the six splits happened at the first token. Scores are greedy exact-answer matches. Average held-out answer loss across the 550 development examples was 2.485 Flash and 2.451 Pro. Conditional token loss can improve without improving the first choice or a full sequence.

| Paired prompts | Flash /32 | Pro /32 | Flash both /16 | Pro both /16 |
|---|---:|---:|---:|---:|
| Exclusion | 1 | 1 | 0 | 0 |
| Ordering | 10 | 8 | 0 | 0 |
| Reading | 4 | 4 | 0 | 0 |
| Button choice | 19 | 20 | 3 | 4 |
| Yes or no | 32 | 31 | 16 | 15 |
| Total | 66 | 64 | 19 | 19 |

Pairs vary the requested answer while retaining the frame. The easy yes/no pattern accounts for most fully correct pairs. Use held-out templates and paraphrases to evaluate transfer.

## Training defects and priorities

1. cdata.py line 9 starts at token 6. teach.py line 15 reuses this directly although the pinned teacher template starts with token 1. train_c.py lines 23–24 apply 20% soft supervision only for confident, correct teacher predictions. Actual cached eligible first tokens were 0/2848. A matched replay with the same order and right padding, projecting only the first answer position, raised this to 625 with BOS versus 0 without. It reproduced 2807/2848 cached top choices without BOS. A separate prompt-only run gave 628 eligible with BOS. Different projection shapes can change close predictions. The 625 included 243 screen examples but no structured action examples. No effect on final student accuracy has yet been demonstrated. Prepend BOS on the teacher side, shift selected hidden positions by one, regenerate and version the cache, and compare teacher predictions to the full model forward pass. Keep student formatting fixed for that comparison.
2. The auxiliary load penalty averages all positions including 106227 padding positions out of 268316. Supervised CE correctly masks them. Mask padding in both route means and track utilization by domain. The objective weights Flash .45 and Pro .55 (pixi/src/pixel2/training/objectives.py line 40). There is no explicit guarantee Pro improves on Flash. Test a separate answer-start loss or consistency objective only after fixing the cache.
3. Compare from step 12544 over identical samples, optimizer updates and seeds. Separate corrected KD versus CE, then padding masking. Validate both modes on fresh paired decisions, plans and valid full JSON arguments. Use a separate untouched final panel. Do not promote based on this diagnostic panel or loss alone.
