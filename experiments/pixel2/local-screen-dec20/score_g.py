from pathlib import Path
import sys,hashlib,json,re
from live_g import live
out=Path('../outputs/Experiment-G')
raw=(out/'test-G.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='bb6ec427f17cf429889fab47294a3d21b90f3b8cb0c3ebefe895050bb54aba0d'
tests=json.loads(raw)
norm=lambda s:' '.join(re.findall(r'\w+',s.casefold()))
sys.path.extend(['toklib','pixi/src'])
from tokenizers import Tokenizer
import torch
from pixel2.training.lab_candidates import LabModel
T=Tokenizer.from_file('cache/tok')
def encode(q):return T.encode('<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n',add_special_tokens=False).ids
def score(t,s):
 a=t['expected']
 if isinstance(a,dict):
  try:return json.loads(s)==a
  except ValueError:return False
 s=s.strip().strip(' .\n\t"\'‘’`')
 if t['group'] in ['instruction','code']:return s==a
 if t['group']=='plan':return [norm(z) for z in s.split('>')]==[norm(z) for z in a.split('>')]
 return norm(s)==norm(a)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
torch.set_num_threads(3)
torch.manual_seed(42)
m=LabModel(False,True).eval().cuda()
@torch.inference_mode()
def generate(batch,pro,limit):
 seq=[encode(t['prompt']) for t in batch];gen=[[] for t in batch];done=set()
 with torch.autocast('cuda'):
  for step in range(limit):
   n=max(map(len,seq))
   ids=torch.tensor([s+[0]*(n-len(s)) for s in seq],device='cuda')
   x=m.up(m.emb(ids))
   for block in m.blocks:x,_=block(x,pro)
   h=m.norm(x)[torch.arange(len(seq),device='cuda'),[len(s)-1 for s in seq]]
   logits=torch.nn.functional.linear(torch.nn.functional.linear(h,m.up.weight.T),m.emb.weight).float()
   if step==0:
    ref=m.one(ids[:1],pro)[0][0,len(seq[0])-1]
    assert int(ref.argmax())==int(logits[0].argmax())
   for i,k in enumerate(logits.argmax(-1).tolist()):
    if i in done:continue
    if k in [2,7]:done.add(i);continue
    seq[i].append(k);gen[i].append(k)
   if len(done)==len(seq):break
 return [(T.decode(g,skip_special_tokens=False).strip(),i not in done) for i,g in enumerate(gen)]
for arm in ['E','F','G']:
 folder=out.parent if arm=='E' else out.parent/('Experiment-'+arm)
 live('Evaluation',f'Verifying checkpoint {arm}')
 p=next(Path('parent').glob('*.pt')) if arm=='Parent' else folder/f'pixi-experiment-{arm}.pt'
 sha='dec7f817eb66c83ab0f4040c7a536858eca23873f02561fdad86840404832277' if arm=='Parent' else json.loads((folder/f'metrics-{arm}.json').read_bytes())['checkpoint_sha256']
 assert digest(p)==sha
 obj=torch.load(p,map_location='cpu',weights_only=arm!='Parent')
 m.load_state_dict(obj['model'],strict=True);del obj
 print(arm,'verified',flush=True)
 for pro in [True,False]:
  label=arm+(' Pro' if pro else ' Flash')
  for lo,hi,limit in [(0,16,48),(16,32,16),(32,40,32),(40,60,16),(60,80,16)]:
   live("Evaluation",f"{label} | question {lo+1} of 80 | greedy decoding")
   batch=tests[lo:hi]
   for t,(s,cap) in zip(batch,generate(batch,pro,limit)):
    t[label]=dict(answer=s,correct=score(t,s),hit_limit=cap)
   print(label,lo,sum(t[label]['correct'] for t in batch),flush=True)
  (out/'answers-G.json').write_text(json.dumps(tests,indent=2))
