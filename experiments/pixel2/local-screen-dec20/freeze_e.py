from pathlib import Path
import json,re,hashlib
from tokenizers import Tokenizer
O=Path('../outputs')
tests=[]
def add(g,q,a):tests.append(dict(group=g,prompt=q,expected=a))
for app in ['Juniper Routes','Birch Sound','Glacier Diary','Quartz Market']:
 add('action','Android action JSON for: Open the '+app+' app',dict(action='open_app',app=app))
for verb,ss in [('click',['Tap the Redwood flights tab','Click on the Breeze tasks button','Select the Comet event','Tap on the Ginkgo price label']),('long_press',['Long press the Hazel entry','Press and hold the Saturn memo','Touch and hold the Solar route','Long press on the Nebula ticket'])]:
 for s in ss:add('action','Android action JSON for: '+s,dict(action=verb,target_instruction=s))
for d in 'up right left down'.split():add('action','Android action JSON for: Scroll '+d+' in the Starling station list',dict(action='scroll',direction=d))
for line in """Share, Save, Delete|Keep a local copy of the sketch|Save
Resume, Reset, Exit|Continue a paused walk tracker|Resume
Back, Refresh, Add|Reload the Cedar timetable|Refresh
Favorites, Nearby, Recent|Find the places I starred|Favorites
Reject, Hold, Answer|Pick up the incoming call|Answer
New, Save as, Close|Give this document a new name while keeping the original|Save as
Zoom, Crop, Send|Trim the edges of a landscape photo|Crop
Unmute, Hide, Leave|Hear alerts from Pine Room again|Unmute
Download, Remove, Stream|Watch the clip without saving it locally|Stream
Text size, Contrast, Timeout|Make the writing larger|Text size
Pin, Move, Mark read|Put my Amber message into another folder|Move
Open, Pause, Cancel|Stop this transfer permanently|Cancel
Reset, Lap, Start|Begin timing a run|Start
Rotate, Flip, Brightness|Lighten the image|Brightness
Voice, Video, Chat|Start a face to face call|Video
Delete, Copy, Paste|Place the selected text on the clipboard without removing it|Copy""".splitlines():
 opts,goal,y=line.split('|');assert y in opts.split(', ')
 add('screen',f'Android screen buttons: {opts}. Goal: {goal}. Reply with only the button label to tap.',y)
for a in ['Camera > Modes > Panorama > Start','Settings > Language > French > Apply','Mail > Starred > Travel > Reply','Gallery > Cloud > Shore > Share','Clock > Cities > Add > Tokyo','Notes > Grocery > Edit > Done','Maps > Search > Station > Walk','Music > Songs > Mist > Play']:
 add('plan','Android steps from last to first: '+' / '.join(a.split(' > ')[::-1])+'. Return the forward path with > separators.',a)
for g,block in zip(['reading','math','logic','code','instruction'],"""Ira bought a comb and Bela bought a mirror. Who bought a mirror?|Bela
Naveen placed a red cup on a shelf and a blue cup on a stool. What color is the cup on the stool?|blue
The Riva concert was moved from Friday to Wednesday. What is the new day?|Wednesday
Lio traveled from Rome to Lima. Where did Lio arrive?|Lima
The Opal workshop begins in April and ends in June. Which month does it begin?|April
A pin is in drawer X and a key is in drawer Z. Which drawer contains the pin?|X
Sara baked bread before lunch and muffins after lunch. What did she bake after lunch?|muffins
Jin gave Cal a boat and Kim a kite. Who received the boat?|Cal

A basket contains 21 green apples and 15 red apples. How many in total?|36
Subtract 39 from 86.|47
A pack has seven cards. How many cards in eight packs?|56
Split 96 marbles equally among six children. How many each?|16
A ride starts at 11:52 and lasts 23 minutes. Arrival time in HH:MM?|12:15
What is one third of 75?|25
What is the perimeter of a square of side 9 cm in cm?|36
I have 40 beads, lose 13 and find 4. How many remain?|31

All tazzles sing. Meko is a tazzle. Does Meko sing? Yes or no.|yes
No lurps hop. Suri is a lurp. Can Suri hop? Yes or no.|no
My token is lime or silver. It is not lime. What color is it?|silver
Dali is older than Jon. Jon is older than Pax. Who is youngest?|Pax
What day is four days after Wednesday?|Sunday
If the light is on then the valve is closed. The valve is open. Is the light on? Yes or no.|no
Abi arrived before Leo and Leo before Zuri. Who arrived second?|Leo
Felo is west of Inga. Is Inga east or west of Felo?|east

print('marble'[1:4])|arb
print(44 % 7)|2
print(len(set([4,6,1,1,6])))|3
print('coconut'.count('o'))|2
print(sum(range(2, 9, 2)))|20
print([12, 67, 51, 32][-3])|67
print('ginger'.upper())|GINGER
print(19 // 3 + 4)|10

Write only the final word: rising sun cloud.|cloud
Turn CANYON into lowercase.|canyon
Reverse the letters of ponar.|ranop
Copy exactly this code: W9-PT3.|W9-PT3
Return the uppercase initials of Cypress North Dawn with no spaces.|CND
Join these three parts without spaces: ro ke mi.|rokemi
Give just the first three digits of 3982451.|398
Replace each w in twpwg with x.|txpxg""".split('\n\n')):
 for l in block.splitlines():
  q,y=l.split('|')
  if g=='code':q='What does this Python code print?\n'+q
  add(g,q+('\nAnswer only, no explanation.' if g!='instruction' else ''),y)
T=Tokenizer.from_file('cache/tok')
def norm(q):return ' '.join(re.findall(r'\w+',q.lower().split('\nanswer only')[0]))
keys={norm(t['prompt']) for t in tests}
known={norm(t['prompt']) for name in ['fresh-test','test-C','test-D','paired-probes'] for t in json.loads((O/(name+'.json')).read_bytes())}
for split in ['train','dev']:known.update(norm(json.loads(x)['prompt']) for x in Path('data/'+split+'.jsonl').read_bytes().splitlines())
for _,p,y in json.loads(Path('crows.json').read_bytes()):known.add(norm(T.decode(p,skip_special_tokens=False).split('user\n',1)[1].split('<|im_end|>')[0]))
assert len(keys)==len(tests)==80 and not keys&known,keys&known
b=json.dumps(tests,indent=2).encode()
(O/'test-E.json').write_bytes(b)
print(hashlib.sha256(b).hexdigest())
