import json,random,collections,re
from pathlib import Path
from tokenizers import Tokenizer
from live_f import live
from curriculum_e import build
live('Preparation','Verifying lessons and building the teacher input set...')
t=Tokenizer.from_file('cache/tok');enc=lambda x:t.encode(x,add_special_tokens=False).ids
r=random.Random(713)
old=json.loads(Path('crows.json').read_bytes())
rows=[old[i] for i in build(old)]
seen={tuple(p) for _,p,_ in rows}
def add(d,q,y):
 p=enc('<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n');a=enc(str(y)+'<|im_end|>\n')
 if tuple(p) not in seen and len(p+a)<=128:
  seen.add(tuple(p));rows.append([d,p,a])
names='Ronan Kira Aron Cato Ava Nola Elio Sam Tori Eno Lars Vera Sean Priya Laya Niko Nina Rory Luke Mila Fred Suzi Lara Mia Drew Rob Tala Isabel Hari Mila Tara Felix Pat Tom Sandy Jack Joy Henry Will Liam Ava Jude Rosa Lois Lucy Gabe'.split()
words='stone coin brush ticket hat shell bag watch vase peach fern kite torch ring gift pen plum drum flute train shirt lamp map shoe key shell sock glove scarf book'.split()
buttons=dict(Save='keep my changes',Undo='reverse the last change',Cancel='abandon this operation',Delete='erase the selected entry',Copy='duplicate this text to the clipboard',Paste='insert clipboard contents',Refresh='load the newest information',Mute='turn off the audio',Share='send this to a friend',Print='produce a hard copy',Play='start listening',Pause='temporarily halt playback',Stop='end this recording',Download='save the remote file locally',Rename='change the title',Archive='move this out of the inbox',Retry='try the failed operation again',Dismiss='close the alert',Search='find an item by name',Edit='modify the content',Allow='grant access',Block='prevent contact',Back='return to the previous screen',Uninstall='remove the app from my device')
for i in range(1500):
 a,b,c=r.sample(sorted(set(names)),3);x,y=r.sample(sorted(set(words)),2)
 u,v=r.sample(range(1,51),2)
 op=r.choice('+-*');z={'+':u+v,'-':u-v,'*':u*v}[op]
 q=r.choice([f'Compute {u} {op} {v}.',f'What is {u} {op} {v}?',f'What does this Python code print?\nprint({u} {op} {v})'])
 add('arithmetic',q+'\nAnswer only, no explanation.',z)
 if i%2==0:add('worked',f'{a} packs {v} cases of {u} items. Give the multiplication and total.',f'{v} * {u} = {v*u}')
 seq=r.sample(range(1,100),4);idx=r.choice([0,1,2,-1,-2])
 add('python',f'What does this Python code print?\nprint({seq}[{idx}])\nAnswer only, no explanation.',seq[idx])
 q=f'{a} found a {x} and {b} found a {y}.'
 add('extract',q+f' Who found the {y}?\nAnswer only, no explanation.',b)
 add('extract',q+f' What did {a} find?\nAnswer only, no explanation.',x)
 if i%2==0:
  add('relation',f'{a} is older than {b}. {b} is older than {c}. Who is youngest?\nAnswer only, no explanation.',c)
 else:
  add('relation',f'{a} is carrying either a {x} or a {y}. It is not a {x}. Which item?\nAnswer only, no explanation.',y)
 opts=r.sample(list(buttons),3);target=r.choice(opts)
 task=buttons[target]
 assert opts.count(target)==1
 add('intent',f'Android screen buttons: {", ".join(opts)}. Goal: {task}. Reply with only the button label to tap.',target)
 add('candidate',f'Available controls: '+', '.join(f'{j+1}={o}' for j,o in enumerate(opts))+f'. To {task}, return only the control number.',opts.index(target)+1)
 if i%2==0:
  path=[a,x,target];add('route','Steps listed backwards: '+' / '.join(reversed(path))+'. Show the route using >.', ' > '.join(path))
  name=a+' '+x.title();add('launch',f'Android action JSON for: Open the {name} app',json.dumps(dict(action='open_app',app=name)))
print(collections.Counter(k for k,p,y in rows))
Path('frows.json').write_text(json.dumps(rows))
