from pathlib import Path
exec(Path('score_g.py').read_text().split("for arm in ['E','F','G']:")[0])
import random,collections
rng=random.Random(101)
rows=json.loads(Path('grows.json').read_bytes())
order=json.loads(Path('g-order.json').read_bytes())
mapping=json.loads(Path('g-map.json').read_bytes())
v,h,cache=torch.load('teach_f.pt',map_location='cpu',weights_only=True)
assert h==digest(Path('frows.json'))
groups=collections.defaultdict(list)
stats={}
for i in order:
 d,p,y=rows[i]
 if d not in ['path','relation','arithmetic','worked','short','extract','calc','navigation','math','screen']:continue
 u=cache[mapping[i]][:,0]
 ok=(u[:,0].long()==torch.tensor(y))&(u[:,1]>=.5)
 q=T.decode(p,skip_special_tokens=False).split('user\n',1)[1].split('<|im_end|>')[0]
 a=T.decode(y,skip_special_tokens=False).split('<|im_end|>')[0]
 assert p==encode(q)
 groups[d].append((q,a,int(ok[0]),int(ok[:-2].sum()),len(y)-2))
for d,data in groups.items():
 stats[d]=dict(count=len(data),eligible_first=sum(r[2] for r in data),eligible_content=sum(r[3] for r in data),content=sum(r[4] for r in data))
print(stats,flush=True)
checks=[]
def add(kind,q,a):
 checks.append(dict(kind=kind,prompt=q,expected=a,group='plan' if 'path' in kind else 'logic'))
labels=set()
for q,a,*_ in groups['path']:labels.update(a.split(' > '))
for q,a,*_ in rng.sample(groups['path'],32):
 add('path_seen',q,a)
 add('path_reworded',q.replace('Android path in reverse','Android navigation list in reverse order').replace('Return labels in forward order with > separators.','Output the forward path separated by >.'),a)
for t in tests[32:40]:
 q=t['prompt'].replace('Android navigation list in reverse order','Android path in reverse').replace('Output the forward path separated by >.','Return labels in forward order with > separators.')
 add('path_new_labels',q,t['expected'])
print('label overlap',sum(l in labels for t in tests[32:40] for l in t['expected'].split(' > ')),sum(len(t['expected'].split(' > ')) for t in tests[32:40]),flush=True)
for q,a,*_ in rng.sample([r for r in groups['relation'] if 'older than' in r[0]],24):
 add('age_seen',q,a)
 add('age_flip',q.replace('youngest','oldest'),q.split()[0])
for q,a,*_ in rng.sample(groups['arithmetic'],24):add('calc_seen',q,a)
for q,a,*_ in rng.sample(groups['worked'],24):add('worked_seen',q,a)
for q,a,*_ in rng.sample(groups['extract'],24):add('extract_seen',q,a)
for name in ['Aki','Ren','Ula','Mira','Nia','Kian','Luca','Yen','Ona','Leo','Bela','Anu']:
 for side in [True,False]:
  add('paired',f'All zibs sing. {name} is a zib. Does {name} '+('sing' if side else 'fail to sing')+'? Yes or no.\nAnswer only, no explanation.', 'yes' if side else 'no')
p=out/'pixi-experiment-G.pt'
assert digest(p)==json.loads((out/'metrics-G.json').read_bytes())['checkpoint_sha256']
m.load_state_dict(torch.load(p,map_location='cpu',weights_only=True)['model'],strict=True)
for pro in (False,True):
 mode='Pro' if pro else 'Flash'
 for i in range(0,len(checks),16):
  batch=checks[i:i+16]
  for t,(s,cap) in zip(batch,generate(batch,pro,32)):
   t[mode]=dict(answer=s,correct=score(t,s),cap=cap)
 for kind in dict.fromkeys(t['kind'] for t in checks):
  a=[t for t in checks if t['kind']==kind]
  print(mode,kind,len(a),sum(t[mode]['correct'] for t in a),sum(t[mode]['cap'] for t in a),flush=True)
 Path('probes_h.json').write_text(json.dumps(dict(eligibility=stats,probes=checks),indent=2))
