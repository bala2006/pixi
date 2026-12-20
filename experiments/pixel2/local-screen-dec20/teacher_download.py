from pathlib import Path
import urllib.request as u,time,hashlib,concurrent.futures as cf
D=Path('teacher');D.mkdir(exist_ok=True)
base='https://huggingface.co/LiquidAI/LFM2.5-350M/resolve/9921cd4d82c0e3986887aa4b376f9446729ef8a3/'
for f in ['config.json','LICENSE','tokenizer.json']:
 (D/f).write_bytes(u.urlopen(base+f,timeout=80).read())
assert (D/'tokenizer.json').read_bytes()==Path('cache/tok').read_bytes()
n=708984464
def piece(i):
 a=i*8388608;b=min(n,a+8388608)-1;p=D/str(i)
 for _ in range(25):
  pos=a+(p.stat().st_size if p.exists() else 0)
  if pos==b+1:return
  try:
   with u.urlopen(u.Request(base+'model.safetensors',headers={'Range':f'bytes={pos}-{b}'}),timeout=60) as r:
    assert r.status==206 and r.headers['Content-Range'].startswith(f'bytes {pos}-')
    with p.open('ab') as f:
     while chunk:=r.read(65536):f.write(chunk)
  except Exception as ex:print(type(ex).__name__,flush=True);time.sleep(2)
 raise RuntimeError(i)
with cf.ThreadPoolExecutor(6) as pool:list(pool.map(piece,range(85)))
with (D/'model.safetensors').open('wb') as f:
 for i in range(85):f.write((D/str(i)).read_bytes())
assert hashlib.sha256((D/'model.safetensors').read_bytes()).hexdigest()=='1c9c77a4471a7f590f85240f74ed1fc26df7fbde88c3006724e2f93ca993ea4e'
print('verified')
