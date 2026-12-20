from pathlib import Path
src=Path('clean_replay.py').read_text()
exec(src.split('for j,i in enumerate(')[0])
def stable(times):
 return len(times)>=3 and max(times[-3:])<=min(times[-3:])*1.15
def warmup():
 global current
 times=[]
 try:
  for j in range(10):
   elapsed=[]
   for i in indices:
    current=j*len(indices)+len(elapsed)
    assert batches[i]==order[i*8:i*8+8]
    torch.cuda.synchronize();t=time.perf_counter()
    mb=grad(batches[i])
    norm=torch.nn.utils.clip_grad_norm_(m.parameters(),float('inf'))
    assert math.isfinite(float(norm))
    torch.cuda.synchronize();elapsed.append(time.perf_counter()-t)
    result.append(dict(iteration=current,update=i+1,seconds=elapsed[-1],tokens=sum(q[2] for q in mb)))
   times.append(sum(elapsed))
   print('pass',j+1,times[-1],flush=True)
   if stable(times):break
 finally:
  stopped.set()
  Path('stable_replay.json').write_text(json.dumps(dict(preflight=samples,passes=times,stable=stable(times),telemetry=tele,timing=result),indent=2))
 opt.zero_grad(set_to_none=True)
 if not stable(times):raise SystemExit('Timing unstable. Do not start timed work.')
 print('stable',times[-3:],flush=True)
warmup()
