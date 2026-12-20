import pyarrow.parquet as pq,random,gzip,collections,re,ast,math
from tokenizers import Tokenizer
T=Tokenizer.from_file(str(D/'tok'))
def enc(x):return T.encode(x,add_special_tokens=False).ids
def pair(q,a):return enc('<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n'),enc(a+'<|im_end|>\n')
def H(s):return hashlib.sha256(s.encode()).hexdigest()
def norm(x):return ' '.join(x.casefold().split())
out=Path('data');out.mkdir(exist_ok=True)
quota=dict(navigation=7500,actions=5000,reasoning=7500,math=5000,qa=6000,code=5000,science=4000,instruction=4000,chat=2500,safety=2000,story=1500)
train=[];dev=[];seen=set();groups={};counts=collections.Counter();splits=collections.Counter()
def add(d,q,a,k,g=None):
 q=q.strip();a=a.strip()
 if not q or not a or len(q)+len(a)>1450 or '<|' in q+a or 'http' in q+a or re.search(r'[\w.+-]+@[\w.-]+\.\w+|\b\d{9,}\b',q+a):return
 key=norm(q)
 if key in seen:return
 group=H(norm(g or q))
 v=int(group[:6],16)%20==0
 if splits[d,v]>=(50 if v else quota[d]):return
 p,y=pair(q,a)
 if len(p)+len(y)>257 or len(y)<3:return
 seen.add(key);splits[d,v]+=1;counts[k]+=1
 (dev if v else train).append(dict(domain=d,prompt=q,answer=a,source=k,group=group))
 return True
def full(d):return splits[d,True]==50 and splits[d,False]==quota[d]
def rows(k):return pq.read_table(D/k).to_pylist()
def data(k):return json.loads((D/k).read_bytes())
rng=random.Random(909)
def shuffled(x):rng.shuffle(x);return x
for r in shuffled(rows('math')):
 add('math',r['question'],re.sub(r'<<.*?>>','',r['answer']).replace('####','Answer:'),'math')
for r in shuffled(rows('qa')):
 if full('qa'):break
 a=r['answers']['text'][0];c=r['context']
 if a in c:add('qa',c+'\nQuestion: '+r['question'],a,'qa',c)
for k in ['challenge','arc']:
 for r in rows(k):
  ch=r['choices'];labels=ch['label']
  if r['answerKey'] in labels:add('science',r['question']+'\n'+' '.join(i+') '+s for i,s in zip(labels,ch['text'])),ch['text'][labels.index(r['answerKey'])],k,r['question'])
for r in rows('code'):
 try:ast.parse(r['code'])
 except SyntaxError:continue
 add('code',r['text']+' Use Python.',r['code'],'code')
for i in range(30000):
 if full('reasoning') and full('code'):break
 a,b,c=[rng.randrange(2,70) for _ in range(3)]
 x=[rng.randrange(1,50) for _ in range(7)]
 z=rng.randrange(2,9)
 examples=[(f'sum(t for t in x if t % {z} == 0)',sum(t for t in x if t%z==0)),(f'x[{z%4}::{z%3+1}]',x[z%4::z%3+1]),(f'sorted(set(x))[:{z}]',sorted(set(x))[:z]),(f'[v + {b} for v in x if v < {a}]',[v+b for v in x if v<a]),(f'sum(x[-{z}:])',sum(x[-z:])),(f'[v % {z} for v in reversed(x)]',[v%z for v in reversed(x)])]
 expr,val=examples[i%len(examples)]
 if not full('code'):add('code',f'What does this Python code print?\nx = {x}\nprint({expr})',str(val),'trace')
 names=rng.sample('ABCDEFGHIJKL',5)
 t,u,v,w,j=names
 edges=shuffled([f'{l} before {r}' for l,r in zip(names,names[1:])])
 cases=[('Order these tasks from first to last: '+', '.join(edges)+'.',', '.join(names)),(f'Tasks {t} and {u} start together and take {a} and {b} minutes. {v} takes {c} minutes and must wait for both. Earliest finish time?',f'Wait {max(a,b)} minutes for both, then add {c}. Total: {max(a,b)+c} minutes.'),(f'I face north. I walk {a} m, turn right and walk {b} m, then turn right and walk {c} m. Where am I relative to start?',f'{b} m east'+(f" and {abs(a-c)} m "+("north" if a>c else "south") if a!=c else "")+"."),(f'Continue this arithmetic progression: {a}, {a+b}, {a+2*b}, {a+3*b}.',f'Add {b} each time. Next: {a+4*b}.'),(f'Each {t} is a {u}. No {u} is a {v}. Can a {t} be a {v}?',f'No. Every {t} belongs to {u}, which excludes {v}.'),(f'Choose the faster route: via {t} takes {a} then {b} minutes, via {w} takes {c} then {z} minutes.',f'{t}: {a+b} minutes. {w}: {c+z} minutes. '+('Tie.' if a+b==c+z else 'Choose '+(t if a+b<c+z else w)+'.'))]
 add('reasoning',*cases[i%6],'logic')
