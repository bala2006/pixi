import json,time,os
from pathlib import Path
def live(phase,note,start=0):
 s=json.dumps(dict(phase=phase,note=note,start=start))
 Path('live_i.tmp').write_text(s)
 for i in range(10):
  try:os.replace('live_i.tmp','live_i.json');break
  except PermissionError:time.sleep(.02)
