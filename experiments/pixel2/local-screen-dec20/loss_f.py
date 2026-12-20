import torch
from torch.nn import functional as F
def loss_terms(z,y,w,u):
 lp=z.float().log_softmax(-1)
 ce=-lp.gather(1,y[:,None]).squeeze(1)
 k=u[:,:,0].long();v=u[:,:,1]
 q=lp.gather(1,k)
 tail=(1-v.sum(1)).clamp_min(0)
 soft=-(v*q).sum(1)-tail*(1-q.exp().sum(1)).clamp_min(1e-6).log()
 alpha=0.2*((k[:,0]==y)&(v[:,0]>=.5)).float()
 return (w*((1-alpha)*ce+alpha*soft)).sum()
class Replay:
 def __init__(self,n):
  self.n=n
  z=torch.zeros(n,65536,device='cuda',dtype=torch.float32,requires_grad=True)
  self.inputs=[z,torch.zeros(n,device='cuda',dtype=torch.long),torch.zeros(n,device='cuda'),torch.zeros(n,16,2,device='cuda')]
  def run():
   l=loss_terms(*self.inputs)
   return l,torch.autograd.grad(l,z)[0]
  stream=torch.cuda.Stream()
  stream.wait_stream(torch.cuda.current_stream())
  with torch.cuda.stream(stream):
   for _ in range(3):run()
  torch.cuda.current_stream().wait_stream(stream)
  self.g=torch.cuda.CUDAGraph()
  with torch.cuda.graph(self.g):self.outputs=run()
 def __call__(self,*xs):
  with torch.no_grad():
   for dst,src in zip(self.inputs,xs):dst[:len(src)].copy_(src)
   self.inputs[2][len(xs[2]):].zero_()
   self.g.replay()
   return self.outputs[0].clone(),self.outputs[1][:len(xs[0])].clone()
graphs={}
class KD(torch.autograd.Function):
 @staticmethod
 def forward(ctx,z,y,w,t):
  g=graphs[64 if len(z)<=64 else 128]
  l,grad=g(z,y,w,t)
  ctx.save_for_backward(grad)
  return l
 @staticmethod
 def backward(ctx,dy):
  return ctx.saved_tensors[0]*dy,None,None,None
def prepare():
 for n in (64,128):
  graphs[n]=Replay(n)
  for size in (n,n-17):
   z=torch.randn(size,65536,device='cuda',dtype=torch.float32,requires_grad=True)
   y=torch.randint(65536,(size,),device='cuda')
   w=torch.rand(size,device='cuda')/size
   t=torch.zeros(size,16,2,device='cuda')
   t[:,:,0]=(y[:,None]+torch.arange(16,device='cuda'))%65536
   t[:,0,1]=.7;t[::2,0,1]=.1
   l=loss_terms(z,y,w,t);a=torch.autograd.grad(l,z)[0]
   q=KD.apply(z.float(),y,w,t);b=torch.autograd.grad(q,z)[0]
   torch.testing.assert_close(l,q);torch.testing.assert_close(a,b)
 print('loss and gradient parity: 4 CUDA graph probes passed',flush=True)
def fused(h,y,w,u,emb,teacher):
 def part(x,y,w,t):
  z=F.linear(F.linear(x,u.T),emb)
  return KD.apply(z.float(),y,w,t)
 import torch.utils.checkpoint as cp
 return sum(cp.checkpoint(part,*args,use_reentrant=False,preserve_rng_state=False) if len(y)>256 else part(*args) for args in zip(h.split(128),y.split(128),w.split(128),teacher.split(128)))
if __name__=='__main__':prepare()

