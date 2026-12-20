from pathlib import Path
exec(Path('score_c.py').read_text().split('for arm in')[0])
import inspect,textwrap,types
import pixel2.model as mod
p=out/'pixi-experiment-C.pt'
assert digest(p)==json.loads((out/'metrics-C.json').read_bytes())['checkpoint_sha256']
m.load_state_dict(torch.load(p,map_location='cpu',weights_only=True)['model'])
old=json.loads((out/'fresh-test.json').read_bytes())
for i,t in enumerate(tests+old):t['set']='new' if i<80 else 'earlier'
both=tests+old
ref=json.loads((out/'answers-C.json').read_bytes())
for e,k in [(10,1),(15,2),(10,2),(15,1)]:
 ns=vars(mod).copy()
 src=textwrap.dedent(inspect.getsource(mod.Block.forward)).replace('e=EP if pro else EF',f'e={e}').replace('k=2 if pro else 1',f'k={k}')
 exec(src,ns)
 for b in m.blocks:b.forward=types.MethodType(ns['forward'],b)
 label=f'{e}x{k}'
 for items in [tests,old]:
  for lo,hi,limit in [(0,16,48),(16,32,16),(32,40,32),(40,60,16),(60,80,16)]:
   batch=items[lo:hi]
   for t,(s,cap) in zip(batch,generate(batch,True,limit)):
    t[label]=dict(answer=s,correct=score(t,s),hit_limit=cap)
  print(label,items[0]['set'],[i for i,t in enumerate(items) if t[label]['correct']],flush=True)
 if label in ['10x1','15x2']:
  mode='C Flash' if k==1 else 'C Pro'
  print('reproduced',sum(t[label]['answer']==r[mode]['answer'] for t,r in zip(tests,ref)),flush=True)
 (out/'routing-answers.json').write_text(json.dumps(both,indent=2))
