# Pixi — current verified status

Snapshot: 2026-12-20 IST (December 17 evidence recovered; prior rows are historical). Canonical branch `master`. **Kaggle throughput benchmark V2 is CANCEL_ACKNOWLEDGED; keep it stopped until the owner authorizes restart.**

| Item | Verified state |
|---|---|
| Production CE V3 | ERROR; quality regression, prolonged shutdown |
| Durable parent | step 11886, private dataset version 3, SHA-256 `2b25421bccdfdc91e426d6f73cc82c8a03db7284b3e485ceb2f8541156bde952` |
| Balanced DDP smoke V2 | COMPLETE, 100 updates, 261398 supervised tokens, 3840.856 t/s, retention passed, both ranks clean exit |
| Smoke-only checkpoint | step 11986, local SHA-256 `0590fb9db3ac1767864ca941d114730c262dba422e8e62ceb502a0127c6a3ea5`; not promoted |
| Throughput V1 versions 1–3 | cancelled by user while queued, no measured result |
| Throughput V1 version 4 | ERROR, parent mount absent, no timed cases |
| Throughput V2 version 1 | cancelled by user while queued; fallback code unvalidated |
| Unified cursor replay CPU | PASS, workflow 48266628762, candidate e6a1ea22b8f1; exact domain restore and mutation isolation; GPU parity pending |
| Consolidated lab | V2 COMPLETE, 18 cases, all 5 parity trials pass; B24 repeat 7965.945 vs baseline 3956.840 supervised t/s, but peak reserved 14.285 GiB exceeds gate. B32 8740.687 unsafe; qualification INCONCLUSIVE; no candidate checkpoint. [V2 evidence](research/pixel2/runs/optimization-lab/v2/README.md) |
| Qualification | V13 COMPLETE; next-update model/optimizer/etc exact except cursor digest; actual rank exit codes [0,0] on quality arm. Half-LR QA retention FAIL, step11942 verified diagnostic checkpoint. Sustained training NOT_RUN. [V13](research/pixel2/runs/qualification/v13/README.md) |
| 15-minute durability | V25 all four FULL_BYTES_VERIFIED releases, max gap641.46s; v3 accepted step12296, v4 rejected diagnostic step12385. |
| Production readiness | V25 ERROR: exact iterator recovery 3/3 and flat release 4/4 PASS; accepted step12296, rejected step12385 legacy Flash QA PPL gate. [V25](research/pixel2/runs/guarded-foundation/v4-retry-v25/README.md) |
| Repository migration | shared bounded prepared-data candidate implemented; CPU CI and GPU parity status tracked separately; full streaming integration pending |

[Balanced results](docs/pixel2/runs/balanced-mixture-smoke/ddp-v2/evaluation-summary.json) · [Throughput attempts](docs/pixel2/runs/throughput-benchmark/README.md) · [Historical handoff](docs/pixel2/HANDOFF.md) · [Research register](research/pixel2/registry.json).

This file is the current status index. Older snapshots are historical, not live state. Recheck provider status/quota before any authorized launch.

Pre-V11 archive audit: [evidence inventory and explicit gaps](research/pixel2/archive/pre-v11/README.md). Active V11 excluded from the completed-run audit.

Guarded foundation V1 preregistered. Source: a19480d402be5adbc2044ead6240aad4074abe45. Rejected V11–V13 lineages remain diagnostic only. Eight-hour wall-clock budget includes initialization, evaluation, checkpoint publication and verification; not eight uninterrupted optimizer hours.

## December 20 continuation

The December 17 dataset `sekhar826/pixel-2-guarded-cont-12296-20261217/5` contains checkpoint step 12544, 48,750,546 cumulative supervised tokens. The evidence archive and extracted quality summaries were hash-verified on December 20. Segments 12370, 12433, 12481 and 12544 passed retention and exact replay. The full remote v5 checkpoint reconstruction is required before continuation; v4 has a prior FULL_BYTES_VERIFIED receipt.

The private [production notebook](https://www.kaggle.com/code/sekhar826/pixi-2-guarded-production-12544-dec20) version 1 was submitted with a 28,800-second session timeout. Its pinned worker source is 150d15c89d711e5bf42d3fdd6bafedafd23f85dc. The [new orchestration runner](experiments/pixel2/pixi_8h_runner.py) uses B24 exact replay, dual T4, the original Flash/Pro quality gates, 115-second initial training segments with a bounded 180-second maximum, and at most three consecutive rejected attempts. It requires full-byte verified releases within the existing 900-second deadline. The runner and notebook compile locally; GPU execution and sustained training are pending provider confirmation. No throughput result is claimed for this run yet.

## December 20 local screening supplement

[RTX 4050 A–F logs, checkpoints and evaluations](research/pixel2/runs/local-screen-dec20/README.md). These local branches start independently from step 12,544. None is a production continuation or promoted checkpoint.
