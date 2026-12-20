from pathlib import Path
import json,statistics,random
E=Path('train_e.py').read_text()
G=Path('train_g.py').read_text()
exec(E.split("print('starting timed run'")[0])
import live_g
from tokenizers import Tokenizer
base=(train,cache,lengths,pack,grad)
exec(G[G.index('def pack('):G.index('@torch.no_grad()')])
exec(G[G.index('def grad('):G.index('torch.cuda.empty_cache();torch.cuda.synchronize();torch.cuda.reset_peak')])
ver,h,ct=torch.load('teach_f.pt',map_location='cpu',weights_only=True)
assert h==hashlib.sha256(Path('frows.json').read_bytes()).hexdigest()
mapping=json.loads(Path('g-map.json').read_bytes())
gt=json.loads(Path('grows.json').read_bytes())
variants={'E':base,'G':(gt,[ct[i] for i in mapping],[len(p)+len(y)-1 for _,p,y in gt],pack,grad)}
for group in opt.param_groups:group['lr']=0.
def step(arm,i):
 global train,cache,lengths,pack,grad
 train,cache,lengths,pack,grad=variants[arm]
 torch.cuda.synchronize()
 a,b=torch.cuda.Event(enable_timing=True),torch.cuda.Event(enable_timing=True)
 a.record();cpu=time.process_time();t=time.perf_counter()
 mb=grad(batches[i])
 sc.unscale_(opt)
 norm=torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
 old=sc.get_scale();sc.step(opt);sc.update()
 assert sc.get_scale()==old and math.isfinite(float(norm))
 b.record();torch.cuda.synchronize()
 return [arm,i,time.perf_counter()-t,sum(x[1] for x in mb),sum(x[2] for x in mb),time.process_time()-cpu,a.elapsed_time(b)/1000,time.time()]
for k in 'EGGE':step(k,302)
rng=random.Random(117)
indices=[rng.randrange(i,i+25) for i in range(0,750,25)]
res=[]
for j,i in enumerate(indices):
 for arm in ('EGGE' if j%2==0 else 'GEEG'):
  res.append(step(arm,i))
 if j%5==4:print('pairs',j+1,flush=True)
for arm in 'EG':
 a=[x[2] for x in res if x[0]==arm]
 print(arm,sum(a),statistics.median(a),flush=True)
Path('replay_h.json').write_text(json.dumps(dict(rows=res,writes=json.loads(Path('first_h.json').read_bytes())['writes']),indent=2))
