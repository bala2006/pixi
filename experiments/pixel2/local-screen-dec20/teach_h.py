from prepare_h import *
import torch
exec(Path('teach_f.py').read_text().split('rows=json')[0])
rows=J('hrows.json');lessons=J('h-lessons.json')
v,key,cache=torch.load('teach_d.pt',map_location='cpu',weights_only=True)
assert key==sha('crows.json') and v=='bos-v1'
examples={'age':('Tom is older than Nell. Nell is older than Al. Who is oldest?','Tom'),'binary':('All lapins sleep. Tay is a lapin. Does Tay sleep?','yes'),'equation':(mathq(23,'-',11),'23 - 11 = 12'),'screen':(screen(['Exit','Bold','Copy'],'duplicate the selection'),'Copy'),'path':(path(['Panel','Launch','Main'],0),'Main > Launch > Panel')}
def ids(i,demo):
 d,p,y=rows[i]
 if not demo:return [1]+p
 q,a=examples[d]
 return [1]+prompt(q)+enc(a+'<|im_end|>\n')+p
by=collections.defaultdict(dict)
for k in lessons:
 i=int(k);d,p,y=rows[i];by[d].setdefault(tuple(p),[]).append(i)
rng=random.Random(901)
pilot=[]
for d,groups in by.items():pilot.extend(rng.sample([v[0] for v in groups.values()],24))
@torch.inference_mode()
def predict(indices,demo):
 result={}
 seq={i:ids(i,demo) for i in indices}
 ordered=sorted(indices,key=lambda i:len(seq[i])+len(rows[i][2]))
 for j in range(0,len(indices),16):
  sub=ordered[j:j+16];xs=[seq[i]+rows[i][2] for i in sub];n=max(map(len,xs))
  inp=torch.tensor([x+[0]*(n-len(x)) for x in xs],device='cuda')
  h=m.model(input_ids=inp,use_cache=False).last_hidden_state
  z=torch.cat([h[k,len(seq[i])-1:len(xs[k])-1] for k,i in enumerate(sub)])
  if j==0:
   ref=m(input_ids=inp,use_cache=False).logits
   assert ref[0,len(seq[sub[0]])-1].argmax()==m.lm_head(z[0]).argmax()
   del ref
  u=[]
  for part in z.split(128):
   logits=m.lm_head(part).float()
   vals,idx=logits.topk(16,dim=-1)
   u.append(torch.stack([idx.float(),(vals-logits.logsumexp(-1,keepdim=True)).exp()],-1).cpu())
  for i,t in zip(sub,torch.cat(u).split([len(rows[i][2]) for i in sub])):
   assert torch.isfinite(t).all()
   result[i]=t.clone()
  if j%320==0:print('teacher',demo,j,len(indices),flush=True)
 return result
def assess(result):
 stats=collections.defaultdict(collections.Counter)
 for i,t in result.items():
  d,p,y=rows[i];ok=t[:,0,0].long()==torch.tensor(y)
  c=stats[d];c['n']+=1;c['first']+=int(ok[0]);c['full_with_stop']+=int(ok[:-1].all())
  c['eligible_content']+=int((ok&(t[:,0,1]>=.5))[:-2].sum());c['content']+=len(y)-2
 return stats
plain=predict(pilot,False);few=predict(pilot,True)
bp,fp=assess(plain),assess(few)
choose={d: (fp[d]['full_with_stop'],fp[d]['first'],fp[d]['eligible_content']) >= (bp[d]['full_with_stop'],bp[d]['first'],bp[d]['eligible_content']) for d in by}
print('pilot',bp,fp,choose,flush=True)
allrows={}
for use in (False,True):
 idx=[indices[0] for d,groups in by.items() if choose[d]==use for indices in groups.values()]
 allrows.update(predict(idx,use))
accepted=collections.Counter()
for d,groups in by.items():
 for positions in groups.values():
  i=positions[0];u=allrows[i].clone()
  exact=bool((u[:-1,0,0].long()==torch.tensor(rows[i][2][:-1])).all())
  if not exact:u.zero_()
  else:accepted[d]+=1
  u[0]=0;u[-2:]=0
  for k in positions:cache[k]=u
save(out/'teacher-H.json',dict(pilot_ids=pilot,plain=bp,demonstrated=fp,use_demo=choose,selected=assess(allrows),accepted_unique=accepted))
torch.save(('bos-h1',sha('hrows.json'),cache),'teach_h.pt')
print('verified unique continuations',accepted)
