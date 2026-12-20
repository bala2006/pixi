from pathlib import Path
import sys,hashlib,json,re
from live_i import live
out=Path('../outputs/Experiment-I')
raw=(out/'test-I.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='70c93ab55daa7c5adf11ec9d94a27ff7c6fab12f690dee82f0003f35870c5617'
tests=json.loads(raw)
norm=lambda s:' '.join(re.findall(r'\w+',s.casefold()))
sys.path.extend(['toklib','pixi/src'])
from tokenizers import Tokenizer
import torch
from pixel2.training.lab_candidates import LabModel
T=Tokenizer.from_file('cache/tok')
def encode(q):return T.encode('<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n',add_special_tokens=False).ids
def score(t,s):
 a=t['expected']
 if isinstance(a,dict):
  try:return json.loads(s)==a
  except ValueError:return False
 s=s.strip().strip(' .\n\t"\'â€˜â€™`')
 if t['group'] in ['instruction','code']:return s==a
 if t['group']=='equation':return s.replace(' ','')==a.replace(' ','')
 if t['group'] in ('plan','familiar_path'):return [norm(z) for z in s.split('>')]==[norm(z) for z in a.split('>')]
 if t['group']=='math':return s==a
 if t['group']=='screen':return s.casefold()==a.casefold()
 return norm(s)==norm(a)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
torch.set_num_threads(3)
torch.manual_seed(42)
m=LabModel(False,True).eval().cuda()
@torch.inference_mode()
def generate(batch,pro,limit):
 seq=[encode(t['prompt']) for t in batch];gen=[[] for t in batch];done=set();stops=[None]*len(batch)
 with torch.autocast('cuda'):
  for step in range(limit):
   n=max(map(len,seq))
   ids=torch.tensor([s+[0]*(n-len(s)) for s in seq],device='cuda')
   x=m.up(m.emb(ids))
   for block in m.blocks:x,_=block(x,pro)
   h=m.norm(x)[torch.arange(len(seq),device='cuda'),[len(s)-1 for s in seq]]
   logits=torch.nn.functional.linear(torch.nn.functional.linear(h,m.up.weight.T),m.emb.weight).float()
   if step==0:
    ref=m.one(ids[:1],pro)[0][0,len(seq[0])-1]
    if int(ref.argmax())!=int(logits[0].argmax()):
     exact=m.one(ids,pro)[0][0,len(seq[0])-1]
     with torch.autocast('cuda',enabled=False):
      fp=m.one(ids[:1],pro)[0][0,len(seq[0])-1]
     def top(z):
      vals,idx=z.topk(3)
      return [(int(i),T.decode([int(i)],skip_special_tokens=False),float(v)) for i,v in zip(idx,vals)]
     audit=dict(mode=active,prompt=batch[0]['prompt'],size=len(batch),solo=top(ref),batch=top(logits[0]),full_batch=top(exact),solo_fp32=top(fp))
     print('batch check',audit,flush=True)
     with (out/'batch-check.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(audit)+'\n')
     assert int(exact.argmax())==int(logits[0].argmax()) and torch.isfinite(exact).all()
   for i,k in enumerate(logits.argmax(-1).tolist()):
    if i in done:continue
    if k in [2,7]:stops[i]=k;done.add(i);continue
    seq[i].append(k);gen[i].append(k)
   if len(done)==len(seq):break
 return [(T.decode(g,skip_special_tokens=False).strip(),i not in done,g,stops[i]) for i,g in enumerate(gen)]
from prepare_i import J,save,screen,unpack,path
from collections import Counter
import time,random
def controls(t):
 return t['prompt'].split(': ',1)[1].split('. Goal:')[0].split(', ')
@torch.inference_mode()
def constrained(tasks,pro):
 result=[]
 for off in range(0,len(tasks),8):
  batch=tasks[off:off+8]
  pairs=[(encode(t['prompt']),T.encode(label,add_special_tokens=False).ids+[7]) for t in batch for label in controls(t)]
  n=max(len(p)+len(y)-1 for p,y in pairs)
  ids=torch.tensor([(p+y)[:-1]+[0]*(n-len(p)-len(y)+1) for p,y in pairs],device='cuda')
  with torch.autocast('cuda'):
   x=m.up(m.emb(ids))
   for block in m.blocks:x,_=block(x,pro)
   hidden=m.norm(x)
   h=torch.cat([hidden[i,len(p)-1:len(p)+len(y)-1] for i,(p,y) in enumerate(pairs)])
   z=torch.nn.functional.linear(torch.nn.functional.linear(h,m.up.weight.T),m.emb.weight).float()
   y=torch.tensor([v for _,tokens in pairs for v in tokens],device='cuda')
   lp=z.log_softmax(-1).gather(1,y[:,None]).flatten()
   ll=torch.stack([x.sum() for x in lp.split([len(y) for _,y in pairs])]).view(-1,3)
   assert torch.isfinite(ll).all()
  for t,idx in zip(batch,ll.argmax(1).tolist()):result.append(controls(t)[idx])
 return result
def simulate(tasks,mode,field):
 # Each episode begins at the launcher, enters the correct app or fails,
 # and finishes only after a second valid action achieves the goal.
 trace=[]
 for i in range(0,len(tasks),2):
  state='launcher';steps=[]
  for j,t in enumerate(tasks[i:i+2]):
   label=t[mode][field].strip().casefold()
   options={s.casefold():s for s in t['options']}
   action=options.get(label)
   if action is None:next_state='rejected'
   elif action!=t['expected']:next_state='wrong_control'
   elif j==0:next_state=action
   else:next_state='success'
   steps.append(dict(state=state,submitted=label,accepted=action,next_state=next_state))
   state=next_state
   if state in ('rejected','wrong_control'):break
  trace.append(dict(episode=i//2+1,steps=steps,success=state=='success'))
 return trace
def acquisition():
 rows=J('irows.json');seen=J('i-order.json')
 rng=random.Random(803);items=[]
 for d in ['path','age','binary','equation','screen']:
  pool={unpack(rows[i][1]):T.decode(rows[i][2][:-2]) for i in seen if rows[i][0]==d}
  for q in rng.sample(sorted(pool),min(8,len(pool))):
   a=pool[q]
   items.append(dict(group='plan' if d=='path' else d,prompt=q,expected=a))
 return items
def main():
 global active
 result=dict(main=tests['main'],transfer=tests['transfer'],states=sum(tests['sim'],[]),acquisition=acquisition(),episodes={})
 for t in result['states']:t['group']='screen'
 assert all(controls(t)==t['options'] and t['expected'] in t['options'] for t in result['states'])
 blocks=[('main',0,16,48),('main',16,32,16),('main',32,40,32),('main',40,60,16),('main',60,80,16),('transfer',0,18,16),('transfer',18,36,16),('transfer',36,44,32),('states',0,16,16),('acquisition',0,8,32),('acquisition',8,24,16),('acquisition',24,40,16)]
 extra=['I570'] if (out/'step-570.pt').exists() else (['H300','I300'] if (out/'step-300.pt').exists() else [])
 for arm in list('EFGHI')+extra:
  folder=out.parent if arm=='E' else out.parent/('Experiment-'+arm)
  live('Evaluation','Verifying '+arm)
  p=folder/f'pixi-experiment-{arm}.pt'
  if arm in extra:
   p=out.parent/('Experiment-'+arm[0])/('step-'+arm[1:]+'.pt')
   expected='12dae9aaa1f0ddfc082de1c9ed80206a10071bbdd6061c905f0114cefe593323' if arm=='H300' else J(out/'snapshot-hashes.json')[p.name]
   assert digest(p)==expected
  else:assert digest(p)==J(folder/f'metrics-{arm}.json')['checkpoint_sha256']
  obj=torch.load(p,map_location='cpu',weights_only=True,mmap=True);m.load_state_dict(obj if arm in extra else obj['model'],strict=True);del obj
  print('verified',arm,flush=True)
  for pro in [False,True]:
   key=arm+(' Pro' if pro else ' Flash')
   active=key
   for j,(section,lo,hi,cap) in enumerate(blocks):
    live('Evaluation',f'{key} | {section} | block {j+1}/{len(blocks)}')
    batch=result[section][lo:hi]
    for t,(s,hit,ids,stop) in zip(batch,generate(batch,pro,cap)):
     t[key]=dict(answer=s,correct=score(t,s),hit_limit=hit,ids=ids,stop=stop)
    print(key,section,lo,sum(t[key]['correct'] for t in batch),flush=True)
   live('Evaluation',key+' | offline screen choices')
   screens=result['main'][16:32]+result['states']
   for t,v in zip(screens,constrained(screens,pro)):t[key].update(constrained=v,choice_correct=v==t['expected'])
   result['episodes'][key]={f:simulate(result['states'],key,f) for f in ['answer','constrained']}
   save(out/'answers-I.json',result)
 live('Reporting','Checking scores and training metrics')
if __name__=='__main__':main()
