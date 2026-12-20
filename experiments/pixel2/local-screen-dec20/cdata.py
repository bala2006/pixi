from freeze import *
from tokenizers import Tokenizer
T=Tokenizer.from_file('cache/tok')
rng=random.Random(793)
enc=lambda s:T.encode(s,add_special_tokens=False).ids
pool={};used=keys|{norm(t['prompt']) for t in prev}
def put(k,q,a):
 if norm(q) in used or not a.strip():return
 p=enc('<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n');y=enc(a+'<|im_end|>\n')
 if len(p+y)>129:return
 used.add(norm(q));pool.setdefault(k,[]).append([k,p,y])
raw=[json.loads(x) for x in Path('data/train.jsonl').read_bytes().splitlines()]
for t in raw:
 d=t['domain'];q=t['prompt'];a=t['answer']
 if d=='actions':
  obj=json.loads(a);k=obj['action']
  if k in ['click','long_press','open_app','scroll'] and len(q)<100:put(k,q,a)
 if d in ['qa','instruction','chat','science','math','story','navigation','safety','code'] and (d!='code' or t['source']=='code'):
  put(d,q,a)
print({k:len(v) for k,v in pool.items()})
apps='Fjord Maple Acorn Lake Sunbeam Tiger Diamond Smoke Dew Lilypad Vineyard Harbor Slate Grove Aspen Cliff Valley Rocket Cave Cactus Basil Topaz Meadow Tulip Marine Trail Paper Pepper Falcon Owl Mouse Fox Panda Vivid Cloud Star River Amber Finch Leaf Stone Sky Ocean Field Moon Quiet Bright Wise Calm Echo'.split()
objects='folder photo song note file timer event widget shortcut thread playlist tab profile reminder calendar track receipt card page message pin draft route trip alarm item image record video ticket invoice icon'.split()
ops={'click':['Click on the','Tap the','Select the','Tap on the'],'long_press':['Long press the','Hold down the','Touch and hold the','Press and hold the'],'open_app':['Open the','Launch the','Start the','Open'],'scroll':['Scroll','Please scroll','Scroll','Scroll']}
for i in range(6000):
 k=list(ops)[i%4];s=rng.choice(ops[k]);name=rng.choice(apps)+' '+rng.choice(objects);o=dict(action=k)
 if k=='scroll':
  o['direction']=rng.choice('up left down right'.split());s+=' '+o['direction']+' '+rng.choice(['on the ','in the ','to browse the '])+name+' list'
 elif k=='open_app':
  o['app']=name.title();s+=' '+o['app']+' app'
 else:
  s+=' '+name;o['target_instruction']=s
 put(k,'Android action JSON for: '+s,json.dumps(o,sort_keys=True))
buttons='Save Send Share Copy Paste Delete Undo Close Edit Search Cancel Play Pause Stop Resume Reply Forward Archive Refresh Download Upload Open Create Rename Retry Skip Back Next Finish Settings Notifications Display Reset Remove Mute Unmute Connect Disconnect Restart Record Print Block Unblock'.split()
for i in range(2400):
 opts=rng.sample(buttons,3);a=rng.choice(opts)
 q=rng.choice(['Where can I tap to ','I want to ','Find the button to ','Please '])+a.lower()+' '+rng.choice(['this','the current item','now','in '+rng.choice(apps)])
 put('screen',f'Android screen buttons: {", ".join(opts)}. Goal: {q}. Reply with only the button label to tap.',a)
 seq=rng.sample(buttons,rng.randrange(2,6))
 put('path','Android path in reverse: '+' / '.join(seq[::-1])+'. Return labels in forward order with > separators.',' > '.join(seq))
words=apps+objects+buttons
for i in range(3500):
 a,b,c=rng.sample(words,3);n,m=rng.sample(range(2,60),2)
 x=rng.choice(['+','-','*']);z={'+':n+m,'-':n-m,'*':n*m}[x]
 q,y=rng.choice([(f'What is {n} {x} {m}?',z),(f'What does this Python code print?\nprint({n} {x} {m})',z),(f'What does this Python code print?\nprint(len("{a}"))',len(a)),(f'{a} had {n} tickets and got {m} more. How many tickets now?',n+m),(f'There are {n} boxes with {m} pins each. How many pins in total?',m*n)])
 put('calc',q+'\nAnswer only, no explanation.',str(y))
 q,y=rng.choice([(f'Repeat the word {a} exactly.',a),(f'Return only the last word: {a} {b} {c}.',c),(f'Output only the first word: {a} {b} {c}.',a),(f'Write {a.upper()} in lowercase.',a.lower()),(f'Copy exactly: {a}-{n}.',a+'-'+str(n)),(f'What word comes after {a} in "{a} {b} {c}"?',b),(f'Put these words together without spaces: {a} {b}.',a+b),(f'Reply with only {b}.',b)])
 put('copy',q,y)
 q,y=rng.choice([(f'{a} arrived after {b}. Who came first?',b),(f'{a} beats {b}. {b} beats {c}. Who won all their matches?',a),(f'The answer is {a} or {b}, but not {a}. Which is it?',b),(f'All {a} are {c}. Is every {a} a {c}? Yes or no.','yes'),(f'No {a} are {b}. Is a {a} a {b}? Yes or no.','no'),(f'{a} brought {b}. What did {a} bring?',b)])
 put('short',q+'\nAnswer only, no explanation.',y)
for v in pool.values():rng.shuffle(v)
rows=[]
for i in range(200):
 chunk=[]
 for k in 'click long_press open_app scroll screen screen path copy copy short short calc calc qa qa qa qa instruction instruction chat science math story navigation safety code short copy screen qa calc instruction'.split():
  if not pool.get(k):k='qa' if pool['qa'] else 'path'
  chunk.append(pool[k].pop())
 rng.shuffle(chunk);rows.extend(chunk)
import collections
print(collections.Counter(r[0] for r in rows))
assert len(rows)==6400 and len({tuple(p) for k,p,y in rows})==6400
Path('crows.json').write_text(json.dumps(rows))
