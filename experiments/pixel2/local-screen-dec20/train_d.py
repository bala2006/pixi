import sys
sys.path.insert(0,'dsrc')
from pathlib import Path
import json,time,sys,os,torch,math,hashlib
from pixel2.training.lab_candidates import LabModel
import collections
import pixel2.training.lab_candidates as lab
from torch.nn import functional as F
arm='D'
sha='dec7f817eb66c83ab0f4040c7a536858eca23873f02561fdad86840404832277'
parent=next(Path('parent').glob('*.pt'))
with parent.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
rowhash=hashlib.sha256(Path('crows.json').read_bytes()).hexdigest()
version,key,cache=torch.load('teach_d.pt',map_location='cpu',weights_only=True)
assert key==rowhash and version=='bos-v1'
def kd(h,targets,weights,up,emb,chunk=128):
 def part(x,y,w,u):
  z=F.linear(F.linear(x,up.T),emb).float()
  lp=z.log_softmax(-1)
  ce=-lp.gather(1,y[:,None]).squeeze(1)
  k=u[:,:,0].long();v=u[:,:,1]
  q=lp.gather(1,k)
  tail=(1-v.sum(1)).clamp_min(0)
  soft=-(v*q).sum(1)-tail*(1-q.exp().sum(1)).clamp_min(1e-6).log()
  alpha=0.20*((k[:,0]==y)&(v[:,0]>=.5)).float()
  return (w*((1-alpha)*ce+alpha*soft)).sum()
 return sum(lab.checkpoint(part,*items,use_reentrant=False) for items in zip(h.split(chunk),targets.split(chunk),weights.split(chunk),teacher.split(chunk)))

assert torch.cuda.device_count()==1
torch.manual_seed(42)
torch.set_num_threads(2)
root=Path('../outputs')
m=LabModel(False,True)
m.load_state_dict(torch.load(parent,map_location='cpu',weights_only=False)['model'],strict=True)
m.cuda()
opt=torch.optim.AdamW(m.parameters(),lr=1e-5,weight_decay=.01)
sc=torch.amp.GradScaler('cuda',init_scale=128,growth_interval=1000)
dev=json.loads(Path('tokens.json').read_bytes())[1];train=json.loads(Path('crows.json').read_bytes());assert len(train)==len(cache)==6400
def pack(rows,weighted):
 n=max(len(p)+len(y)-1 for d,p,y in rows)
 ids=[];idx=[];targets=[];w=[]
 for j,(d,p,y) in enumerate(rows):
  ids.append((p+y)[:-1]+[0]*(n+1-len(p)-len(y)))
  idx.extend(range(j*n+len(p)-1,j*n+len(p)-1+len(y)))
  targets.extend(y);w.extend([(2. if weighted and d=='reasoning' else 1.)/len(y)]*len(y))
 tensor=lambda a:torch.tensor(a,device='cuda')
 return tensor(ids),dict(valid=torch.arange(n,device='cuda')[None,:]<tensor([len(p)+len(y)-1 for _,p,y in rows])[:,None],index=tensor(idx),targets=tensor(targets),weights=tensor(w)/sum(w))
@torch.no_grad()
def evaluate():
 m.eval();metrics={}
 for domain in sorted(set(x[0] for x in dev)):
  rows=[x for x in dev if x[0]==domain]
  for pro in (False,True):
   total=0.
   for i in range(0,len(rows),4):
    b=rows[i:i+4];ids,kw=pack(b,False)
    with torch.autocast('cuda'):ce,_=m.supervised(ids,kw,pro)
    total+=float(ce)*len(b)
   assert math.isfinite(total)
   metrics[domain+('_pro' if pro else '_flash')]=total/len(rows)
 m.train();return metrics
