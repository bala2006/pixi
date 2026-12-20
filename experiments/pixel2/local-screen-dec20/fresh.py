import json,re,hashlib,sys,time
from pathlib import Path
out=Path('../outputs')
tests=[]
def add(group,prompt,answer):tests.append(dict(group=group,prompt=prompt,expected=answer))
for app in ['Lime Atlas','Copper Ledger','Orbit Sketch','Fern Timer']:
 add('action','Android action JSON for: Open the '+app+' app',dict(action='open_app',app=app))
for s in ['Tap the violet receipt icon','Select the Raven sync tab','Click on the Amber folders button','Tap on the Echo archive tile']:
 add('action','Android action JSON for: '+s,dict(action='click',target_instruction=s))
for s in ['Long press the Mint route shortcut','Press and hold the Bluebell note','Long press on the Kite drafts folder','Touch and hold the Coral track']:
 add('action','Android action JSON for: '+s,dict(action='long_press',target_instruction=s))
for d in ['up','down','left','right']:
 add('action','Android action JSON for: Scroll '+d+' in the Finch itinerary list',dict(action='scroll',direction=d))
for labels,goal,idx in [
('Save draft|Discard|Publish','Keep my unfinished Cedar post private and editable',0),
('Mute|Archive|Delete','Move the Rowan conversation out of my inbox without deleting it',1),
('Cancel|Restart|Pause','Temporarily stop the Indigo transfer without losing progress',2),
('Only this time|Always allow|Deny','Let Lensbird use the camera once',0),
('Public|Friends|Only me','Hide my Maple profile from everyone else',2),
('Rename|Duplicate|Move','Make a second copy of the Juniper sketch',1),
('Nearby devices|Location|Notifications','Stop the Larch app from sending alerts',2),
('Wi-Fi only|Any network|Never','Allow Pebble updates without using mobile data',0),
('Trash|Undo|Retry','Reverse the accidental removal of my Topaz reminder',1),
('Day|Week|Month','Display seven days in Pine calendar',1),
('Share|Pin|Clear','Keep the Iris thread at the top of the list',1),
('Original|Crop|Rotate','Turn my Fern photo sideways',2),
('Offline maps|Route settings|Trip history','Find downloaded regions in Harbor Maps',0),
('Newest first|Smallest first|Oldest first','Show my earliest Quartz recording at the top',2),
('Bluetooth|Display|Battery','Pair my new Moss headphones',0),
('Immediately|After 5 minutes|Never','Lock Slate Notes as soon as I leave it',0)]:
 add('screen',f'Android screen buttons: {labels.replace("|",", ")}. Goal: {goal}. Reply with only the button label to tap.',labels.split('|')[idx])
for goal,seq in [('disable alerts from Clover','Settings > Apps > Clover > Notifications > Off'),('set an alarm for 06:42','Clock > Alarm > Add > 06:42 > Save'),('rename a file to Flint','Files > More > Rename > Flint > OK'),('create a folder named Wren','Files > New folder > Wren > Create'),('turn on dark mode','Settings > Display > Dark theme > On'),('remove an offline map named Alder','Maps > Offline maps > Alder > Delete'),('pin a chat named Birch','Chats > Long press Birch > Pin'),('enable airplane mode','Settings > Network > Airplane mode > On')]:
 parts=seq.split(' > ')
 add('plan','Android task: '+goal+'. The only available path is given in reverse order: '+' / '.join(parts[::-1])+'. List the labels from first to last, separated by >.',seq)
for group,lines in {
'reading':"""Aster shipped a teal box on Monday and a lilac box on Thursday. What color was the Thursday box?|lilac
Niko lent a chisel to Pari. Pari returned a saw to Venn. Who borrowed the chisel?|Pari
The Kelby ferry leaves pier 8 but arrives at pier 3. Which pier is the departure point?|8
Bex packed pears in linen and plums in wool. What was wrapped in wool?|plums
The Arlo lab chose cobalt instead of zinc. Which metal did it reject?|zinc
Rina put the token in drawer K, then moved it to drawer Q. Which drawer holds it now?|Q
Maru arrived after Olin but before Kavi. Who arrived first?|Olin
The bronze key opens the shed. The ivory key opens the tower. Which key opens the shed?|bronze""",
'math':"""Ravi packs 7 trays with 6 red clips each and gives 9 clips away. How many remain?|33
Aster pays 37 coins out of 90 and then finds 6. How many coins now?|59
A 96 cm blue ribbon is divided equally between 8 puppets. How many cm per puppet?|12
A Moss bus departs at 09:47 and travels 26 minutes. Arrival time in HH:MM?|10:13
A crate holds 54 chalk sticks. Two thirds are green. How many are green?|36
A 13 by 9 tile rectangle has how many tiles?|117
Pia pays 15 coins per pen for 4 pens plus 7 for a pouch. Total coins?|67
An elevator starts at floor 12, goes down 8 floors and up 5. Final floor?|9""",
'logic':"""Every lumet is blue. No blue thing is square. Can a lumet be square? Yes or no.|no
Fira is taller than Dax. Dax is taller than Omi. Who is shortest?|Omi
My badge is either mint or gold. It is not gold. What color is it?|mint
A green signal implies a closed gate. The gate is open. Can the signal be green? Yes or no.|no
If today is Friday, what day will it be in three days?|Monday
Some pilks swim. All pilks whistle. Must at least one swimmer whistle? Yes or no.|yes
Zet is west of Vam. Vam is west of Pon. Is Pon east or west of Zet?|east
Pru must finish before Zia starts. Zia must finish before Nim starts. Who must finish first?|Pru""",
'code':"""print('falcon'[1:4])|alc
print(37 % 6)|1
print(len(set([8, 2, 8, 9, 2])))|3
print('pebble'.count('b'))|2
print(sum(range(3, 8, 2)))|15
print([14, 27, 39, 53][-2])|39
print('maple'.upper())|MAPLE
print(9 // 4 + 7)|9""",
'instruction':"""Return just the second word of this phrase: winter glass compass.|glass
Write JASPER in lowercase.|jasper
Reverse the letters of zorpi.|iproz
Copy exactly this identifier: R7-KX4.|R7-KX4
Give the first letters of Violet Ember Lake in order, uppercase, without spaces.|VEL
Remove the spaces from this text: me lo ra.|melora
Return the last three digits of 5831702.|702
Replace every x in axbxc with z.|azbzc"""}.items():
 for line in lines.splitlines():
  q,a=line.split('|')
  if group=='code':q='What does this Python code print?\n'+q
  if group!='instruction':q+='\nAnswer only, no explanation.'
  add(group,q,a)
