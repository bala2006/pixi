from prepare_i import *
import ast
s=Path('score_i.py').read_text()
defs=[n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name in ['simulate','controls','score']]
exec(compile(ast.Module(body=defs,type_ignores=[]),'score_i.py','exec'))
panel=J(out/'test-I.json')
for t in panel['main']+panel['transfer']:
 a=t['expected']
 assert score(t,json.dumps(a) if isinstance(a,dict) else a)
 assert not score(t,'')
assert not score(dict(expected='-4',group='math'),'4')
for name in ('perfect','invalid','wrong','last_invalid'):
 states=sum(panel['sim'],[])
 for i,t in enumerate(states):
  assert controls(t)==t['options'] and t['expected'] in t['options']
  ans=t['expected']
  if name=='invalid' or (name=='last_invalid' and i%2):ans='Launch unknown service'
  if name=='wrong':ans=next(x for x in t['options'] if x!=t['expected'])
  t['test']=dict(answer=ans)
 traces=simulate(states,'test','answer')
 assert all(x['success']==(name=='perfect') for x in traces)
 assert all(len(x['steps'])==(1 if name in ('invalid','wrong') else 2) for x in traces)
 print(name,sum(x['success'] for x in traces))
lessons={k:v for k,v in J('h-lessons.json').items() if int(k) in J(out/'slots.json')}
assert len(lessons)==600
for x in lessons.values():
 q=x['prompt'];a=x['answer']
 if x['domain']=='equation':
  l,op,r,eq,v=a.split();assert eq=='=' and int(v)==arithmetic(int(l),op,int(r))
 elif x['domain']=='age':
  facts=re.findall(r'(\w+) is older than (\w+)',q)
  assert len(facts)==2
  left,right=map(set,zip(*facts))
  assert {a}==(left-right if 'oldest' in q else right-left)
 elif x['domain']=='path':
  v=q.split(': ')[1].split('. ')[0].split(' / ')
  assert a.split(' > ')==(v if 'same order' in q else v[::-1])
 elif x['domain']=='binary':assert a==('no' if 'fail to' in q else 'yes')
 else:assert a in controls(dict(prompt=q))
print('validated 600 replacement targets and 124 task scores')
