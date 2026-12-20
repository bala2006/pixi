# Reproduction and limits

Use a fresh isolated workspace. Keep private weights and token caches outside the repository. The script snapshots live in [experiments](../../../../experiments/pixel2/local-screen-dec20). Copy them to a private work directory with a sibling outputs directory. Create outputs/Experiment-F. Inside work, use a checkout named pixi at 150d15c89d711e5bf42d3fdd6bafedafd23f85dc. Copy its src/pixel2 to dsrc/pixel2 and overlay the two recorded D files. Commands assume the work directory. These scripts create and overwrite local outputs. Do not execute launch.py outside the archived notebook harness.

Environment at run time included Windows, an RTX 4050 Laptop GPU with 6 GiB, Python 3.12, torch 2.8.0+cu128, Transformers 4.57.6, tokenizers 0.22.2 and PyArrow. Full historical dependency lock, per-process power mode, GPU clocks and per-step traces for A–E were not captured. Seeded runs use a wall-clock budget. Different schedules and host load can yield different step counts. The F monitor is a separate process reading local atomic JSON. Use an interactive terminal.

## Restore

Owner-only input is Kaggle sekhar826/pixel-2-guarded-cont-12296-20261217 version 5. Use approved dataset access to extract into remote. The parent SHA-256 is dec7f817eb66c83ab0f4040c7a536858eca23873f02561fdad86840404832277. See laptop.py for manifest verification, parent reconstruction and base.pt. Do not unpickle files without verifying identity. Candidate files are private local pixi-experiment-LETTER.pt. The F file is in the Experiment-F subfolder. No cloud backup of local model binaries is claimed. Retain original owner files. Use checkpoints.json to verify copies. Models export reference keys. E/F packed optimizer states require the matching training layouts and are not production restart payloads.

## Script order

1. Build the 50k set with build.py followed by mix.py in the same namespace, then check.py. Validate against validation.json. Public sources are revision-pinned in build.py. Access and redistribution terms in sources.md apply. Never execute downloaded training text. Import prerequisites must be present, including tokenizers and pyarrow.
2. Run laptop.py for A then B. It derives laptop_worker.py from worker.py. The original Kaggle dual attempt had separate workers but no execution evidence. Run fresh.py for the first comparison.
3. Use teacher_download.py for LiquidAI/LFM2.5-350M at 9921cd4d82c0e3986887aa4b376f9446729ef8a3. For D onward also fetch chat_template.jinja and tokenizer_config.json at that same revision into teacher. Honor the LFM license. Use cdata.py, teach.py then train_c.py with PYTHONPATH=pixi/src for C. Historical freeze.py is imported by cdata.py. Use score_c.py and report_c.py. route_check.py, pairs.py, diag.py, bos.py and control.py are follow-up diagnostics.
4. D uses teach_d.py then train_d.py. E reuses teach_d.pt and runs train_e.py. The full-capacity E benchmark uses bench_e.py. The earlier rejected limited-capacity variant has a preserved failure log only. Use freeze_d.py or freeze_e.py before training as applicable, followed by score_d.py or score_e.py and the matching report script. teacher_eval.py scores the teacher on D. measure_teacher.py summarizes token eligibility.
5. F uses lessons_f.py, teach_f.py and freeze_f.py. Run bench_f.py for the routing probe, dashboard_f.py in a separate visible terminal and train_f.py in the training process. Run score_f.py and report_f.py after the checkpoint exists. External monitor status is set by live_f.py. Preflight failure source is archived separately. The active trainer uses schedule_f.py.
6. Evaluation should reuse the published panels byte-for-byte. Preserve expected hashes when moving between line-ending conventions. No model artifacts need to be downloaded to inspect the recorded predictions.

## Evidence gaps

This is a retrospective exploratory archive. No pre-registered confirmatory claim. Each attempt links here. Missing event streams, exact UTC bounds when unknown, raw remote logs, exact patch histories and nonredistributable artifacts have not been reconstructed. Historical logs are sanitized excerpts of available original files, including a shared A/B stream. Original hashes identify private data and checkpoints, not standalone reproduction guarantees. No physical Android device was driven.
