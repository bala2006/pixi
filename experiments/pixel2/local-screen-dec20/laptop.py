import os,sys,json,hashlib,time,subprocess
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,str(Path('pixi/src').resolve()))
import torch
from pixel2.research.flat_release import verify
from pixel2.persistent_checkpoint import load_latest
from pixel2.training.lab_candidates import LabModel
def digest(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
sha='dec7f817eb66c83ab0f4040c7a536858eca23873f02561fdad86840404832277'
v=json.loads(Path('data/validation.json').read_bytes())
for name in ('train','dev'):assert digest('data/'+name+'.jsonl')==v[name]['sha256']
assert digest('tokens.json')==v['tokens_sha256']
print('Data verified',torch.__version__,torch.cuda.get_device_name(0),torch.cuda.mem_get_info(),flush=True)
assert torch.cuda.device_count()==1
if not Path('parent').exists():
 meta=json.loads(Path('remote/release-manifest.json').read_bytes())
 assert meta['sequence']==5 and meta['checkpoint_sha256']==sha and meta['evidence_archive']['sha256']=='a7d0601e3f9ed40a55d798121e0c93d90f4fbe6040798d94cdbeea01b465edb3'
 verify('remote',meta,'parent')
st,e=load_latest('parent')
assert e['sha256']==sha and st['step']==12544
m=LabModel(False,True)
m.load_state_dict(st['model'],strict=True)
torch.save(st['model'],'base.pt')
del m,st
print('Parent passed',sha,flush=True)
dest=Path('../outputs').resolve()
script=Path('worker.py').read_text().replace("Path('/kaggle/working')","Path('../outputs')").replace("while not Path('go').exists():time.sleep(.1)","print('starting timed run',flush=True)").replace("Path('ready'+arm).touch()","").replace('time.monotonic()-start<599','time.monotonic()-start<600')
script=script.replace('for domain in sorted','for domain in sorted').replace('range(0,len(rows),8)','range(0,len(rows),4)').replace('b=rows[i:i+8]','b=rows[i:i+4]')
script=script.replace("ids,kw=pack(b,arm=='B')",'''opt.zero_grad(set_to_none=True)
 denom=sum(2 if arm=='B' and r[0]=='reasoning' else 1 for r in b)
 batch_tokens=0
 for j in range(0,len(b),4):
  micro=b[j:j+4]
  ids,kw=pack(micro,arm=='B')
  batch_tokens+=len(kw['targets'])
  portion=sum(2 if arm=='B' and r[0]=='reasoning' else 1 for r in micro)/denom
  with torch.autocast('cuda'):loss=m(ids,batch=kw,mode='masked')*portion
  assert math.isfinite(float(loss))
  sc.scale(loss).backward()
 old_unused=None''').replace(""" opt.zero_grad(set_to_none=True)
 with torch.autocast('cuda'):loss=m(ids,batch=kw,mode='masked')
 assert math.isfinite(float(loss))
 sc.scale(loss).backward();sc.unscale_(opt)"""," sc.unscale_(opt)").replace("ntok+=len(kw['targets'])","ntok+=batch_tokens").replace(' old_unused=None','')
assert script.count('backward()')==1 and 'sc.unscale_(opt)' in script
Path('laptop_worker.py').write_text(script)
env=dict(os.environ,PYTHONPATH=sys.path[0],CUDA_VISIBLE_DEVICES='0',OMP_NUM_THREADS='2')
for arm in 'AB':
 if (dest/f'metrics-{arm}.json').exists():continue
 subprocess.run([sys.executable,'-u','laptop_worker.py',arm,sha,v['train']['sha256']],env=env,check=True)
