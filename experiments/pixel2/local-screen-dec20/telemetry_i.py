import ctypes,subprocess,time,json,os
from pathlib import Path
def monitor():
 def cmd(args):return subprocess.check_output(args,creationflags=subprocess.CREATE_NO_WINDOW,text=True,timeout=6).strip()
 power=cmd(['powercfg','/getactivescheme']).split('(')[-1].strip(')')
 while True:
  try:
   s=json.loads(Path('live_i.json').read_bytes())
   if s['phase'] in ('Complete','Stopped'):break
   if s['phase']=='Training':
    vals=cmd(['nvidia-smi','--query-gpu=utilization.gpu,power.draw,clocks.sm,temperature.gpu,memory.used','--format=csv,noheader,nounits']).split(',')
    ac=ctypes.create_string_buffer(12);ctypes.windll.kernel32.GetSystemPowerStatus(ac)
    data=dict(zip(['gpu','watts','mhz','celsius','MiB'],[float(x) for x in vals]))
    data.update(time=time.time(),ac=ac.raw[0],power=power,step=int(s['note'].split()[0]))
    with open('../outputs/Experiment-I/telemetry.jsonl','a') as f:f.write(json.dumps(data)+'\n')
    Path('gpu_i.json').write_text(json.dumps(data))
  except Exception as e:Path('telemetry_i_error.log').write_text(str(e))
  time.sleep(3)
