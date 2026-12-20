from prepare_i import *
import ast
source=ast.parse(Path('score_i.py').read_text())
exec(compile(ast.Module(body=[x for x in source.body if isinstance(x,ast.FunctionDef) and x.name in ['score','simulate','controls']],type_ignores=[]),'score_i.py','exec'))
r=J(out/'answers-I.json');s=J(out/'scores-I.json')
total=0
for k,m in s['scores'].items():
 for section in ('main','transfer','states','acquisition'):
  for t in r[section]:
   x=t[k]
   assert T.decode(x['ids'],skip_special_tokens=False).strip()==x['answer'] and (x['stop'] is None)==x['hit_limit']
   assert score(t,x['answer'])==x['correct']
   if 'constrained' in x:assert x['constrained'] in controls(t) and (x['constrained']==t['expected'])==x['choice_correct']
   total+=1
 assert sum(t[k]['correct'] for t in r['main'])==m['total']
 for field in ('answer','constrained'):
  assert simulate(r['states'],k,field)==r['episodes'][k][field]
 print(k,'empty actions',sum(not t[k]['answer'] for t in r['main'][:16]))
assert total==180*len(s['scores']) and len(s['scores']) in (10,12,14)
print('verified',total,'raw answers and',16*len(s['scores']),'simulator episodes')
