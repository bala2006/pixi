import torch,hashlib,json
from pathlib import Path
from transformers import AutoModelForCausalLM
torch.set_num_threads(3)
assert hashlib.sha256(Path('teacher/model.safetensors').read_bytes()).hexdigest()=='1c9c77a4471a7f590f85240f74ed1fc26df7fbde88c3006724e2f93ca993ea4e'
m,info=AutoModelForCausalLM.from_pretrained('teacher',dtype=torch.bfloat16,local_files_only=True,output_loading_info=True)
print(info,flush=True)
assert not info['missing_keys'] and not info['unexpected_keys']
m.cuda().eval()
rows=json.loads(Path('frows.json').read_bytes());order=sorted(range(len(rows)),key=lambda i:len(rows[i][1])+len(rows[i][2]))
assert m.config.bos_token_id==1
assert Path('teacher/chat_template.jinja').read_text(encoding='utf8').startswith('{{- bos_token -}}')
assert all(p[0]==6 and p[-3:]==[6,64015,708] for _,p,y in rows)
cache=[None]*len(rows)
with torch.inference_mode():
 for j in range(0,len(rows),16):
  inds=order[j:j+16];n=max(len(rows[i][1])+len(rows[i][2]) for i in inds)
  ids=torch.tensor([[1]+(p+y+[0]*n)[:n] for i in inds for _,p,y in [rows[i]]],device='cuda')
  h=m.model(input_ids=ids,use_cache=False).last_hidden_state
  lens=[len(rows[i][2]) for i in inds]
  x=torch.cat([h[b,len(rows[i][1]):len(rows[i][1])+l] for b,(i,l) in enumerate(zip(inds,lens))])
  if j==0:
   ref=m(input_ids=ids,use_cache=False).logits
   for b,i in enumerate(inds):
    assert int(ref[b,len(rows[i][1])].argmax())==int(m.lm_head(x[sum(lens[:b])]).argmax())
   print('first-token alignment verified',flush=True)
   del ref
  chunks=[]
  for z in x.split(128):
   a=m.lm_head(z).float()
   v,k=a.topk(16,dim=-1)
   chunks.append(torch.stack([k.float(),(v-a.logsumexp(-1,keepdim=True)).exp()],-1).cpu())
  scores=torch.cat(chunks)
  assert torch.isfinite(scores).all()
  for i,r in zip(inds,scores.split(lens)):cache[i]=r.clone()
  if j%400==0:
   from live_f import live
   live('Teacher cache',f'LFM2.5-350M    {j:,} / {len(rows):,} examples    {100*j/len(rows):.0f}%')
   print(j,flush=True)
torch.save(('bos-v1',hashlib.sha256(Path('frows.json').read_bytes()).hexdigest(),cache),'teach_f.pt')
print('cached',len(cache))
