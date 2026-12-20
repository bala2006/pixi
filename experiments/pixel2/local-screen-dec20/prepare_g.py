from pathlib import Path
import json,random,hashlib,collections
from curriculum_e import build
from tokenizers import Tokenizer
def load(f):return json.loads(Path(f).read_bytes())
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
old=load('crows.json')
pool=load('frows.json')
assert sha('crows.json')==load('../outputs/metrics-E.json')['train_sha256']
assert sha('frows.json')==load('../outputs/Experiment-F/metrics-F.json')['train_sha256']
good=build(old)
assert pool[:6360]==[old[i] for i in good]
rng=random.Random(1207)
mapping=list(range(len(old)))
for i,j in enumerate(good):mapping[j]=i
for domain,choices in [('short',['relation','relation','extract']),('calc',['arithmetic','worked'])]:
 slots=[i for i in good if old[i][0]==domain]
 rng.shuffle(slots)
 for j,d in enumerate(choices):
  dest=slots[:len(slots)//2][j::len(choices)]
  set_used={mapping[i] for i in good}
  candidates=[i for i,r in enumerate(pool) if r[0]==d and i not in set_used]
  rng.shuffle(candidates)
  assert len(candidates)>=len(dest)
  for k,v in zip(dest,candidates):mapping[k]=v
assert len(set(mapping[i] for i in good))==6360
assert all(pool[mapping[i]]==old[i] for i in good if old[i][0] not in ('short','calc'))
print(collections.Counter(pool[mapping[i]][0] for i in good))
accepted=set(good)
Path('g-map.json').write_text(json.dumps(mapping))
Path('grows.json').write_text(json.dumps([pool[mapping[i]] if i in accepted else x for i,x in enumerate(old)]))

