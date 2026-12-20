from pathlib import Path
import time,torch,json,collections
from live_h import live
class Meter:
 def __init__(self):
  self.data=[];self.step=0;self.pending=[];self.snapshots=[];self.learning=[]
 def begin(self,step):
  self.step=step;self.on=step==1 or step%20==0
  if self.on:
   self.cpu=time.process_time();self.t=time.perf_counter();self.events=[];self.host=[]
   self.mark('start')
 def mark(self,label):
  if self.on:
   event=torch.cuda.Event(enable_timing=True);event.record()
   self.events.append(event);self.host.append((label,time.perf_counter()-self.t))
 def observe(self,ds,loss,model):
  if self.on:
   # Opposite modes share parameters. This proxy measures the accumulated head gradient.
   self.learning.append((self.step,ds,loss.detach(),model.norm.weight.grad.detach().float().norm()))
 def end(self,norm,scale):
  if self.on:
   self.mark('end')
   self.pending.append((self.step,self.host,self.events,time.process_time()-self.cpu,float(norm),float(scale)))
 def flush(self,root):
  torch.cuda.synchronize()
  for step,host,events,cpu,norm,scale in self.pending:
   self.data.append(dict(step=step,cpu=cpu,norm=norm,scale=scale,stages=[dict(stage=host[i][0],host_ms=1000*(host[i][1]-host[i-1][1]),cuda_ms=events[i-1].elapsed_time(events[i])) for i in range(1,len(host))]))
  records=[dict(step=i,domains=ds,loss=float(loss),accumulated_norm_grad=float(g)/next(a['scale'] for a in self.data if a['step']==i)) for i,ds,loss,g in self.learning]
  (root/'stages.json').write_text(json.dumps(dict(timings=self.data,learning=records,snapshots=self.snapshots),indent=2))
