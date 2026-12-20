import os,sys,subprocess,time,json,hashlib,tempfile
from pathlib import Path
os.chdir(tempfile.mkdtemp(prefix='pixi-screen-'))
import torch
assert torch.cuda.device_count()==2
print('GPU', [torch.cuda.get_device_name(i) for i in range(2)],flush=True)
rev='150d15c89d711e5bf42d3fdd6bafedafd23f85dc'
subprocess.run(['git','init','-q','source'],check=True)
subprocess.run(['git','-C','source','fetch','--depth=1','https://github.com/bala2006/pixi.git',rev],check=True,timeout=120)
subprocess.run(['git','-C','source','checkout','--detach',rev],check=True)
src=str(Path('source/src').resolve())
sys.path.insert(0,src)
from pixel2.research.flat_release import verify
from pixel2.persistent_checkpoint import load_latest
sha='dec7f817eb66c83ab0f4040c7a536858eca23873f02561fdad86840404832277'
path=next(p for p in Path('/kaggle/input').rglob('release-manifest.json') if json.loads(p.read_bytes()).get('checkpoint_sha256')==sha)
meta=json.loads(path.read_bytes())
assert meta['sequence']==5 and meta['evidence_archive']['sha256']=='a7d0601e3f9ed40a55d798121e0c93d90f4fbe6040798d94cdbeea01b465edb3'
verify(path.parent,meta,'parent')
st,e=load_latest('parent')
assert e['sha256']==sha and st['step']==12544
torch.save(st['model'],'base.pt')
del st
print('Verified parent',sha,flush=True)
for file,body in scripts.items():
 Path(file).write_text(body,encoding='utf8')
subprocess.run([sys.executable,'prepare.py'],timeout=750,check=True)
subprocess.run([sys.executable,'check.py'],timeout=240,check=True)
report=json.loads(Path('data/validation.json').read_bytes())
assert report==expected,(report,expected)
Path('/kaggle/working/validation.json').write_text(json.dumps(report,indent=2))
print('50k verified; starting workers',flush=True)
workers=[]
try:
 for i,arm in enumerate('AB'):
  env=dict(os.environ,CUDA_VISIBLE_DEVICES=str(i),PYTHONPATH=src,OMP_NUM_THREADS='2')
  workers.append(subprocess.Popen([sys.executable,'-u','worker.py',arm,sha,report['train']['sha256']],env=env))
 deadline=time.monotonic()+300
 while not all(Path('ready'+k).exists() for k in 'AB'):
  assert all(w.poll() is None for w in workers) and time.monotonic()<deadline
  time.sleep(.25)
 Path('go').touch()
 results=[w.wait(timeout=940) for w in workers]
 assert results==[0,0],results
 print('Both independent checkpoints verified',flush=True)
finally:
 for w in workers:
  if w.poll() is None:w.terminate()
