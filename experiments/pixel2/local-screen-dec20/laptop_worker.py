from pathlib import Path
import json,time,sys,os,torch,math,hashlib
from pixel2.training.lab_candidates import LabModel
arm=sys.argv[1]
assert torch.cuda.device_count()==1
torch.manual_seed(42)
torch.set_num_threads(2)
root=Path('../outputs')
m=LabModel(False,True)
m.load_state_dict(torch.load('base.pt',map_location='cpu',weights_only=True),strict=True)
m.cuda()
opt=torch.optim.AdamW(m.parameters(),lr=1e-5,weight_decay=.01)
sc=torch.amp.GradScaler('cuda',init_scale=128,growth_interval=1000)
train,dev=json.loads(Path('tokens.json').read_bytes())
def pack(rows,weighted):
 n=max(len(p)+len(y)-1 for d,p,y in rows)
 ids=[];idx=[];targets=[];w=[]
 for j,(d,p,y) in enumerate(rows):
  ids.append((p+y)[:-1]+[0]*(n+1-len(p)-len(y)))
  idx.extend(range(j*n+len(p)-1,j*n+len(p)-1+len(y)))
  targets.extend(y);w.extend([(2. if weighted and d=='reasoning' else 1.)/len(y)]*len(y))
 tensor=lambda a:torch.tensor(a,device='cuda')
 return tensor(ids),dict(index=tensor(idx),targets=tensor(targets),weights=tensor(w)/sum(w))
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
before=evaluate()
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
  portion=sum(2 if arm=='B' and r[0]=='reasoning' else 1 for r in micro)/denom
  with torch.autocast('cuda'):loss=m(ids,batch=kw,mode='masked')*portion
  assert math.isfinite(float(loss))
  sc.scale(loss).backward()

 sc.unscale_(opt)
 norm=torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
 old=sc.get_scale();sc.step(opt);sc.update()
 if sc.get_scale()<old:
  skips+=1;assert skips<20;continue
 cursor+=len(b);step+=1;ntok+=batch_tokens
 if step==1 or step%100==0:print(arm,step,cursor,float(loss),time.monotonic()-start,flush=True)
torch.cuda.synchronize()
elapsed=time.monotonic()-start
assert step>0
info=dict(arm=arm,step=12544+step,parent_sha256=sys.argv[2],train_sha256=sys.argv[3],updates=step,examples=cursor,seconds=elapsed,supervised_tokens=ntok,skips=skips,peak_bytes=torch.cuda.max_memory_allocated(),before=before,reasoning_weight=2 if arm=='B' else 1)
f=root/f'pixi-experiment-{arm}.pt'
torch.save(dict(model=m.state_dict(),optimizer=opt.state_dict(),scaler=sc.state_dict(),info=info),f)
check=torch.load(f,map_location='cpu',weights_only=True)
assert all(torch.equal(v.cpu(),check['model'][k]) and torch.isfinite(v).all().item() for k,v in m.state_dict().items())
del check
with f.open('rb') as stream:
 h=hashlib.sha256()
 for chunk in iter(lambda:stream.read(8388608),b''):h.update(chunk)
info.update(checkpoint_sha256=h.hexdigest(),after=evaluate())
(root/f'metrics-{arm}.json').write_text(json.dumps(info,indent=2))
print('verified',arm,info,flush=True)
