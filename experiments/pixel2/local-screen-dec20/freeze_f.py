from pathlib import Path
import json,re,hashlib
from tokenizers import Tokenizer
O=Path('../outputs')
tests=[]
def add(g,q,a):tests.append(dict(group=g,prompt=q,expected=a))
for app in ['Wicker Music','Coral Planner','Tundra Transit','Lilac Wallet']:
 add('action','Android action JSON for: Open the '+app+' app',dict(action='open_app',app=app))
for verb,ss in [('click',['Tap the Sandstone ticket tab','Click on the Mango events button','Select the Saffron calendar','Tap on the Beacon route card']),('long_press',['Long press the Citrine memo','Press and hold the Ivory album','Touch and hold the Summit photo','Long press on the Tempest label'])]:
 for s in ss:add('action','Android action JSON for: '+s,dict(action=verb,target_instruction=s))
for d in 'down up left right'.split():add('action','Android action JSON for: Scroll '+d+' in the Albatross activity feed',dict(action='scroll',direction=d))
for line in """Reject, Allow, Settings|Grant the compass permission to use my location|Allow
Upload, Search, Sort|Find a document titled Meridian|Search
Remove, Play, Edit|Listen to the Strata audio track|Play
Back, Exit, Reload|Return to the previous page of the Atlas form|Back
Trash, Move, Share|Send the Quill sketch to my brother|Share
Rename, Delete, Archive|Give Willowbank a different title|Rename
Add, Edit, Read|Change the contents of the Garnet entry|Edit
Clear, Retry, Copy|Attempt the interrupted Kite sync again|Retry
Stop, Pause, Resume|Bring the current recording to an end|Stop
Details, Uninstall, Update|Remove Parchment Maps from this phone|Uninstall
Undo, Redo, Save|Reverse my last text edit|Undo
Disconnect, Connect, Forget|Pair with my available Bluetooth speaker|Connect
Earlier, Later, Today|Jump to the current date|Today
Airplane mode, Display, Storage|Check available disk space|Storage
Camera, Audio, Location|Let a photo app take a picture|Camera
Keep both, Replace, Skip|Overwrite the existing recipe file|Replace""".splitlines():
 opts,goal,y=line.split('|');assert y in opts.split(', ')
 add('screen',f'Android screen buttons: {opts}. Goal: {goal}. Reply with only the button label to tap.',y)
for a in ['Settings > Sound > Media > Mute','Notes > Recipes > Soup > Edit','Photos > Beach > Crop > Done','Clock > Alarms > New > 05:33','Travel > Tickets > Riga > Download','Inbox > May > Bills > Archive','Files > Music > Ballad > Rename','Contacts > Mayra > Call']:
 add('plan','Android navigation list in reverse order: '+' / '.join(a.split(' > ')[::-1])+'. Output the forward path separated by >.',a)
for g,block in zip(['reading','math','logic','code','instruction'],"""Dana ordered soup and Lex ordered rice. Who ordered rice?|Lex
Mona put a blue vase on the desk and a yellow vase in the hall. What color was the vase in the hall?|yellow
The Lark festival changed from Monday to Thursday. What is its new day?|Thursday
The ship left Naples and reached Tunis. Which city did it reach?|Tunis
A camp opened in May and closed in August. When did it close?|August
The badge is in locker M while the coin is in locker R. Which locker holds the badge?|M
Una bought apples after work and carrots before work. What did she buy before work?|carrots
Omar handed a ruler to Kim and a pencil to Ali. Who got the ruler?|Kim

I collect 19 shells then pick up 26 more. How many in all?|45
Subtract 27 from 83.|56
Nine cartons each contain seven pears. How many pears altogether?|63
Distribute 88 stickers equally among 8 children. How many each?|11
A bus leaves at 13:49 and travels 32 minutes. Arrival in HH:MM?|14:21
What is one fourth of 92?|23
The sides of a rectangle are 6 and 15 cm. Area in square cm?|90
Ola has 30 coins, spends 18 and receives 7 more. How many now?|19

Every blick swims. Tono is a blick. Does Tono swim? Yes or no.|yes
No murds can dance. Bira is a murd. Can Bira dance? Yes or no.|no
The badge is cyan or bronze. It is not bronze. Which color is it?|cyan
Lira runs faster than Oren. Oren runs faster than Mina. Who runs slowest?|Mina
Which day is three days after Sunday?|Wednesday
When the siren rings the light flashes. The light is not flashing. Is the siren ringing? Yes or no.|no
Sora finished before Kip and Kip before Ana. Who finished second?|Kip
Neri is north of Kali. Where is Kali relative to Neri, north or south?|south

print('basket'[2:5])|ske
print(68 % 9)|5
print(len(set([2,7,5,8,5,7])))|4
print('bamboo'.count('b'))|2
print(sum(range(3, 12, 3)))|18
print([26, 12, 73, 94][-2])|73
print('willow'.upper())|WILLOW
print(28 // 5 + 6)|11

Give only the second word of this phrase: winter pebble lantern.|pebble
Write APRICOT in lowercase.|apricot
Reverse the letters in kurel.|leruk
Copy the following code exactly: P3-XR7.|P3-XR7
Give uppercase initials of Ocean Rust Pine with no spaces.|ORP
Join the pieces without spaces: lu mi ta.|lumita
Return the last three digits of 9573164.|164
Replace every j in djkjt with m.|dmkmt""".split('\n\n')):
 for l in block.splitlines():
  q,y=l.split('|')
  if g=='code':q='What does this Python code print?\n'+q
  add(g,q+('\nAnswer only, no explanation.' if g!='instruction' else ''),y)
T=Tokenizer.from_file('cache/tok')
def norm(q):return ' '.join(re.findall(r'\w+',q.lower().split('\nanswer only')[0]))
keys={norm(t['prompt']) for t in tests}
known={norm(t['prompt']) for name in ['fresh-test','test-C','test-D','test-E','paired-probes'] for t in json.loads((O/(name+'.json')).read_bytes())}
for split in ['train','dev']:known.update(norm(json.loads(x)['prompt']) for x in Path('data/'+split+'.jsonl').read_bytes().splitlines())
for _,p,y in json.loads(Path('frows.json').read_bytes()):known.add(norm(T.decode(p,skip_special_tokens=False).split('user\n',1)[1].split('<|im_end|>')[0]))
assert len(keys)==len(tests)==80 and not keys&known,keys&known
b=json.dumps(tests,indent=2).encode()
(O/'Experiment-F/test-F.json').write_bytes(b)
print(hashlib.sha256(b).hexdigest())
