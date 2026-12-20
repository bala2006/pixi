from pathlib import Path
import time,statistics,os,json,live_g
Path('timing_tmp').mkdir(exist_ok=True)
os.chdir(Path('timing_tmp').absolute())
times=[]
for _ in range(100):
 t=time.perf_counter();live_g.live('Probe','0 steps  0 tok/s  3.73 GiB',time.time());times.append(time.perf_counter()-t)
print(statistics.mean(times),max(times))
Path('../first_h.json').write_text(json.dumps(dict(writes=times),indent=2))
