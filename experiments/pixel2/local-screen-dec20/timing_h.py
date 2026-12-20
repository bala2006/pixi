from pathlib import Path
import json,statistics,datetime,collections
r=json.loads(Path('replay_h.json').read_bytes())['rows']
t=[[float(v) for v in l.split(',')[1:]] for l in Path('telemetry_h.csv').read_text().splitlines()]
for name,arr in [('utilization',[x[0] for x in t]),('clock',[x[2] for x in t]),('temperature',[x[3] for x in t]),('cpu fraction',[x[5]/x[2] for x in r])]:
 print(name,len(arr), min(arr),statistics.median(arr),max(arr))
for arm in 'EG':
 a=[v for v in r if v[0]==arm]
 print(arm,'totals',*[sum(x[i] for x in a) for i in [2,5,6]],'wall median',statistics.median(x[2] for x in a))
ratios=[]
for i in range(0,len(r),4):
 for arm in 'EG':
  a,b=[x[2] for x in r[i:i+4] if x[0]==arm]
  ratios.append(max(a,b)/min(a,b))
print('identical batch repeat ratio median,max,count>=1.5',statistics.median(ratios),max(ratios),sum(x>=1.5 for x in ratios))
