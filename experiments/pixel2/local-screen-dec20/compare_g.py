import hashlib,json,zipfile,statistics,collections
from pathlib import Path
def J(f):return json.loads(Path(f).read_bytes())
out=Path('../outputs');dest=out/'Experiment-G'
summary={}
for arm,folder,source in [('E',out,'crows'),('F',out/'Experiment-F','frows'),('G',dest,'grows')]:
 m=J(folder/f'metrics-{arm}.json')
 pool=J(source+'.json');order=J(arm.lower()+'-order.json')
 assert hashlib.sha256(Path(source+'.json').read_bytes()).hexdigest()==m['train_sha256']
 assert hashlib.sha256(Path(arm.lower()+'-order.json').read_bytes()).hexdigest()==m['order_sha256']
 assert len(set(order))==m['unique'] and m['examples']==len(order)
 assert sum(len(pool[i][2]) for i in order)==m['supervised_tokens']
 assert sum(len(pool[i][1])+len(pool[i][2])-1 for i in order)==m['actual']
 assert m['step']==12544+m['updates']
 summary[arm]=dict(checkpoint=m['step'],seconds=m['seconds'],updates=m['updates'],examples=len(order),unique=m['unique'],tokens=m['supervised_tokens'],tokens_per_second=m['supervised_tokens']/m['seconds'],examples_per_second=len(order)/m['seconds'],seconds_per_update=m['seconds']/m['updates'],answer_tokens_per_example=m['supervised_tokens']/len(order),allocated_GiB=m['peak_bytes']/2**30,reserved_GiB=m['reserved']/2**30,padding_pct=100*m['padding_fraction'],oom=m['oom_retries'],skips=m['skips'],first_teacher_pct=100*m['first_kd']/len(order))
assert J(out/'metrics-E.json')['parent_sha256']==J(dest/'metrics-G.json')['parent_sha256']
(dest/'throughput-G.json').write_text(json.dumps(summary,indent=2))
print(summary)
answers=J(dest/'answers-G.json')
scores=J(dest/'scores-G.json')
assert len(answers)==80 and all(len(r)==9 for r in answers)
for a in 'EFG':
 for mode in [' Flash',' Pro']:
  key=a+mode
  assert sum(r[key]['correct'] for r in answers)==scores['scores'][key]['total']
assert (dest/'comparison-G.html').read_text(encoding='utf8').count('data-vals=')==160
e=J('e-order.json')
g=J('g-order.json')
n=min(len(e),len(g))
assert e[:n]==g[:n]
old,new=J('crows.json'),J('grows.json')
assert len(old)==len(new)==6400
assert sum(x!=y for x,y in zip(old,new))==600
assert all(x==y or (x[0] in ('calc','short') and y[0] in ('relation','worked','arithmetic','extract')) for x,y in zip(old,new))
assert len({tuple(new[i][1]) for i in set(g)})==len(set(g))
for arm in 'EF':
 for mode in [' Flash',' Pro']:
  print(arm,mode,collections.Counter((r[arm+mode]['correct'],r['G'+mode]['correct']) for r in answers))
print('verified',n,'shared positions and 600 replacements')
