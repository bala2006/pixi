"""Readiness for a future worker. Call gpu_ready.preflight before allocating CUDA memory."""
import math,time,torch
def stable(times):
 return len(times)>=3 and all(math.isfinite(t) and t>0 for t in times[-3:]) and max(times[-3:])<=min(times[-3:])*1.15
def warmup(model,grad,batches,report=print,indices=(0,19,39,59,79,99,119,139,159,179,199,219)):
 """Call only with a pure forward/backward callback on a fresh model. No step."""
 if any(p.grad is not None for p in model.parameters()):raise RuntimeError('Pending gradients')
 versions=[p._version for p in model.parameters()]
 times=[]
 try:
  with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
   for _ in range(10):
    elapsed=0.
    for i in indices:
     torch.cuda.synchronize();start=time.perf_counter()
     grad(batches[i])
     norm=torch.nn.utils.clip_grad_norm_(model.parameters(),float('inf'))
     if not math.isfinite(float(norm)):raise RuntimeError('Nonfinite gradient during warm-up')
     torch.cuda.synchronize();elapsed+=time.perf_counter()-start
    times.append(elapsed);report(f'Warm-up pass {len(times)} took {elapsed:.2f}s')
    if stable(times):break
 finally:
  model.zero_grad(set_to_none=True)
 if versions!=[p._version for p in model.parameters()]:raise RuntimeError('Parameter mutation during warm-up')
 if not stable(times):raise RuntimeError('Unstable GPU timing')
 torch.cuda.reset_peak_memory_stats()
 return times
