from pathlib import Path
import json,collections
def load(f):return json.loads(Path(f+'.json').read_bytes())
e,g=load('crows'),load('grows')
order=load('e-order')
def describe(pool,order):
 total=pad=0
 counts=collections.Counter()
 for j in range(0,len(order),8):
  lens=[len(pool[i][1])+len(pool[i][2])-1 for i in order[j:j+8]]
  n=max(lens)
  size=next(k for k in (8,4,2,1) if n*k<=384 or k==1)
  total+=sum(lens)
  counts[size]+=8//size
  for k in range(0,8,size):pad+=size*max(lens[k:k+size])
 return dict(tokens=total,padded=pad,pad_pct=round(100*(1-total/pad),3),microbatches=sum(counts.values()),by_size=dict(counts))
def compare(shared):
 result={k:describe(pool,order[:shared]) for k,pool in [('E',e),('G',g)]}
 result['positions']=shared
 return result
if __name__=='__main__':
 if Path('g-order.json').exists():
  seq=load('g-order')
  n=min(len(seq),len(order))
  assert seq[:n]==order[:n]
  assert describe(g,seq)['padded']==json.loads(Path('../outputs/Experiment-G/metrics-G.json').read_bytes())['padded_total']
  result=[compare(x) for x in range(800,n,800)]+[compare(n)]
  Path('../outputs/Experiment-G/prefix.json').write_text(json.dumps(result,indent=2))
  print(result[-1])
 else:print(compare(4000))
