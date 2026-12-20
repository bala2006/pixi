import torch,types,inspect,textwrap
from torch import nn
import pixel2.model as pm
from torch.nn import functional as F
def dispatch(self,flat,idx,vals,e,k):
 n,d=flat.shape
 cap=n
 keys=idx.flatten()
 order=keys.argsort(stable=True)
 sorted_keys=keys.index_select(0,order)
 seq=torch.arange(len(order),device=keys.device)
 starts=torch.searchsorted(sorted_keys,torch.arange(e,device=keys.device))
 slots=seq-starts.index_select(0,sorted_keys)

 dest=sorted_keys*cap+slots
 grid=dest.new_zeros(e*cap).scatter_(0,dest,order//k)
 x=flat.index_select(0,grid).view(e,cap,d)
 g,u=torch.bmm(x,self.gu[:e].transpose(1,2)).chunk(2,dim=-1)
 z=torch.bmm(F.silu(g)*u,self.proj[:e].transpose(1,2))
 inv=torch.empty_like(dest).scatter_(0,order,dest)
 y=z.reshape(-1,d).index_select(0,inv).view(n,k,d)
 return (y.float()*vals.float().unsqueeze(-1)).sum(1)
def convert(m):
 src=textwrap.dedent(inspect.getsource(pm.Block.forward))
 src=src[:src.index('    # Reference')]+'    out=(shared.float()+dispatch(self,flat,idx,vals,e,k)).to(shared.dtype)\n'+src[src.index('    if valid is None:'):]
 ns=dict(vars(pm),dispatch=dispatch)
 exec(src,ns)
 m.overflows=[]
 for block in m.blocks:
  block.overflows=m.overflows
  block.gu=nn.Parameter(torch.stack([torch.cat((a.g.weight.detach(),a.u.weight.detach())) for a in block.experts]))
  block.proj=nn.Parameter(torch.stack([a.o.weight.detach() for a in block.experts]))
  del block.experts
  block.forward=types.MethodType(ns['forward'],block)
def export(m):
 state=m.state_dict()
 if not hasattr(m,'overflows'):return state
 for i in range(len(m.blocks)):
  prefix=f'blocks.{i}.'
  gu=state.pop(prefix+'gu');proj=state.pop(prefix+'proj')
  for j in range(len(gu)):
   for key,x in zip('guo',(*gu[j].chunk(2,0),proj[j])):
    state[prefix+f'experts.{j}.{key}.weight']=x
 return state
def overflow(m):
 if not getattr(m,'overflows',None):return False
 flag=bool(torch.stack(m.overflows).any())
 m.overflows.clear()
 return flag

