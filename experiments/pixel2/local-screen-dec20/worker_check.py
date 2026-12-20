from pathlib import Path
from worker_ready import warmup
exec(Path('clean_replay.py').read_text().split('current=0;')[0])
times=warmup(m,grad,batches)
assert all(p.grad is None for p in m.parameters()) and not opt.state
Path('worker_check.json').write_text(json.dumps(dict(passes=times,preflight=samples,optimizer_steps=0),indent=2))
