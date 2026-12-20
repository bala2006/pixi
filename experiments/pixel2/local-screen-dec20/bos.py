exec(open('teach.py').read().split('cache=')[0])
from transformers import PreTrainedTokenizerFast
tok=PreTrainedTokenizerFast(tokenizer_file='teacher/tokenizer.json',bos_token='<|startoftext|>',eos_token='<|im_end|>',chat_template=Path('teacher/chat_template.jinja').read_text(encoding='utf8'))
msg=tok.apply_chat_template([dict(role='user',content='Test')],tokenize=False,add_generation_prompt=True)
print(repr(msg),tok.encode(msg,add_special_tokens=False))
_,cache=torch.load('teach.pt',weights_only=True)
from collections import Counter
tot=Counter()
with torch.inference_mode():
 for j in range(0,2848,16):
  batch=rows[j:j+16]
  n=max(len(p) for _,p,y in batch)
  ids=torch.tensor([[1]+p+[0]*(n-len(p)) for _,p,y in batch],device='cuda')
  h=m.model(input_ids=ids,use_cache=False).last_hidden_state
  logits=m.lm_head(h[range(len(batch)),[len(p) for _,p,y in batch]]).float()
  val,idx=logits.softmax(-1).max(-1)
  for i,(d,p,y) in enumerate(batch):
   for key,a,b in [('old',int(cache[j+i][0,0,0]),float(cache[j+i][0,0,1])),('bos',int(idx[i]),float(val[i]))]:
    tot[key+' match']+=int(a==y[0]);tot[key+' eligible']+=int(a==y[0] and b>=.5)
print(tot,flush=True)


