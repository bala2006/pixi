import collections,json,hashlib,sys
from pathlib import Path
from tokenizers import Tokenizer
T=Tokenizer.from_file('cache/tok')
def H(b):return hashlib.sha256(b).hexdigest()
def enc(s):return T.encode(s,add_special_tokens=False).ids
both=[];seen=set();groups=set();report={}
for split in ['train','dev']:
 blob=Path('data/'+split+'.jsonl').read_bytes()
 rows=list(map(json.loads,blob.splitlines()));tokens=[];dist=collections.Counter();src=collections.Counter();lengths=[]
 for r in rows:
  d=r['domain'];q=r['prompt'];a=r['answer']
  if split=='train':groups.add(r['group'])
  else:assert r['group'] not in groups
  key=' '.join(q.lower().split())
  assert key not in seen and q.strip() and a.strip()
  seen.add(key)
  if d=='actions':
   obj=json.loads(a);assert obj['action'] in ['click','scroll','open_app','navigate_home','navigate_back','long_press']
  p=enc('<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n');y=enc(a+'<|im_end|>\n')
  assert len(p+y)<=257 and max(p+y)<65536 and p[0]==6 and 7 in y
  tokens.append([d,p,y]);dist[d]+=1;src[r['source']]+=1;lengths.append(len(p+y)-1)
 assert len(rows)==(50000 if split=='train' else 550) and len(dist)==11
 report[split]=dict(sha256=H(blob),rows=len(rows),domains=dist,sources=src,max_input=max(lengths),mean_input=sum(lengths)/len(rows))
 both.append(tokens)
Path('tokens.json').write_text(json.dumps(both,separators=(',',':')))
report['tokens_sha256']=H(Path('tokens.json').read_bytes())
report['source_hashes']={p.name:H(p.read_bytes()) for p in Path('cache').iterdir() if p.is_file()}
Path('data/validation.json').write_text(json.dumps(report,indent=2))
print(report['train'],report['dev'],report['tokens_sha256'],flush=True)
