from weight_mass import *
import torch
from torch.nn import functional as F
import sys,random
sys.path.insert(0,'dsrc')
from pixel2.training.lab_candidates import LabModel
from fast_e import convert
torch.set_num_threads(3)
torch.manual_seed(8)
p=out/'pixi-experiment-H.pt'
with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==J(out/'metrics-H.json')['checkpoint_sha256']
model=LabModel(False,True)
model.load_state_dict(torch.load(p,map_location='cpu',mmap=True,weights_only=True)['model'])
model.eval().requires_grad_(False)
v,h,cache=torch.load('teach_h.pt',map_location='cpu',weights_only=True,mmap=True)
assert v=='bos-h1' and h==sha('hrows.json')
variants=[('uniform',0,0),('newline_only',1,0),('bonus_only',0,1),('H',1,1)]
def get_hidden(ids,pro):
 x=model.up(model.emb(ids))
 for b in model.blocks:x,_=b(x,pro)
 return model.norm(x) @ model.up.weight
def deriv(indices,pro):
 batch=[rows[i] for i in indices]
 n=max(len(p+y)-1 for _,p,y in batch)
 ids=torch.tensor([(p+y)[:-1]+[0]*(n+1-len(p+y)) for _,p,y in batch])
 hid=get_hidden(ids,pro)
 x=torch.cat([hid[j,len(p)-1:len(p)+len(y)-1] for j,(_,p,y) in enumerate(batch)])
 z=(x @ model.emb.weight.T).requires_grad_()
 lp=z.log_softmax(-1)
 y=torch.tensor([k for d,p,y in batch for k in y])
 u=torch.cat([cache[i] for i in indices])
 ce=-lp.gather(1,y[:,None]).flatten()
 k=u[:,:,0].long();v=u[:,:,1]
 q=lp.gather(1,k)
 soft=-(v*q).sum(1)-(1-v.sum(1)).clamp_min(0)*(1-q.exp().sum(1)).clamp_min(1e-6).log()
 alpha=.2*((k[:,0]==y)&(v[:,0]>=.5)).float()
 terms=(1-alpha)*ce+alpha*soft
 # Each logit row contributes independently. Reweight the exact derivative.
 raw=torch.autograd.grad(terms.sum(),z,retain_graph=True)[0]
 result={}
 for name,mask,bonus in variants:
  w=torch.tensor([a/len(batch) for d,p,t in batch for a in weights(d,t,mask,bonus)])
  approx=w[:,None]*raw
  dz=torch.autograd.grad((w*terms).sum(),z,retain_graph=True)[0]
  if name=='H':
   # Compare direct differentiation with independently scaled rows.
   direct=torch.autograd.grad((w*terms).sum(),z)[0]
   print("gradient discrepancy",float((direct-approx).abs().max()),"finite",bool(direct.isfinite().all()),flush=True)
   assert direct.isfinite().all()
  # Directional change of tab minus JSON under a unit descent step on output rows only.
  projected=-((dz[:,707]-dz[:,38685]) @ x) @ probe.T
  result[name]=dict(loss=float((w*terms.detach()).sum()),logit_grad_norm=float(dz.norm()),margin_delta=float(projected.mean()))
 return result
panel=J(out/'test-H.json')['main'][:16]
rng=random.Random(73)
blocks=[order[j:j+8] for j in range(0,len(order),8)]
selected=[]
for lo in range(0,570,57):
 options=[i for i in range(lo,lo+57) if any(rows[j][0] in actions for j in blocks[i]) and any(rows[j][0] in {'age','binary','equation','screen','path'} for j in blocks[i]) and sum(len(rows[j][2]) for j in blocks[i])<190]
 if options:selected.append(rng.choice(options))
stats=[]
for pro in [False,True]:
 prompts=[prompt(t['prompt']) for t in panel]
 n=max(map(len,prompts));a=get_hidden(torch.tensor([p+[0]*(n-len(p)) for p in prompts]),pro)
 probe=a[range(16),[len(p)-1 for p in prompts]]
 for i in selected:
  res=deriv(blocks[i],pro)
  stats.append(dict(pro=pro,update=i+1,result=res))
  print(pro,i+1,flush=True)
save('matched_loss.json',stats)
for name,_,_ in variants:
 print(name,{k:sum(x['result'][name][k] for x in stats)/len(stats) for k in stats[0]['result'][name]})
