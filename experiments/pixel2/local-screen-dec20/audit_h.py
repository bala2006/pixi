from pathlib import Path
from collections import Counter
import json,statistics,random
from tokenizers import Tokenizer
def J(name):return json.loads(Path(name).read_bytes())
E=J('crows.json');G=J('grows.json');order=J('g-order.json')
assert order==J('e-order.json')[:len(order)]
T=Tokenizer.from_file('cache/tok')
labels=set()
for i in order:
 d,p,y=G[i]
 assert y[-2:]==[7,708]
 if d=='path':labels.update(T.decode(y).strip().split(' > '))
panel=J('../outputs/Experiment-G/answers-G.json')
labs=[l for t in panel[32:40] for l in t['expected'].split(' > ')]
print('labels',len(labels),sum(x in labels for x in labs),len(labs))
for mode in ['E Flash','E Pro','F Flash','F Pro','G Flash','G Pro']:
 plans=panel[32:40]
 print(mode,'path cap',sum(t[mode]['hit_limit'] for t in plans),'correct lengths',sum(len(t[mode]['answer'].split('>'))==len(t['expected'].split('>')) for t in plans),'invalid control',sum(t[mode]['answer'].strip().lower() not in t['prompt'].split(': ')[1].split('. Goal')[0].lower().split(', ') for t in panel[16:32]),'correct logic IDs',[i+1 for i,t in enumerate(panel) if t['group']=='logic' and t[mode]['correct']])
for end in [2400,5600,6176]:
 indices=order[:end]
 print('prefix',end,[(sum(len(pool[i][2]) for i in indices),sum(len(pool[i][1])+len(pool[i][2])-1 for i in indices)) for pool in [E,G]])
for d in ['relation','worked','arithmetic','extract','short','math','navigation','path']:
 pool=[G[i] for i in order if G[i][0]==d]
 print(d,len(pool),'median content length',statistics.median(len(y)-2 for _,p,y in pool),'unique targets',len({tuple(y) for _,p,y in pool}))
if Path('replay_h.json').exists() and 'rows' in J('replay_h.json'):
 data=J('replay_h.json');r=data['rows']
 pairs=[]
 for j in range(0,len(r),4):
  group=r[j:j+4];i=group[0][1]
  assert len(set(x[1] for x in group))==1
  same=all(E[k]==G[k] for k in order[i*8:i*8+8])
  e,g=[statistics.mean(x[2] for x in group if x[0]==a) for a in 'EG']
  pairs.append((same,e,g))
 for same in [True,False,None]:
  p=[(e,g) for s,e,g in pairs if s==same or same is None]
  if not p:continue
  print('unchanged',same,len(p),'time ratio',sum(g for e,g in p)/sum(e for e,g in p),'median ratio',statistics.median(g/e for e,g in p),'G slower',sum(g>e for e,g in p))
 rng=random.Random(17)
 def ratio(sample):return sum(g for s,e,g in sample)/sum(e for s,e,g in sample)
 boot=sorted(ratio(rng.choices(pairs,k=len(pairs))) for _ in range(5000))
 print('paired bootstrap time ratio',boot[125],boot[4874])
 print('writes mean and max',statistics.mean(data['writes']),max(data['writes']))
if Path('probes_h.json').exists():
 a=J('probes_h.json')
 for mode in ['Flash','Pro']:
  for label in ['path_seen','path_reworded','path_new_labels','age_seen','age_flip','calc_seen','worked_seen','extract_seen','paired']:
   items=[t for t in a['probes'] if t['kind']==label]
   print(mode,label,len(items),sum(t[mode]['correct'] for t in items),sum(t[mode]['cap'] for t in items),sum(t[mode]['answer'].split(' > ')[0].strip()==t['expected'].split(' > ')[0] for t in items),sum(t[mode]['answer'].count('>')==t['expected'].count('>') for t in items))
  items=[t for t in a['probes'] if t['kind']=='paired']
  print('paired both correct',sum(x[mode]['correct'] and y[mode]['correct'] for x,y in zip(items[::2],items[1::2])))
 for d,v in a['eligibility'].items():print(d,round(100*v['eligible_first']/v['count'],2),round(100*v['eligible_content']/v['content'],2))
