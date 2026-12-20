import sys
sys.path.insert(0,'dsrc')
from pathlib import Path
import json,time,sys,os,torch,math,hashlib
from pixel2.training.lab_candidates import LabModel
import collections
import pixel2.training.lab_candidates as lab
from torch.nn import functional as F
arm='F'
sha='dec7f817eb66c83ab0f4040c7a536858eca23873f02561fdad86840404832277'
parent=next(Path('parent').glob('*.pt'))
with parent.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
rowhash=hashlib.sha256(Path('frows.json').read_bytes()).hexdigest()
version,key,cache=torch.load('teach_f.pt',map_location='cpu',weights_only=True)
assert key==rowhash and version=='bos-v1'
from live_f import live
from schedule_f import Scheduler,store_inputs
import loss_f
def kd(h,targets,weights,up,emb,chunk=128):
 return loss_f.fused(h,targets,weights,up,emb,teacher)
assert torch.cuda.device_count()==1
torch.manual_seed(42)
torch.set_num_threads(2)
root=Path('../outputs/Experiment-F')
m=LabModel(False,True)
m.load_state_dict(torch.load(parent,map_location='cpu',weights_only=False)['model'],strict=True)
from fast_f import convert,export
from curriculum_e import build,schedule
convert(m)
m.cuda()
opt=torch.optim.AdamW(m.parameters(),lr=1e-5,weight_decay=.01,fused=True)
sc=torch.amp.GradScaler('cuda',init_scale=128,growth_interval=1000)
dev=json.loads(Path('tokens.json').read_bytes())[1];train=json.loads(Path('frows.json').read_bytes());assert len(train)==len(cache)==18783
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
loss_f.prepare()
sched=Scheduler(train,cache)
get=store_inputs(train,cache)
batches=[];history=[];buffer=[];domains=[]
root.joinpath("teacher-coverage.json").write_text(json.dumps(sched.baseline,indent=2))
before=json.loads((root.parent/'metrics-D.json').read_bytes())['before']
original=lab.chunked_ce;lab.chunked_ce=kd
used=[];micros=collections.Counter();actual=padded=0;cap=384;oom=0
lengths=[len(p)+len(y)-1 for d,p,y in train]
def grad(batch):
 global teacher
 opt.zero_grad(set_to_none=True)
 mb=[];n=max(lengths[i] for i in batch)
 size=8 if n*8<=cap else 4 if n*4<=cap else 2 if n*2<=cap else 1
 for j in range(0,len(batch),size):
  sub=batch[j:j+size];micro=[train[i] for i in sub]
  ids,kw,teacher=get(sub)
  with torch.autocast('cuda'):loss=m(ids,batch=kw,mode='masked')*(len(sub)/len(batch))
  sc.scale(loss).backward()
  buffer.append(loss.detach()*(len(batch)/len(sub)));domains.append([train[i][0] for i in sub])
  mb.append((len(sub),ids.numel(),len(kw['targets'])))
 return mb
torch.cuda.empty_cache();torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats()
print('starting timed run',flush=True)
wall=time.time();tick=0;start=time.monotonic();step=cursor=skips=ntok=0
while time.monotonic()-start<600:
 if step==len(batches):
  if buffer:
   for ds,l in zip(domains,torch.stack(buffer).tolist()):sched.observe(ds,[l]*len(ds))
   domains.clear();buffer.clear()
  batches.extend(sched.window())
 b=batches[step]
 try:mb=grad(b)
 except torch.cuda.OutOfMemoryError:
  if cap<=128:raise
  cap=max(128,cap//2);oom+=1;opt.zero_grad(set_to_none=True);torch.cuda.empty_cache();continue
 sc.unscale_(opt)
 norm=torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
 old=sc.get_scale();sc.step(opt);sc.update()
 if sc.get_scale()<old:
  skips+=1;assert skips<20;continue
 assert math.isfinite(float(norm))
 used.extend(b);cursor+=len(b);step+=1
 actual+=sum(lengths[i] for i in b)
 for size,n,nt in mb:micros[size]+=1;padded+=n;ntok+=nt
 if step==1 or time.monotonic()-start>=tick:
  seconds=time.monotonic()-start;tick=seconds+.5
  live('Training',f'{step} steps  {ntok/seconds:.0f} tok/s  {torch.cuda.max_memory_allocated()/2**30:.2f} GiB',wall)
 if step==1 or step%25==0:
  history.append(dict(step=step,elapsed=time.monotonic()-start,tokens=ntok,peak=torch.cuda.max_memory_allocated(),grad_norm=float(norm)))
 if step==1 or step%100==0:print(arm,step,cursor,ntok,round(time.monotonic()-start,2),round(torch.cuda.max_memory_allocated()/2**30,3),flush=True)
torch.cuda.synchronize()
elapsed=time.monotonic()-start
assert step>0
live('Saving and verifying','Training complete. Reloading exported checkpoint and evaluating both modes...')
(root/'progress.json').write_text(json.dumps(history,indent=2))
(root/'skills.json').write_text(json.dumps(sched.loss,indent=2))
eligible=first=0
for i in used:
 u=cache[i][:,0];ok=(u[:,0].long()==torch.tensor(train[i][2]))&(u[:,1]>=.5)
 eligible+=int(ok.sum());first+=int(ok[0])
Path('f-order.json').write_text(json.dumps(used))
info=dict(arm=arm,step=12544+step,parent_sha256=sha,train_sha256=rowhash,order_sha256=hashlib.sha256(Path('f-order.json').read_bytes()).hexdigest(),cache_format=version,padding_mask=True,first_kd=first,kd_tokens=eligible,kd_weight=.2,teacher='LiquidAI/LFM2.5-350M',mix=dict(collections.Counter(train[i][0] for i in used)),updates=step,examples=cursor,unique=len(set(used)),seconds=elapsed,supervised_tokens=ntok,skips=skips,peak_bytes=torch.cuda.max_memory_allocated(),reserved=torch.cuda.max_memory_reserved(),before=before,baseline_source='D same parent',oom_retries=oom,actual=actual,padded_total=padded,padding_fraction=1-actual/padded,microbatches=dict(micros))
f=root/f'pixi-experiment-{arm}.pt'
torch.save(dict(model=export(m),optimizer=opt.state_dict(),scaler=sc.state_dict(),info=info),f)
del opt,get
torch.cuda.empty_cache()
check=torch.load(f,map_location='cpu',weights_only=True)
assert all(torch.equal(v.cpu(),check['model'][k]) and torch.isfinite(v).all().item() for k,v in export(m).items())
del check
torch.cuda.empty_cache()
with f.open('rb') as stream:
 h=hashlib.sha256()
 for chunk in iter(lambda:stream.read(8388608),b''):h.update(chunk)
lab.chunked_ce=original;info.update(checkpoint_sha256=h.hexdigest(),after=evaluate())
(root/f'metrics-{arm}.json').write_text(json.dumps(info,indent=2))
print('verified',arm,info,flush=True)
