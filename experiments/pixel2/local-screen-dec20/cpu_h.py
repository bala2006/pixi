import json,time,statistics,random
from pathlib import Path
def read(name):return json.loads(Path(name+'.json').read_bytes())
r=read('grows')
order=read('g-order')
def e(y):
 return [1./len(y)]*len(y)
def g(y):
 ws=[1.]*len(y)
 return [v/sum(ws) for v in ws]
def fast(y):
 ws=[1.]*len(y)
 n=sum(ws)
 return [v/n for v in ws]
for f in [e,g,fast]:
 ts=[]
 for rep in range(5):
  t=time.perf_counter()
  for i in order:f(r[i][2])
  ts.append(time.perf_counter()-t)
 print(f.__name__,statistics.median(ts))
