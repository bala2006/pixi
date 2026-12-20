from gpu_ready import *
samples=preflight()
for attempt in range(5):
 if not guard(samples):break
 samples=preflight()
if guard(samples):raise SystemExit(2)
import torch
s=Path('train_h.py').read_text().split('print(\'starting timed run\'')[0]
s=s.replace("assert not (root/'pixi-experiment-H.pt').exists()", "assert (root/'metrics-H.json').exists()")
exec(s)
meter.on=False
current=0;tele=[];stopped=threading.Event()
def watch():
 while not stopped.is_set():
  tele.append(dict(sample(),iteration=current));stopped.wait(.6)
threading.Thread(target=watch,daemon=True).start()
order=J('h-order.json')
indices=[0,19,39,59,79,99,119,139,159,179,199,219]
result=[]
for j,i in enumerate([0,19,39]+indices*3):
 current=j-3
 assert batches[i]==order[i*8:i*8+8]
 torch.cuda.synchronize();t=time.perf_counter()
 mb=grad(batches[i])
 norm=torch.nn.utils.clip_grad_norm_(m.parameters(),float('inf'))
 assert math.isfinite(float(norm))
 torch.cuda.synchronize()
 result.append(dict(iteration=current,update=i+1,seconds=time.perf_counter()-t,tokens=sum(q[2] for q in mb)))
 if j%6==2:print(current,result[-1],flush=True)
stopped.set()
z=[x for x in result if x['iteration']>=0]
print('pass times',[sum(x['seconds'] for x in z[i:i+12]) for i in [0,12,24]])
print('medians',{k:statistics.median(x[k] for x in tele) for k in ['clocks.sm','power.draw','temperature.gpu','utilization.gpu','memory.free']})
Path('clean_replay.json').write_text(json.dumps(dict(preflight=samples,telemetry=tele,timing=result),indent=2))
