import json,time,ctypes
from pathlib import Path
out=Path('../outputs/Experiment-H')
def read():
 s=json.loads(Path('live_h.json').read_bytes())
 if s['phase']!='Training':return None
 buf=(ctypes.c_ulonglong*8)();buf[0]=64
 assert ctypes.windll.kernel32.GlobalMemoryStatusEx(buf)
 idle,kernel,user=[ctypes.c_ulonglong() for i in range(3)]
 assert ctypes.windll.kernel32.GetSystemTimes(*map(ctypes.byref,[idle,kernel,user]))
 return dict(step=int(s['note'].split()[0]),time=time.time(),free_gib=buf[2]/2**30,idle=idle.value,total=kernel.value+user.value)
last=read()
while last:
 time.sleep(5);a=read()
 if not a:break
 a['cpu_pct']=100*(1-(a['idle']-last['idle'])/(a['total']-last['total']))
 with (out/'host.jsonl').open('a') as f:f.write(json.dumps(a)+'\n')
 last=a
