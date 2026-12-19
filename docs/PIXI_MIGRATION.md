# Pixi migration

Pixi is the public model-family name. The `pixi` Python package exposes the current model through a compatibility import. Existing `pixel` and `pixel2` imports, checkpoint serialization names, source hashes and historical run records remain unchanged to preserve reproducibility.

## Kaggle notebook URL mapping

| Previous reference | Current reference |
|---|---|
| `sekhar826/pixel-2-test2-throughput` | `sekhar826/pixi-2-test2-throughput` |
| `sekhar826/pixel-2-unified-foundation-recovery-v2` | `sekhar826/pixi-2-unified-foundation-recovery-v2` |
| `sekhar826/pixel-2-tests9-14-transfer` | `sekhar826/pixi-2-tests9-14-transfer` |
| `sekhar826/pixel-2-balanced-ddp-smoke-v2` | `sekhar826/pixi-2-balanced-ddp-smoke-v2` |
| `sekhar826/pixel-2-unified-foundation-recovery-v5` | `sekhar826/pixi-2-unified-foundation-recovery-v5` |
| `sekhar826/pixel-2-unified-foundation-recovery-v1` | `sekhar826/pixi-2-unified-foundation-recovery-v1` |
| `sekhar826/pixel-2-8387-agent-android-expanded-v2` | `sekhar826/pixi-2-8387-agent-android-expanded-v2` |
| `sekhar826/pixel-2-8387-general-expanded-v2` | `sekhar826/pixi-2-8387-general-expanded-v2` |
| `sekhar826/pixel-2-checkpoint-8387-extended-benchmark` | `sekhar826/pixi-2-checkpoint-8387-extended-benchmark` |
| `sekhar826/pixel-2-checkpoint-8387-benchmark` | `sekhar826/pixi-2-checkpoint-8387-benchmark` |
| `sekhar826/pixel-2-8387-generation-diagnostic-v1` | `sekhar826/pixi-2-8387-generation-diagnostic-v1` |
| `sekhar826/pixel-2-ce-checkpoint-10532-inspection` | `sekhar826/pixi-2-ce-checkpoint-10532-inspection` |
| `sekhar826/pixel-2-session1-stream-readiness` | `sekhar826/pixi-2-session1-stream-readiness` |
| `sekhar826/pixel-2-telemetry-reader` | `sekhar826/pixi-2-telemetry-reader` |
| `sekhar826/pixel-2-8387-agent-android-retry-v2-1` | `sekhar826/pixi-2-8387-agent-android-retry-v2-1` |
| `sekhar826/pixel-2-test4-full-depth` | `sekhar826/pixi-2-test4-full-depth` |
| `sekhar826/pixel-2-guarded-continuation-12296-dec-17` | `sekhar826/pixi-2-guarded-continuation-12296-dec-17` |
| `sekhar826/pixel-2-flash-routing-eval-12296` | `sekhar826/pixi-2-flash-routing-eval-12296` |
| `sekhar826/pixel-2-qualification-v1` | `sekhar826/pixi-2-qualification-v1` |
| `sekhar826/pixel-2-optimization-lab-v1` | `sekhar826/pixi-2-optimization-lab-v1` |
| `sekhar826/pixel-2-throughput-benchmark-v2` | `sekhar826/pixi-2-throughput-benchmark-v2` |
| `sekhar826/pixel-2-throughput-benchmark-v1` | `sekhar826/pixi-2-throughput-benchmark-v1` |
| `sekhar826/pixel-2-balanced-ddp-smoke-v1` | `sekhar826/pixi-2-balanced-ddp-smoke-v1` |
| `sekhar826/pixel-2-balanced-mixture-smoke-v2` | `sekhar826/pixi-2-balanced-mixture-smoke-v2` |
| `sekhar826/pixel-2-balanced-mixture-smoke-v1` | `sekhar826/pixi-2-balanced-mixture-smoke-v1` |
| `sekhar826/pixel-2-session-1-ce-production-v3` | `sekhar826/pixi-2-session-1-ce-production-v3` |
| `sekhar826/pixel-2-session-1-ce-production-v2` | `sekhar826/pixi-2-session-1-ce-production-v2` |
| `sekhar826/pixel-2-session-1-ce-preproduction-smoke` | `sekhar826/pixi-2-session-1-ce-preproduction-smoke` |
| `sekhar826/pixel-2-unified-foundation-recovery-v7` | `sekhar826/pixi-2-unified-foundation-recovery-v7` |
| `sekhar826/pixel-2-unified-foundation-recovery-v6` | `sekhar826/pixi-2-unified-foundation-recovery-v6` |
| `sekhar826/pixel-2-unified-foundation-recovery-v4` | `sekhar826/pixi-2-unified-foundation-recovery-v4` |
| `sekhar826/pixel-2-unified-foundation-recovery-v3` | `sekhar826/pixi-2-unified-foundation-recovery-v3` |
| `sekhar826/pixel-2-session-1-production` | `sekhar826/pixi-2-session-1-production` |
| `sekhar826/pixel-2-optimization-sweep` | `sekhar826/pixi-2-optimization-sweep` |
| `sekhar826/pixel-2-test8-readiness` | `sekhar826/pixi-2-test8-readiness` |
| `sekhar826/pixel-2-test7-training-optimization` | `sekhar826/pixi-2-test7-training-optimization` |
| `sekhar826/pixel-2-test5-full-depth-throughput` | `sekhar826/pixi-2-test5-full-depth-throughput` |
| `sekhar826/pixel-2-test6-functional-compression` | `sekhar826/pixi-2-test6-functional-compression` |
| `sekhar826/pixel-2-test5-test6-optimization` | `sekhar826/pixi-2-test5-test6-optimization` |
| `sekhar826/pixel-2-test3-weight-transfer` | `sekhar826/pixi-2-test3-weight-transfer` |
| `sekhar826/pixel-2-distillation-smoke-01` | `sekhar826/pixi-2-distillation-smoke-01` |

## Dataset display titles

Dataset slugs remain stable because notebooks and checkpoint loaders reference them.

| Stable reference | New title |
|---|---|
| `sekhar826/pixel-2-guarded-cont-12296-20261217` | Pixi 2 Guarded Cont 12296 20261217 |
| `sekhar826/pixel-2-guarded-foundation-v4-evidence` | Pixi 2 Guarded Foundation V4 Evidence |
| `sekhar826/pixel-2-session1-ce-checkpoints` | Pixi 2 Session 1 CE Checkpoints |
| `sekhar826/pixel-2-guarded-foundation-v1-evidence` | Pixi 2 Guarded Foundation V1 Evidence |
| `sekhar826/pixel-2-live-durability-v8-evidence` | Pixi 2 Live Durability V8 Evidence |

Notebook titles were saved without running training. Existing notebook source retains its pinned historical dependencies and checkpoint identifiers.
