from pathlib import Path
exec(Path('score_c.py').read_text().split('for arm in')[0])
import collections,random
r=random.Random(532)
cases=[]
def pair(kind,q1,q2,a,b):
 for q,y in [(q1,a),(q2,b)]:cases.append(dict(group=kind,prompt=q+'\nAnswer only, no explanation.',expected=y))
for i in range(16):
 a,b,c=r.sample('Kuno Evi Nilo Ivo Tavi Bela Mira Joji Sami Aru Axel Ugo Cora Beni Mylo Fran Yori Vela Juno Nico Petra'.split(),3)
 q=f'{a} finished ahead of {b}. {b} finished ahead of {c}. Who finished '
 pair('order',q+'first?',q+'last?',a,c)
 x,y=r.sample('Friday Sunday Wednesday Tuesday Monday Saturday Thursday'.split(),2)
 pair('reading',f'The {a} {i+1} show moved from {x} to {y}. What is the new day?',f'The {a} {i+1} show moved from {y} to {x}. What is the new day?',y,x)
 x,y=r.sample('amber silver purple yellow pink green orange red black white gold blue'.split(),2)
 q=f'The {c} {i+1} flag is {x} or {y}. It is not '
 pair('exclude',q+x+'. What color is it?',q+y+'. What color is it?',y,x)
 q=f'All {a}{i}s can sing. {b} is a {a}{i}. Can {b} sing? Yes or no.'
 pair('yesno',q,q.replace('All ','No '),'yes','no')
 choices=r.sample(['Block','Allow','Dismiss','Snooze','Copy','Paste','Stop','Start','Undo','Redo','Open','Close','Share','Mute','Unmute','Delete'],3)
 q=f'Android screen {i+1} buttons: '+', '.join(choices)+'. Which button should I tap to '
 pair('screen',q+choices[0].lower()+' this item?',q+choices[1].lower()+' this item?',*choices[:2])
assert len({norm(c['prompt']) for c in cases})==160
m.load_state_dict(torch.load(out/'pixi-experiment-C.pt',map_location='cpu',weights_only=True)['model'])
for pro in [False,True]:
 label='Pro' if pro else 'Flash'
 for i in range(0,len(cases),20):
  batch=cases[i:i+20]
  for c,(s,cap) in zip(batch,generate(batch,pro,12)):
   c[label]=dict(answer=s,correct=score(c,s))
 for g in sorted(set(t['group'] for t in cases)):
  a=[t[label] for t in cases if t['group']==g]
  print(label,g,sum(t['correct'] for t in a),sum(x['correct'] and y['correct'] for x,y in zip(a[::2],a[1::2])),sum(x['answer']==y['answer'] for x,y in zip(a[::2],a[1::2])),flush=True)
 (out/'paired-probes.json').write_text(json.dumps(cases,indent=2))

