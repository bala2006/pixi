from gpu_ready import guard
from worker_ready import stable
from prepare_h import J
s=J('stable_replay.json')
assert not guard(s['preflight'])
assert stable(s['passes']) and not any(stable(s['passes'][:i]) for i in range(len(s['passes'])))
assert not stable([1,1.3,1]) and not stable([1,1]) and not stable([0,0,0])
for change in [dict(memory=0),dict(ac=0),dict(ram_gib=.5),dict(busy=True)]:
 if 'memory' in change:change={'memory.free':3300}
 if 'busy' in change:change={'clocks.sm':1500,'utilization.gpu':80,'power.draw':26}
 assert guard([x|change for x in s['preflight']])
a=J('empty_audit.json')
for mode,n in [('Flash',5),('Pro',4)]:
 assert sum(r['ids']==[707,7] for r in a['H '+mode])==n
 for tag in ['E','G']:assert all(r['ids'][0]==38685 for r in a[tag+' '+mode])
print('verified readiness thresholds and recorded token traces')
