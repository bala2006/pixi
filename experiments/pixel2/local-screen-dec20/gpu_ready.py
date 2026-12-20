from pathlib import Path
import json,ctypes,subprocess,time,statistics,threading
def sample():
 fields='memory.free,memory.used,utilization.gpu,clocks.sm,power.draw,temperature.gpu'
 a=subprocess.check_output(['nvidia-smi','--query-gpu='+fields,'--format=csv,noheader,nounits'],text=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 out=dict(zip(fields.split(','),map(float,a.strip().split(','))))
 if hasattr(ctypes,'windll'):
  ac=ctypes.create_string_buffer(12);assert ctypes.windll.kernel32.GetSystemPowerStatus(ac)
  b=(ctypes.c_ulonglong*8)();b[0]=64
  assert ctypes.windll.kernel32.GlobalMemoryStatusEx(b)
  out.update(ac=ac.raw[0],ram_gib=b[2]/2**30)
 return dict(out,wall=time.time())
def guard(samples):
 reasons=[]
 if min(x['memory.free'] for x in samples)<4608:reasons.append('Less than 4.5 GiB free VRAM')
 if statistics.median(x['utilization.gpu'] for x in samples)>15 and not all(x['clocks.sm']<=300 and x['power.draw']<4 for x in samples):reasons.append('GPU is already busy')
 if any(x.get('ac',1)==0 for x in samples):reasons.append('Battery power')
 if min(x.get('ram_gib',16) for x in samples)<3:reasons.append('Less than 3 GiB available RAM')
 return reasons
def preflight():
 samples=[]
 for i in range(5):
  samples.append(sample())
  if i<4:time.sleep(1)
 print('preflight',samples[-1],guard(samples),flush=True)
 return samples
if __name__=='__main__':
 samples=preflight()
 if guard(samples):raise SystemExit(2)
