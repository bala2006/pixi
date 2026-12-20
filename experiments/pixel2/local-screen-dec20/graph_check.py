from gpu_ready import *
from fixed_pass import FixedPass
import torch
for attempt in range(6):
 samples=preflight()
 if not guard(samples):break
if guard(samples):raise SystemExit(2)
exec(Path('clean_replay.py').read_text().split("import torch\n")[1].split("current=0;")[0])
# The checkpointed output loss has no random operations.
from functools import partial
lab.checkpoint=partial(lab.checkpoint,preserve_rng_state=False)
def prepare(i):
 sub=batches[i];ids,kw=pack([train[k] for k in sub],True)
 assert ids.numel()<=384 and ids.shape[1]<=48 and len(kw['targets'])<=128
 n=128-len(kw['targets'])
 kw['index']+=kw['index']//ids.shape[1]*(48-ids.shape[1])
 return (F.pad(ids,(0,48-ids.shape[1])),F.pad(kw['valid'],(0,48-ids.shape[1])),*[F.pad(kw[k],(0,n)) for k in ('index','targets','weights')],F.pad(torch.cat([cache[j] for j in sub]).cuda(),(0,0,0,0,0,n)))
def call(ids,valid,ix,y,w,t):
 global teacher
 teacher=t
 with torch.autocast('cuda'):return m(ids,batch=dict(valid=valid,index=ix,targets=y,weights=w),mode='masked')
scale=torch.tensor(128.,device='cuda')
indices=[19,59,119,159,199,219]
sample=prepare(indices[0])
gp=FixedPass(m,call,sample,scale)
def normal(data):
 m.zero_grad(set_to_none=True)
 l=call(*data);(l*scale).backward()
 return l
def graph(data):return gp.replay(data,scale)
def collect():
 return [p.grad.detach().cpu().clone() if p.grad is not None else None for p in m.parameters()]
def compare(a):
 norms=[];deltas=[]
 for p,g in zip(m.parameters(),a):
  if g is None:assert p.grad is None;continue
  v=p.grad.detach().cpu()
  norms.append(float(g.norm())**2);deltas.append(float((g-v).norm())**2)
 return (sum(deltas)/sum(norms))**.5
checks=[]
for i in [19,119]:
 data=prepare(i)
 ref=float(normal(data));grads=collect()
 val=float(graph(data));err=compare(grads);del grads
 assert abs(ref-val)<1e-4 and err<1e-4,(ref,val,err)
 sub=batches[i];ids,kw=pack([train[k] for k in sub],True)
 base=float(normal((ids,kw['valid'],kw['index'],kw['targets'],kw['weights'],torch.cat([cache[j] for j in sub]).cuda())))
 g=collect();graph(data);diff=compare(g);del g
 print('parity',i,ref,val,err,base,diff,flush=True)
 checks.append(dict(update=i+1,padded=ref,captured=val,relative_error=err,original=base,unpadded_relative_error=diff))
assert all(abs(x['original']-x['captured'])<.01 and x['unpadded_relative_error']<.1 for x in checks)
tele=[];current='warmup';stopped=threading.Event()
def poll():
 while not stopped.is_set():
  tele.append(dict(sample_gpu(),mode=current));stopped.wait(.5)
from gpu_ready import sample as sample_gpu
threading.Thread(target=poll,daemon=True).start()
times=[]
for j in range(4):
 for k in (['eager','graph'] if j%2==0 else ['graph','eager']):
  current=k;torch.cuda.synchronize();t=time.perf_counter()
  for i in indices:
   if k=='eager':grad(batches[i])
   else:graph(prepare(i))
   norm=torch.nn.utils.clip_grad_norm_(m.parameters(),float('inf'))
   assert math.isfinite(float(norm))
  torch.cuda.synchronize()
  times.append(dict(mode=k,seconds=time.perf_counter()-t))
  print(times[-1],flush=True)
stopped.set()
Path('graph_check.json').write_text(json.dumps(dict(checks=checks,times=times,telemetry=tele,peak=torch.cuda.max_memory_allocated()),indent=2))