norm=lambda s:' '.join(re.findall(r'\w+',s.casefold()))
known=set()
for file in ['train','dev']:
 for line in Path('data/'+file+'.jsonl').read_bytes().splitlines():known.add(norm(json.loads(line)['prompt']))
assert len(tests)==len(set(norm(t['prompt']) for t in tests))==80
for t in tests:
 assert norm(t['prompt']) not in known and norm(t['prompt'].split('\nAnswer only')[0]) not in known
(out/'fresh-test.json').write_text(json.dumps(tests,indent=2))
print('80 checked',flush=True)
sys.path.extend(['toklib','pixi/src'])
from tokenizers import Tokenizer
import torch
from pixel2.training.lab_candidates import LabModel
T=Tokenizer.from_file('cache/tok')
def encode(q):return T.encode('<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n',add_special_tokens=False).ids
def score(t,s):
 a=t['expected']
 if isinstance(a,dict):
  try:return json.loads(s)==a
  except ValueError:return False
 s=s.strip().strip(' .\n\t"\'‘’`')
 if t['group'] in ['instruction','code']:return s==a
 if t['group']=='plan':return [norm(z) for z in s.split('>')]==[norm(z) for z in a.split('>')]
 return norm(s)==norm(a)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
torch.set_num_threads(3)
torch.manual_seed(42)
m=LabModel(False,True).eval().cuda()
@torch.inference_mode()
def generate(batch,pro,limit):
 seq=[encode(t['prompt']) for t in batch];gen=[[] for t in batch];done=set()
 with torch.autocast('cuda'):
  for step in range(limit):
   n=max(map(len,seq))
   ids=torch.tensor([s+[0]*(n-len(s)) for s in seq],device='cuda')
   x=m.up(m.emb(ids))
   for block in m.blocks:x,_=block(x,pro)
   h=m.norm(x)[torch.arange(len(seq),device='cuda'),[len(s)-1 for s in seq]]
   logits=torch.nn.functional.linear(torch.nn.functional.linear(h,m.up.weight.T),m.emb.weight).float()
   if step==0:
    ref=m.one(ids[:1],pro)[0][0,len(seq[0])-1]
    assert int(ref.argmax())==int(logits[0].argmax())
   for i,k in enumerate(logits.argmax(-1).tolist()):
    if i in done:continue
    if k in [2,7]:done.add(i);continue
    seq[i].append(k);gen[i].append(k)
   if len(done)==len(seq):break
 return [(T.decode(g,skip_special_tokens=False).strip(),i not in done) for i,g in enumerate(gen)]
for arm in ['Parent','A','B']:
 p=next(Path('parent').glob('*.pt')) if arm=='Parent' else out/f'pixi-experiment-{arm}.pt'
 sha='dec7f817eb66c83ab0f4040c7a536858eca23873f02561fdad86840404832277' if arm=='Parent' else json.loads((out/f'metrics-{arm}.json').read_bytes())['checkpoint_sha256']
 assert digest(p)==sha
 obj=torch.load(p,map_location='cpu',weights_only=arm!='Parent')
 m.load_state_dict(obj['model'],strict=True);del obj
 print(arm,'verified',flush=True)
 for pro in [True,False]:
  label=arm+(' Pro' if pro else ' Flash')
  for lo,hi,limit in [(0,16,48),(16,32,16),(32,40,32),(40,60,16),(60,80,16)]:
   batch=tests[lo:hi]
   for t,(s,cap) in zip(batch,generate(batch,pro,limit)):
    t[label]=dict(answer=s,correct=score(t,s),hit_limit=cap)
   print(label,lo,sum(t[label]['correct'] for t in batch),flush=True)
  (out/'generated-answers.json').write_text(json.dumps(tests,indent=2))
