import torch,types,inspect,textwrap
from torch import nn
import pixel2.model as pm
from torch.nn import functional as F
def dispatch(self,flat,idx,vals,e,k):
 n,d=flat.shape
 keys=idx.flatten()
 order=keys.argsort(stable=True)
 sorted_keys=keys.index_select(0,order)
 starts=torch.searchsorted(sorted_keys,torch.arange(e+1,device=keys.device))
 counts=starts[1:]-starts[:-1]
 ranked=counts.argsort(descending=True)
 ranks=torch.empty_like(ranked).scatter_(0,ranked,torch.arange(e,device=keys.device))
 slots=torch.arange(len(order),device=keys.device)-starts.index_select(0,sorted_keys)
 # A rank r expert has at most floor(n*k/(r+1)) assignments.
 groups=[(0,k),(k,4*k),(4*k,e)]
 chunks=[];offset=0
 rank= ranks.index_select(0,sorted_keys)
 dest=torch.zeros_like(rank)
 for start,end in groups:
  if start>=end:continue
  cap=min(n,((n*k//(start+1)+15)//16)*16)
  dest=torch.where((rank>=start)&(rank<end),offset+(rank-start)*cap+slots,dest)
  chunks.append((start,end,cap));offset+=(end-start)*cap
 grid=dest.new_zeros(offset).scatter_(0,dest,order//k)
 x=flat.index_select(0,grid)
 gu=self.gu[:e].index_select(0,ranked)
 proj=self.proj[:e].index_select(0,ranked)
 pieces=[];offset=0
 for start,end,cap in chunks:
  count=(end-start)*cap
  h=x[offset:offset+count].view(end-start,cap,d)
  g,u=torch.bmm(h,gu[start:end].transpose(1,2)).chunk(2,dim=-1)
  pieces.append(torch.bmm(F.silu(g)*u,proj[start:end].transpose(1,2)).reshape(-1,d))
  offset+=count
 z=torch.cat(pieces)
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