@torch.no_grad()
def pad_test():
 m.eval()
 for pro in [False,True]:
  a,b=pack(train[:4],False)
  assert int(b['valid'].sum())==sum(len(p)+len(y)-1 for _,p,y in train[:4])
  ce,aux=m.supervised(a,b,pro)
  n=a.size(1);b['index']+=b['index']//n*13
  b['valid']=F.pad(b['valid'],(0,13),value=False)
  ce2,aux2=m.supervised(F.pad(a,(0,13),value=123),b,pro)
  print('padding check',pro,float(ce-ce2),float(aux-aux2),flush=True)
  torch.testing.assert_close(ce,ce2,rtol=1e-4,atol=1e-5)
  torch.testing.assert_close(aux,aux2,rtol=1e-4,atol=1e-5)
 m.train()
assert Path(lab.__file__).resolve().is_relative_to(Path('dsrc').resolve())
pad_test()
if '--verify' in sys.argv:sys.exit(0)
before=evaluate();original=lab.chunked_ce;lab.chunked_ce=kd;eligible=0
print(arm,'baseline',before,flush=True)

print('starting timed run',flush=True)
start=time.monotonic();step=cursor=skips=ntok=0
while time.monotonic()-start<600:
 b=train[cursor:cursor+8]
 assert b
 opt.zero_grad(set_to_none=True)
 denom=sum(2 if arm=='B' and r[0]=='reasoning' else 1 for r in b)
 batch_tokens=0
 for j in range(0,len(b),4):
  micro=b[j:j+4]
  ids,kw=pack(micro,arm=='B')
  batch_tokens+=len(kw['targets'])
  teacher=torch.cat(cache[cursor+j:cursor+j+len(micro)]).cuda()
  eligible_batch=int(((teacher[:,0,0].long()==kw['targets'])&(teacher[:,0,1]>=.5)).sum())
  eligible_step=(eligible_step if j else 0)+eligible_batch
  portion=sum(2 if arm=='B' and r[0]=='reasoning' else 1 for r in micro)/denom
  with torch.autocast('cuda'):loss=m(ids,batch=kw,mode='masked')*portion
  assert math.isfinite(float(loss.detach()))
  sc.scale(loss).backward()

 sc.unscale_(opt)
 norm=torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
 old=sc.get_scale();sc.step(opt);sc.update()
 if sc.get_scale()<old:
  skips+=1;assert skips<20;continue
 eligible+=eligible_step;cursor+=len(b);step+=1;ntok+=batch_tokens
 if step==1 or step%100==0:print(arm,step,cursor,float(loss.detach()),time.monotonic()-start,flush=True)
torch.cuda.synchronize()
elapsed=time.monotonic()-start
assert step>0
info=dict(arm=arm,step=12544+step,parent_sha256=sha,train_sha256=rowhash,cache_format=version,padding_mask=True,first_kd=sum(int(t[0,0,0])==r[2][0] and float(t[0,0,1])>=.5 for t,r in zip(cache[:cursor],train)),kd_tokens=eligible,kd_weight=.2,teacher='LiquidAI/LFM2.5-350M',mix=dict(collections.Counter(r[0] for r in train[:cursor])),updates=step,examples=cursor,seconds=elapsed,supervised_tokens=ntok,skips=skips,peak_bytes=torch.cuda.max_memory_allocated(),before=before,reasoning_weight=2 if arm=='B' else 1)
f=root/f'pixi-experiment-{arm}.pt'
torch.save(dict(model=m.state_dict(),optimizer=opt.state_dict(),scaler=sc.state_dict(),info=info),f)
check=torch.load(f,map_location='cpu',weights_only=True)
assert all(torch.equal(v.cpu(),check['model'][k]) and torch.isfinite(v).all().item() for k,v in m.state_dict().items())
del check
with f.open('rb') as stream:
 h=hashlib.sha256()
 for chunk in iter(lambda:stream.read(8388608),b''):h.update(chunk)
lab.chunked_ce=original;info.update(checkpoint_sha256=h.hexdigest(),after=evaluate())
(root/f'metrics-{arm}.json').write_text(json.dumps(info,indent=2))
print('verified',arm,info,flush=True)
