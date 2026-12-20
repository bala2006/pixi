from prepare_i import *
import statistics
M=J(out/'metrics-I.json');order=J('i-order.json')
assert sha('irows.json')==M['train_sha256'] and sha('i-order.json')==M['order_sha256']
assert order[:6360]==J('h-schedule.json')[:len(order)]
G=J('g-order.json');E=J('e-order.json')
for z in [G,E]:assert z[:len(order)]==order[:len(z)]
less=J('h-lessons.json')
r=J('irows.json')
occ=collections.Counter(less[str(i)]['prompt'] for i in order if str(i) in less and less[str(i)]['domain'] in ['binary','equation','age'])
paths=collections.Counter(len(T.decode(r[i][2]).split(' > ')) for i in order if r[i][0]=='path')

exposures=dict(reasoning_occurrences=sum(occ.values()),distinct_reasoning=len(occ),reasoning_repeated=sum(x>=2 for x in occ.values()),path_lengths=paths,android=sum(M['mix'].get(d,0) for d in ['open_app','long_press','click','scroll','navigation','screen','path']))
def summary(xs):
 return dict(min=min(xs),median=statistics.median(xs),max=max(xs),n=len(xs))
tele=[json.loads(l) for l in (out/'telemetry.jsonl').read_bytes().splitlines()]
host=[json.loads(l) for l in (out/'host.jsonl').read_bytes().splitlines()]
s=J(out/'stages.json')
stat={k:summary([x[k] for x in stream]) for stream,keys in [(tele,['gpu','watts','mhz','celsius','MiB']),(host,['free_gib','cpu_pct'])] for k in keys}
stat.update(ac=sorted(set(v['ac'] for v in tele)),power=sorted(set(v['power'] for v in tele)),host_from=host[0]['step'])
parts=collections.defaultdict(list)
for a in s['timings']:
 for x in a['stages']:parts[x['stage']].append(x)
by={k:{n:summary([a[n] for a in group]) for n in ['host_ms','cuda_ms']} for k,group in parts.items()}
times={}
for arm in 'EFGHI':
 line=Path('train_'+arm.lower()+'.log').read_text(encoding='utf8')
 times[arm]={int(i):float(t) for i,t in re.findall('^'+arm+r' (\d+) \d+ \d+ ([.\d]+) ',line,re.M)}
common=sorted(set.intersection(*(set(v) for v in times.values())))
print('exposure',exposures,'common',common,'stats',stat,'snapshots',s['snapshots'])
save(out/'runtime-I.json',dict(exposures=exposures,hardware=stat,stages=by,elapsed=times,common=common,snapshots=s['snapshots']))

hashes={}
for p in out.glob('step-*.pt'):
 with p.open('rb') as f:hashes[p.name]=hashlib.file_digest(f,'sha256').hexdigest()
save(out/'snapshot-hashes.json',hashes)
