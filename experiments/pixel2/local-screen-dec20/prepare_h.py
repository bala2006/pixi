from pathlib import Path
import json,hashlib,random,re,collections
from tokenizers import Tokenizer
from curriculum_e import build,schedule
out=Path('../outputs/Experiment-H')
def J(f):return json.loads(Path(f).read_bytes())
def save(f,x):Path(f).write_bytes(json.dumps(x,indent=2).encode())
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
T=Tokenizer.from_file('cache/tok')
enc=lambda x:T.encode(x,add_special_tokens=False).ids
def prompt(q):return enc('<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n')
def unpack(p):return T.decode(p,skip_special_tokens=False).split('user\n',1)[1].split('<|im_end|>')[0]
def norm(q):return ' '.join(re.findall(r'\w+',q.lower().split('\nanswer only')[0]))
suffix='\nAnswer only, no explanation.'
def screen(labels,goal):return f'Android screen buttons: {", ".join(labels)}. Goal: {goal}. Reply with only the button label to tap.'
def path(labels,kind):
 s=' / '.join(labels)
 return [f'Android path in reverse: {s}. Return labels in forward order with > separators.',f'Android route: {s}. Reverse these labels using >.',f'Android steps: {s}. Copy the steps in the same order using >.',f'Android navigation list in reverse order: {s}. Output the forward path separated by >.',f'Android controls: {s}. Read from right to left, joining labels with >.'][kind]
def arithmetic(x,op,y):return {'+':x+y,'-':x-y,'*':x*y}[op]
def equation(x,op,y):return f'{x} {op} {y} = {arithmetic(x,op,y)}'
def mathq(x,op,y):return f'Calculate {x} {op} {y}. Reply only with the equation and result.'
def addpair(arr,d,q,a):arr.append((d,q+suffix,str(a)))
if __name__=='__main__':
 rng=random.Random(812)
 old=J('crows.json');g=J('grows.json')
 assert sha('crows.json')==J('../outputs/metrics-E.json')['train_sha256']
 assert sha('grows.json')==J('../outputs/Experiment-G/metrics-G.json')['train_sha256']
 good=build(old);order=sum(schedule(old,good,42),[])
 assert order==J('e-order.json')[:6360]
 slots=[i for i in order if old[i]!=g[i]]
 assert len(slots)==600
 rows=old.copy();changed={}
 def put(i,d,q,a):
  p=prompt(q);y=enc(a+'<|im_end|>\n')
  assert y[-2:]==[7,708] and len(p+y)<=128
  rows[i]=[d,p,y];changed[i]=dict(domain=d,prompt=q,answer=a)
 pairs=[]
 names='Ida Cara Paul Tony Anna Tara Rita Barry Ivan Laura Mary Rose Evan Jack Jill Emma John Pete Mira Sam James Jill Gary Tim Fred Tess'.split()
 for j in range(50):
  a,b,c=rng.sample(sorted(set(names)),3)
  statements=[f'{a} is older than {b}.',f'{b} is older than {c}.']
  if j%2:statements.reverse()
  for word,ans in [('oldest',a),('youngest',c)]:addpair(pairs,'age',' '.join(statements)+f' Who is {word}?',ans)
  verb=['swim','dance','sing','run','jump'][j%5]
  name=names[j//5]
  for neg in [True,False]:
   action=('fail to '+verb if neg else verb)
   addpair(pairs,'binary',f'All {name} birds {verb}. Pip is a {name} bird. Does Pip {action}? Yes or no.', 'no' if neg else 'yes')
  x,y=2+j//8,2+j%8
  if j<25:
   x=12+j//5;y=2+j%5
   ops=[(x,'-',y),(y,'-',x)]
  else:ops=[(x,'*',y),(x,'+',y)]
  for args in ops:pairs.append(('equation',mathq(*args),equation(*args)))
 assert len(set(q for _,q,_ in pairs))==300
 rng.shuffle(pairs)
 for i,item in zip(slots,pairs*2):put(i,*item)
 assert all(order.index(a)//96!=order.index(b)//96 for a,b in zip(slots,slots[300:]))
 labels='One Two Three Four Blue Red Green Gold Mint Silver Data Files Mail Notes Maps Apps WiFi Sound Display Settings Call Save Edit Open Send New Photos Camera Voice Alarm Music Radio Clock Search Home Profile Inbox Folder Next Back Page Done Print Audio Menu Work Play Book Lake Hill Cloud Rain Star Sun North South West East Fox Owl Bee Bear Tree Wind Phone Video City News'.split()
 for j,i in enumerate(k for k in order if old[k][0]=='path'):
  n=2+j//120; seq=rng.sample(labels,n);kind=[0,1,2,3,2,0][j%6]
  put(i,'path',path(seq,kind),' > '.join(seq if kind==2 else seq[::-1]))
 actions=dict(Save='keep this draft',Copy='put the text on the clipboard',Play='listen to this song',Pause='temporarily halt playback',Share='send this file to a friend',Refresh='fetch recent updates',Delete='remove this file',Rename='change the title',Download='store this file locally',Print='make a paper copy',Undo='reverse the last edit',Mute='silence the audio',Search='find a document',Crop='trim the edges',Edit='modify this entry',Allow='grant access',Deny='block access',Call='speak by phone',Send='deliver this message',Install='add this app to my phone')
 targets=list(actions)*10;rng.shuffle(targets)
 seen=set()
 for j,i in enumerate(k for k in order if old[k][0]=='screen'):
  if j%3==0:
   target=targets[j//3];goal=actions[target] if j//3%2 else 'tap '+target
   while True:
    opts=[target]+rng.sample(sorted(set(actions)-{target}),2)
    if (goal,tuple(sorted(opts))) not in seen:break
   seen.add((goal,tuple(sorted(opts))))
  z=j%3
  put(i,'screen',screen(opts[z:]+opts[:z],goal),target)
 assert len(changed)==1675
 assert len(set(tuple(rows[i][1]) for i in good))==6060
 assert all(rows[i]==old[i] for i in good if i not in changed)
 Path('hrows.json').write_text(json.dumps(rows))
 save('h-lessons.json',changed)
 save('h-schedule.json',order)
 print(len(changed),sha('hrows.json'),collections.Counter(t['domain'] for t in changed.values()))