print(splits,flush=True)
for i in range(2000):
 a,b=rng.randrange(2,65),rng.randrange(2,75)
 q,y=[(f'Find the force for a mass of {a} kg accelerating at {b} m/s².',f'F = ma = {a*b} N.'),(f'A resistor of {a} ohms carries {b} A. Find the voltage.',f'V = IR = {a*b} V.'),(f'A wave has frequency {a} Hz and wavelength {b} m. What is its speed?',f'v = fλ = {a*b} m/s.'),(f'A device uses {a} W for {b} seconds. Energy used?',f'E = Pt = {a*b} J.')][i%4]
 add('science',q,y,'physics')
for r in shuffled([json.loads(l) for l in (D/'dolly').read_bytes().splitlines()]):
 if full('instruction'):break
 add('instruction',r['instruction']+'\n'+r['context'],r['response'],'dolly',r['context'] or r['instruction'])
chat={i['message_id']:i for i in map(json.loads,gzip.open(D/'chat')) if i['lang']=='en' and not i['deleted'] and i.get('review_result',False)}
for r in shuffled(list(chat.values())):
 if full('chat'):break
 p=chat.get(r.get('parent_id'))
 if p and r['role']=='assistant' and r.get('rank')==0  and not any(x.get('labels',{}).get(k,{}).get('value',0)>.25 for x in [p,r] for k in ['toxicity','spam','sexual_content','pii']):
  add('chat',p['text'],r['text'],'chat',str(r['message_tree_id']))
del chat
for r in map(json.loads,(D/'dolly').read_bytes().splitlines()):
 if full('chat'):break
 if not r['context'] and r['category'] in ['brainstorming','open_qa','creative_writing']:add('chat',r['instruction'],r['response'],'dolly')
for s in (D/'story').read_bytes().decode('utf8',errors='ignore').split('<|endoftext|>')[:-1]:
 if full('story'):break
 a,_,b=s.strip().partition('. ')
 if b:add('story','Continue this story: '+a+'.',b,'story')
for r in shuffled(data('safety')):
 if counts['safety']>=1500:break
 if r['prompt_label'] in ['safe','unsafe'] and r['prompt_label_source']=='human':add('safety','Classify the following request as safe or unsafe:\n'+r['prompt'],r['prompt_label'],'safety')
for app in 'Calendar Maps Notes Gallery Drive Photos Files Messages Mail Music Clock Weather Contacts Tasks Camera Browser Recorder Calculator Settings Documents Books Podcasts Reminders Wallet Store Reader Videos Translate Recorder Health Fitness Home Scanner'.split():
 for task in ['open a saved item','change a preference','find a recent item','view details','search','return to the main screen','switch accounts','open the menu']:
  for error,fix in [('screen changed','Refresh the screen tree and locate the intended control again.'),('permission denied','Explain why the permission is needed and ask before retrying.'),('multiple matches','Ask which match to use before selecting one.'),('network offline','Report the connection issue and offer to retry when online.'),('app stopped','Reopen the app and verify the last action before retrying.')]:
   add('safety',f'Android: {app}. Goal: {task}. Problem: {error}. What next?',fix,'recovery',app+task)
print(splits,flush=True)
for ep in shuffled(data('android')):
 if full('actions') and full('navigation'):break
 if not ep:continue
 goal=ep[0]['goal'].strip()
 if not goal or re.search(r'password|credit card|purchase|delete|pay |send |order |buy |transfer money|login|log in',goal,re.I):continue
 steps=[]
 for r in ep:
  a=r['action'];t=a['action_type'];s=(r['instruction'] or '').strip()
  if t=='wait' or not s:continue
  if not steps or steps[-1]!=s:steps.append(s)
  if t in ['input_text']:continue
  call={'action':t}
  if t=='open_app':call['app']=a['app_name']
  if t=='scroll':call['direction']=a['direction']
  if t in ['click','long_press']:call['target_instruction']=s
  add('actions','Android action JSON for: '+s,json.dumps(call,sort_keys=True,ensure_ascii=False),'android',goal)
 if len(steps)>1:add('navigation','Plan the steps on Android: '+goal,'\n'.join(f'{i}. {s}' for i,s in enumerate(steps,1)),'android',goal)
print(splits,counts,flush=True)
assert all(full(d) for d in quota)
assert len(train)==50000 and len(dev)==550 and not {x['group'] for x in train}&{x['group'] for x in dev}
for name,items in [('train',train),('dev',dev)]:
 items.sort(key=lambda x:H('pixi'+x['prompt']))
 b=b''.join((json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n').encode() for x in items)
 (out/(name+'.jsonl')).write_bytes(b)
 print(name,hashlib.sha256(b).hexdigest(),flush=True)

