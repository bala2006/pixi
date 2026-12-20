import json,torch,collections,hashlib
from pathlib import Path
from tokenizers import Tokenizer
def J(n):return json.loads(Path(n+'.json').read_bytes())
v,h,c=torch.load('teach_f.pt',map_location='cpu',weights_only=True)
assert h==hashlib.sha256(Path('frows.json').read_bytes()).hexdigest()
t=Tokenizer.from_file('cache/tok')
r=J('grows');m=J('g-map')
totals=collections.defaultdict(collections.Counter)
for i in J('g-order'):
 d,p,y=r[i]
 if d not in ['path','navigation','worked','relation','extract','math','arithmetic']:continue
 z=c[m[i]][:,0]
 v=totals[d]
 v['rows']+=1
 v['first_prediction_'+str(int(z[0,0]))]+=1
 v['first_match']+=int(z[0,0]==y[0])
 v['first_confident']+=int(z[0,1]>=.5)
 v['first_eligible']+=int(z[0,0]==y[0] and z[0,1]>=.5)
 for j,k in enumerate(y):
  g='end' if j>=len(y)-2 else 'value' if any(ch.isalnum() for ch in t.decode([k])) else 'format'
  v[g]+=1
  v[g+'_kd']+=int(z[j,0]==k and z[j,1]>=.5)
summ={d:[(k,t.decode([int(k.split('_')[-1])],skip_special_tokens=False),n) for k,n in v.most_common() if k.startswith('first_prediction_')][:4] for d,v in totals.items()}
print(summ)
Path('first_tokens_h.json').write_text(json.dumps(summ,indent=2))
