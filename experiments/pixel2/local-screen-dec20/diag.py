from pathlib import Path
exec(Path('score_c.py').read_text().split('for arm in')[0])
import collections
rows=json.loads(Path('crows.json').read_bytes())[:2848]
_,cache=torch.load('teach.pt',map_location='cpu',weights_only=True)
pad=total=eligible=first=stops=0
for j,(d,p,y) in enumerate(rows):
 n=max(len(a)+len(b)-1 for _,a,b in rows[j//4*4:j//4*4+4])
 total+=n;pad+=n+1-len(p)-len(y)
 v=cache[j][:,0];ok=(v[:,0].long()==torch.tensor(y))&(v[:,1]>=.5)
 eligible+=int(ok.sum());first+=int(ok[0]);stops+=int((ok & (torch.tensor(y)==7)).sum())
print('padding',pad,total,'teacher',eligible,first,stops,flush=True)
ref=json.loads((out/'answers-C.json').read_bytes())
div=[]
for t in ref:
 if t['C Flash']['correct']==t['C Pro']['correct']:continue
 a,b=[T.encode(t['C '+mode]['answer'],add_special_tokens=False).ids+[7] for mode in ['Flash','Pro']]
 i=next(i for i,(u,v) in enumerate(zip(a,b)) if u!=v)
 div.append((encode(t['prompt'])+a[:i],a[i],b[i]))
stats={}
@torch.inference_mode()
def inspect_routes(pro):
 masses=[];extras=[];route_counts=[];holes=[]
 for layer in m.blocks:layer.record_routes=True
 for start in range(0,80,20):
  batch=[encode(t['prompt']) for t in tests[start:start+20]]
  n=max(map(len,batch))
  ids=torch.tensor([s+[0]*(n-len(s)) for s in batch],device='cuda')
  mask=ids.flatten()!=0
  with torch.autocast('cuda'):
   h=m.up(m.emb(ids))
   for i,layer in enumerate(m.blocks):
    handle=layer.router.register_forward_hook(lambda _,args,y:holes.append(y.detach()))
    h,_=layer(h,pro);handle.remove()
    p=holes.pop()[mask,:15 if pro else 10].float().softmax(-1)
    v,k=p.topk(2 if pro else 1,-1)
    masses.append(v.sum(-1));extras.append((k>=10).any(-1).float())
    route_counts.append(torch.bincount(k.flatten(),minlength=p.shape[-1]))
 c=torch.stack(route_counts).reshape(4,12,-1).sum(0)
 print(pro,'mass',torch.cat(masses).mean().item(),'extra',torch.cat(extras).mean().item(),'unused',int((c==0).sum()),'max layer share',float((c/c.sum(1,keepdim=True)).max()),flush=True)
for arm in ['parent','C']:
 ck=next(Path('parent').glob('*.pt')) if arm=='parent' else out/'pixi-experiment-C.pt'
 m.load_state_dict(torch.load(ck,map_location='cpu',weights_only=arm=='C')['model'])
 print(arm,flush=True)
 for pro in [False,True]:
  inspect_routes(pro)
  with torch.inference_mode():
   ids=torch.tensor([s+[0]*(max(len(t[0]) for t in div)-len(s)) for s,_,_ in div],device='cuda')
   z=m.one(ids,pro)[0][range(len(div)),[len(x[0])-1 for x in div]]
   print([(T.decode([a]),T.decode([b]),round(float(row[a]-row[b]),3),T.decode([int(row.argmax())])) for row,(_,a,b) in zip(z,div)],flush=True)
