exec(open('teach.py').read().split('cache=')[0])
_,cache=torch.load('teach.pt',weights_only=True)
from collections import Counter
tot=Counter()
with torch.inference_mode():
 for j in range(0,len(rows),16):
  indices=order[j:j+16]
  n=max(len(rows[i][1])+len(rows[i][2]) for i in indices)
  for bos in [False,True]:
   ids=torch.tensor([([1] if bos else [])+(p+y+[0]*n)[:n] for i in indices for _,p,y in [rows[i]]],device='cuda')
   h=m.model(input_ids=ids,use_cache=False).last_hidden_state
   z=m.lm_head(h[range(len(indices)),[len(rows[i][1])-1+int(bos) for i in indices]]).float()
   v,k=z.softmax(-1).max(-1)
   for i,a,b in zip(indices,k.tolist(),v.tolist()):
    if i>=2848:continue
    d,p,y=rows[i]
    tot[str(bos)+' correct']+=int(a==y[0])
    tot[str(bos)+' eligible']+=int(a==y[0] and b>=.5)
    if not bos:tot['cache reproduced']+=int(a==int(cache[i][0,0,0]))
    elif a==y[0] and b>=.5:tot[d]+=1
print(tot)
