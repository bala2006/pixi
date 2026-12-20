# Reproduce G

Follow the [series setup](../REPRODUCE.md) through F cache creation. Use a new private copy of work with the E and F checkpoints, metrics, original test panels, training pools and teacher cache. Restore e-order.json from this folder to work. Make a sibling outputs/Experiment-G folder. Keep all trained weights and restricted inputs private.

Run prepare_g.py then freeze_g.py from work with the CUDA environment. Check the test hash from protocol.md. Start dashboard_g.py in a separate console and train_g.py in the main one. The trainer imports prepare_g.py to rebuild the deterministic selection. Use an empty destination. After verification run score_g.py, report_g.py and compare_g.py in order. Capture stdout into corresponding logs. The monitor consumes live_g.json. Call live_g.live("Complete", "Done") when finished. Load comparison-G.html locally to filter results. The public records use LF text. The exported model uses reference weights and the optimizer expects E packed matrices.

Run prefix_g.py after verification to regenerate prefix.json from the local pools and saved orders. It assumes a 384-token cap with zero OOM retries, as observed.
