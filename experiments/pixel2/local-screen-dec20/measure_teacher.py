from pathlib import Path
import json,torch,collections
p=Path('../outputs')
rows=json.loads((p/'teacher-answers.json').read_bytes())
names=['Teacher','D Flash','D Pro']
report={}
for group in ['all']+list(dict.fromkeys(r['group'] for r in rows)):
 a=[r for r in rows if group=='all' or r['group']==group]
 def good(k):return {i for i,r in enumerate(a) if r[k]['correct']}
 t=good('Teacher')
 report[group]={'n':len(a),'correct':{k:len(good(k)) for k in names},'both_correct':{k:len(good(k)&t) for k in names[1:]},'limits':{k:sum(r[k]['hit_limit'] for r in a) for k in names}}
 print(group,len(a),*[len(good(k)) for k in names],*[len(good(k)&t) for k in names[1:]],sum(r['Teacher']['hit_limit'] for r in a))
for k in names[1:]:
 print(k,[i for i,r in enumerate(rows) if r[k]['correct'] and r['Teacher']['correct']])
for i in [1,19,28,29,40,41,49,50,58,67,75]:
 print(i,*[r[:52] for r in [rows[i][k]['answer'] for k in names]])
_,_,cache=torch.load('teach_d.pt',map_location='cpu',weights_only=True)
mix=collections.defaultdict(lambda:[0,0,0,0])
for (d,pref,y),u in zip(json.loads(Path('crows.json').read_bytes())[:3144],cache):
 mask=(u[:,0,0].long()==torch.tensor(y))&(u[:,0,1]>=.5)
 x=mix[d];x[0]+=1;x[1]+=int(mask[0]);x[2]+=len(y);x[3]+=int(mask.sum())
print(dict(mix))
assert sum(i[3] for i in mix.values())==26766
(p/'teacher-scores.json').write_text(json.dumps(dict(scores=report,training_columns=['examples','eligible_first','tokens','eligible_tokens'],training=mix),indent=2))
