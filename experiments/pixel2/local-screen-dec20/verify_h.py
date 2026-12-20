from prepare_h import *
import ast
source=ast.parse(Path('score_h.py').read_text())
exec(compile(ast.Module(body=[x for x in source.body if isinstance(x,ast.FunctionDef) and x.name in ['score','simulate','controls']],type_ignores=[]),'score_h.py','exec'))
r=J(out/'answers-H.json');s=J(out/'scores-H.json')
total=0
for k,m in s['scores'].items():
 for section in ('main','transfer','states','acquisition'):
  for t in r[section]:
   x=t[k]
   assert score(t,x['answer'])==x['correct']
   if 'constrained' in x:assert x['constrained'] in controls(t) and (x['constrained']==t['expected'])==x['choice_correct']
   total+=1
 assert sum(t[k]['correct'] for t in r['main'])==m['total']
 for field in ('answer','constrained'):
  assert simulate(r['states'],k,field)==r['episodes'][k][field]
 for t in r['transfer']:
  if t['group']=='equation':assert not t[k]['answer'].strip().endswith('= '+t['expected'].split('= ')[1]),(k,t)
 print(k,'empty actions',sum(not t[k]['answer'] for t in r['main'][:16]))
assert total==1440 and not s['accepted']
print('verified',total,'raw answers and 128 simulator episodes')
