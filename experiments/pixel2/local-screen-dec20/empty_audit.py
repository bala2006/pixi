from score_h import *
from collections import Counter
import statistics
manifest=J('records/research/pixel2/runs/local-screen-dec20/h/checkpoints.json')
batch=tests['main'][:16]
results={}
@torch.inference_mode()
def inspect_tokens(pro,precision,force=False):
 seq=[encode(t['prompt']) for t in batch];gen=[[] for _ in seq];done=set();stats=[]
 start=T.encode('{"action": "click"}',add_special_tokens=False).ids[0]
 with torch.autocast('cuda',enabled=precision):
  for step in range(48 if force else 6):
   n=max(map(len,seq));ids=torch.tensor([s+[0]*(n-len(s)) for s in seq],device='cuda')
   x=m.up(m.emb(ids))
   for block in m.blocks:x,_=block(x,pro)
   h=m.norm(x)[torch.arange(len(seq),device='cuda'),[len(s)-1 for s in seq]]
   logits=torch.nn.functional.linear(torch.nn.functional.linear(h,m.up.weight.T),m.emb.weight).float()
   assert torch.isfinite(logits).all()
   if step==0:
    if force:logits[:,start]=float('inf')
    else:
     prob=logits.softmax(-1)
     for i,row in enumerate(prob):
      val,k=row.topk(4)
      stats.append(dict(top=[(int(idx),T.decode([int(idx)],skip_special_tokens=False),float(v)) for idx,v in zip(k,val)],stop=float(row[2]+row[7]),json=float(row[start])))
   for i,k in enumerate(logits.argmax(-1).tolist()):
    if i in done:continue
    gen[i].append(k)
    if k in (2,7):done.add(i)
    else:seq[i].append(k)
   if len(done)==len(seq):break
 for i,g in enumerate(gen):
  if force:
   ans=T.decode(g).strip()
   stats.append(dict(answer=ans,correct=score(batch[i],ans)))
  else:stats[i].update(ids=g,preview=T.decode(g,skip_special_tokens=False))
 return stats
for tag in ['H','H300','G','E']:
 folder=out if tag.startswith('H') else out.parent if tag=='E' else out.parent/'Experiment-G'
 p=folder/('step-300.pt' if tag=='H300' else f'pixi-experiment-{tag}.pt')
 assert digest(p)==(manifest[1]['sha256'] if tag=='H300' else J(folder/f'metrics-{tag}.json')['checkpoint_sha256'])
 obj=torch.load(p,map_location='cpu',mmap=True,weights_only=True);m.load_state_dict(obj if tag=='H300' else obj['model']);del obj
 for pro in [False,True]:
  key=tag+(' Pro' if pro else ' Flash')
  a=inspect_tokens(pro,True)
  results[key]=a
  print(key,Counter(t['top'][0][1] for t in a),'mean stop',sum(t['stop'] for t in a)/16,'mean JSON',sum(t['json'] for t in a)/16,flush=True)
  if tag=='H':
   print('empty',[(i+1,a[i]['preview'],a[i]['ids']) for i,t in enumerate(J(out/'answers-H.json')['main'][:16]) if not t[key]['answer']],flush=True)
   b=inspect_tokens(pro,False)
   results[key+' fp32']=b
   print('fp32',Counter(t['top'][0][1] for t in b),flush=True)
   f=inspect_tokens(pro,True,True);results[key+' prefix']=f
   print('forced',sum(t['correct'] for t in f),flush=True)
  save('empty_audit.json',results)
