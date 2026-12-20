from pathlib import Path
exec(Path('train_d.py').read_text().split('pad_test()\nif')[0])
from fast_f import convert,export,overflow
import gc
lab.chunked_ce=kd
def test(gpu):
 global teacher
 if gpu:convert(m)
 res=[]
 for j in range(6):
  micro=train[j*4:j*4+4];ids,kw=pack(micro,False)
  teacher=torch.cat(cache[j*4:j*4+4]).cuda()
  torch.cuda.synchronize();start=time.perf_counter()
  m.zero_grad(set_to_none=True)
  with torch.autocast('cuda'):loss=m(ids,batch=kw,mode='masked')
  if overflow(m):print('overflow',j);continue
  (loss*128).backward()
  torch.cuda.synchronize();ms=time.perf_counter()-start
  res.append((j,float(loss.detach()),ms,m.blocks[0].router.weight.grad.detach().cpu().clone()))
  print(gpu,j,res[-1][1:3],flush=True)
 m.zero_grad(set_to_none=True)
 return res
del opt
a=test(False);b=test(True)
for j,l,t,g in b:
 print('delta',j,abs(l-a[j][1]),float(F.cosine_similarity(g.flatten(),a[j][3].flatten(),dim=0)))
print('seconds',sum(a[j][2] for j,*_ in b if j>0),sum(r[2] for r in b if r[0]>0))
