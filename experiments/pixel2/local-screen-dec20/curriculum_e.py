from pathlib import Path
import json,re,random,collections,math
from tokenizers import Tokenizer
def build(rows):
 tok=Tokenizer.from_file('cache/tok')
 good=[];checks=collections.Counter();excluded=collections.Counter()
 for i,(d,p,y) in enumerate(rows):
  q=tok.decode(p).split('user\n',1)[1].rsplit('\nassistant',1)[0].strip()
  a=tok.decode(y).strip()
  assert a and q
  ok=True
  if d=='calc':
   x,z=map(int,re.findall(r'\d+',q)) if 'len(' not in q else (0,0)
   if 'len(' in q:expected=len(q.split('"')[1])
   elif ' * ' in q or 'boxes with' in q:expected=x*z
   elif ' - ' in q:expected=x-z
   else:expected=x+z
   ok=str(expected)==a
  elif d=='path':ok=a==' > '.join(q.split(': ',1)[1].split('. Return')[0].split(' / ')[::-1])
  elif d=='screen':ok=a in q.split(': ',1)[1].split('. Goal')[0].split(', ') and a.lower() in q.split('Goal:')[-1].lower()
  elif d in ['open_app','scroll','click','long_press']:
   obj=json.loads(a);ok=obj['action']==d
   if d in ('click','long_press'):ok=ok and obj['target_instruction']==q.split(': ',1)[1]
   elif d=='open_app':ok=ok and obj['app'].lower() in q.lower()
   else:ok=ok and obj['direction'].lower() in q.lower()
  elif d=='copy':
   if q.startswith('Write '):expected=q.split()[1].lower()
   elif q.startswith('Repeat'):expected=q.split()[3]
   elif q.startswith('What word'):expected=q.split('"')[1].split()[1]
   elif q.startswith('Reply'):expected=q.split()[-1][:-1]
   else:
    v=q.split(': ')[1][:-1]
    expected=v.split()[0] if 'first' in q else v.split()[-1] if 'last' in q else v.replace(' ','')
   ok=expected==a
  elif d=='short':
   expected='yes' if q.startswith('All ') else 'no' if q.startswith('No ') else q.split()[3].rstrip('.') if 'arrived after' in q else q.split()[2].rstrip('.') if 'brought' in q else q.split()[5].rstrip(',') if q.startswith('The answer') else q.split()[0]
   ok=expected==a
  else:good.append(i);continue
  if ok:checks[d]+=1;good.append(i)
  else:excluded[d]+=1
 print('checks',checks,'excluded',excluded,flush=True)
 return good
if __name__=='__main__':build(json.load(open('crows.json')))

def schedule(rows,good,seed):
 rng=random.Random(seed);groups=collections.defaultdict(list)
 for i in good:groups[rows[i][0]].append(i)
 # Weighted interleaving prioritizes weak skills early while retaining every accepted example.
 priority=dict(qa=1.4,calc=1.4,path=1.35,screen=1.3,code=1.2,copy=1.15,short=1.1)
 order=[]
 for k,g in groups.items():
  rng.shuffle(g)
  for j,i in enumerate(g):order.append(((j+rng.random())/(len(g)*priority.get(k,1)),i))
 indices=[i for _,i in sorted(order)]
 batches=[]
 for start in range(0,len(indices),96):
  window=sorted(indices[start:start+96],key=lambda i:len(rows[i][1])+len(rows[i][2]))
  chunks=[window[j:j+8] for j in range(0,len(window),8)]
  rng.shuffle(chunks);batches.extend(chunks)
 assert sorted(sum(batches,[]))==good
 return batches
