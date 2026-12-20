from pathlib import Path
exec(Path('score_d.py').read_text().split('m=LabModel')[0])
exec(Path('teach_d.py').read_text().split('rows=json')[0])
from transformers import PreTrainedTokenizerFast
tok=PreTrainedTokenizerFast(tokenizer_file='teacher/tokenizer.json',bos_token='<|startoftext|>',eos_token='<|im_end|>',chat_template=Path('teacher/chat_template.jinja').read_text(encoding='utf8'))
d=json.loads((out/'answers-D.json').read_bytes())
assert len(d)==len(tests)==80
assert digest(Path('teacher/tokenizer.json'))==digest(Path('cache/tok'))
for t,r in zip(tests,d):
 assert all(t[k]==r[k] for k in t)
 for k in ('D Flash','D Pro','Parent Flash','Parent Pro'):
  assert score(t,r[k]['answer'])==r[k]['correct']
  t[k]=r[k]
 q=t['prompt']
 assert tok.apply_chat_template([dict(role='user',content=q)],add_generation_prompt=True,tokenize=True)==[1]+encode(q)
print('verified',torch.cuda.get_device_name(),flush=True)
with torch.inference_mode():
 for j in range(0,80,8):
  batch=tests[j:j+8];cap=48 if j<16 else 32 if j==32 else 16
  seq=[[1]+encode(t['prompt']) for t in batch];gen=[[] for t in batch];done=set()
  for step in range(cap):
   n=max(map(len,seq))
   ids=torch.tensor([x+[0]*(n-len(x)) for x in seq],device='cuda')
   h=m.model(input_ids=ids,use_cache=False).last_hidden_state
   logits=m.lm_head(h[range(len(seq)),[len(x)-1 for x in seq]]).float()
   assert torch.isfinite(logits).all()
   for i,k in enumerate(logits.argmax(1).tolist()):
    if i in done:continue
    if k in (2,7):done.add(i);continue
    seq[i].append(k);gen[i].append(k)
   if len(done)==8:break
  for i,t in enumerate(batch):
   s=T.decode(gen[i],skip_special_tokens=False).strip()
   t['Teacher']=dict(answer=s,correct=score(t,s),hit_limit=i not in done)
  print(j,sum(t['Teacher']['correct'] for t in batch),flush=True)
(out/'teacher-answers.json').write_text(json.dumps(tests,indent=2))
