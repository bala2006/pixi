import os,sys,time,json,shutil
from pathlib import Path
from datetime import datetime
os.chdir(Path(__file__).resolve().parent)
os.system("title Pixi - Experiment F - RTX 4050")
print("  PIXI    /    EXPERIMENT F    /    RTX 4050")
print("  Parent 12,544    |    Training budget 10:00    |    Local only\n")
last=None
while True:
 try:
  status=json.loads(Path("live_f.json").read_bytes())
 except (OSError,ValueError):
  time.sleep(.3);continue
 phase=status['phase']
 if phase!=last:
  if last:print()
  print('  '+phase)
  last=phase
 if phase in ('Complete','Stopped'):
  print('  '+status['note']);break
 width=max(10,min(shutil.get_terminal_size((80,24)).columns-2,110))
 if phase=='Training':
  elapsed=min(600,max(0,time.time()-status['start']))
  frac=elapsed/600;rem=int(600-elapsed+.99)
  title=f'{100*frac:5.1f}%  {rem//60:02}:{rem%60:02} left'
  n=max(5,min(28,width-59));k=int(n*frac)
  line=f'  [{("="*k).ljust(n,"-")}] {title}  '+status['note']
 else:line='  '+status['note']
 sys.stdout.write('\r'+line[:width].ljust(width));sys.stdout.flush()
 time.sleep(.35)
