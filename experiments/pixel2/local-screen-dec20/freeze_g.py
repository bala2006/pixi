from pathlib import Path
import json,re,hashlib
from tokenizers import Tokenizer
O=Path('../outputs')
tests=[]
def add(g,q,a):tests.append(dict(group=g,prompt=q,expected=a))
for app in ['Juniper Ledger','Cobalt Radio','Cricket Diary','Harbor Sketch']:
 add('action','Android action JSON for: Open the '+app+' app',dict(action='open_app',app=app))
for verb,ss in [('click',['Tap the Copper price chip','Click on the Ember parcel icon','Select the Aspen playlist','Tap on the Flint profile picture']),('long_press',['Long press the Opal document','Press and hold the Delta shortcut','Touch and hold the Pine chat','Long press on the Quartz pin'])]:
 for s in ss:add('action','Android action JSON for: '+s,dict(action=verb,target_instruction=s))
for d in 'down up left right'.split():add('action','Android action JSON for: Scroll '+d+' in the Dune message history',dict(action='scroll',direction=d))
for line in """Pin, Copy, Translate|Put this Birch address on the clipboard|Copy
Discard, Save, Preview|Keep my changes to the Eden draft|Save
Mute, Share, Forward|Silence notifications from the Amber channel|Mute
Send, Print, Close|Make a paper copy of the Oak receipt|Print
Home, Delete, Recover|Bring the erased Pearl photo back|Recover
Scan, Type, Paste|Read this barcode with the camera|Scan
Rename, Upload, Download|Store the online Cedar map locally|Download
Allow, Deny, Info|Block access to my microphone|Deny
Start, Finish, Pause|Temporarily halt this workout|Pause
Lock, Exit, Refresh|Fetch the latest bus times|Refresh
More, Call, Message|Speak to Nika by phone|Call
Cancel, Install, Reviews|Add this new game to my device|Install
Shuffle, Repeat, Lyrics|Show the words of this song|Lyrics
Wi-Fi, Display, Battery|Change the screen brightness|Display
Share, Crop, Rotate|Trim the edges off my image|Crop
Alarm, Stopwatch, Timer|Measure elapsed time during my sprint|Stopwatch""".splitlines():
 opts,goal,y=line.split('|');assert y in opts.split(', ')
 add('screen',f'Android screen buttons: {opts}. Goal: {goal}. Reply with only the button label to tap.',y)
for a in ['Settings > Privacy > Camera > Block','Journal > June > Picnic > Save','Gallery > Forest > Rotate > Apply','Clock > Timer > Start','Maps > Lyon > Walk > Go','Mail > Sent > Trip > Forward','Storage > Audio > Rain > Move','People > Lara > Message']:
 add('plan','Android navigation list in reverse order: '+' / '.join(a.split(' > ')[::-1])+'. Output the forward path separated by >.',a)
for g,block in zip(['reading','math','logic','code','instruction'],"""Tara found a drum and Remy found a kite. Who found the drum?|Tara
The lime mug is by the door and the red mug by the oven. Which color mug is by the oven?|red
The ferry moved from Saturday to Tuesday. What is its new day?|Tuesday
From Cairo the flight went to Accra. Where did it land?|Accra
The race starts in April and finishes in July. Which month does it start?|April
The stamp is in box D and the ribbon is in box J. Which box has the ribbon?|J
Before lunch Vale bought tea and after lunch Vale bought jam. What was bought after lunch?|jam
Paz gave a brush to Lo and a comb to Fin. Who got the comb?|Fin

Add 37 and 28.|65
What is 91 minus 34?|57
Six crates each contain eleven plums. How many plums altogether?|66
Split 63 marbles evenly among 7 players. How many each?|9
A train leaves at 16:38 and travels 37 minutes. Arrival in HH:MM?|17:15
What is one third of 81?|27
A rectangle measures 8 by 14 cm. Area in square cm?|112
Mia has 45 pins, loses 16 then finds 4. How many now?|33

All zibs sing. Ketu is a zib. Does Ketu sing? Yes or no.|yes
No plins can read. Dara is a plin. Can Dara read? Yes or no.|no
The gem is pink or grey. It is not pink. Which color is it?|grey
Evi is taller than Lio. Lio is taller than Fay. Who is shortest?|Fay
Which day is two days after Friday?|Sunday
If a bell rings the dog barks. The dog is silent. Is the bell ringing? Yes or no.|no
Nox finished before Iva and Iva before Sol. Who finished second?|Iva
Rin is east of Jo. Where is Jo relative to Rin, east or west?|west

print('orchard'[1:4])|rch
print(74 % 8)|2
print(len(set([4,9,3,9,4])))|3
print('sassafras'.count('s'))|4
print(sum(range(2, 10, 2)))|20
print([38, 46, 82, 95][-2])|82
print('cedar'.upper())|CEDAR
print(37 // 6 + 8)|14

Give only the second word of this phrase: silver canyon brook.|canyon
Write RADISH in lowercase.|radish
Reverse the letters in kavin.|nivak
Copy the following code exactly: L8-VQ4.|L8-VQ4
Give uppercase initials of Cedar Lake View with no spaces.|CLV
Join the pieces without spaces: ra po se.|rapose
Return the last three digits of 1875096.|096
Replace every t in ztfta with b.|zbfba""".split('\n\n')):
 for l in block.splitlines():
  q,y=l.split('|')
  if g=='code':q='What does this Python code print?\n'+q
  add(g,q+('\nAnswer only, no explanation.' if g!='instruction' else ''),y)
T=Tokenizer.from_file('cache/tok')
def norm(q):return ' '.join(re.findall(r'\w+',q.lower().split('\nanswer only')[0]))
keys={norm(t['prompt']) for t in tests}
known={norm(t['prompt']) for name in ['fresh-test','test-C','test-D','test-E','paired-probes','Experiment-F/test-F'] for t in json.loads((O/(name+'.json')).read_bytes())}
for split in ['train','dev']:known.update(norm(json.loads(x)['prompt']) for x in Path('data/'+split+'.jsonl').read_bytes().splitlines())
for _,p,y in sum([json.loads(Path(n+'.json').read_bytes()) for n in ('crows','frows','grows')],[]):known.add(norm(T.decode(p,skip_special_tokens=False).split('user\n',1)[1].split('<|im_end|>')[0]))
assert len(keys)==len(tests)==80 and not keys&known,keys&known
b=json.dumps(tests,indent=2).encode()
(O/'Experiment-G/test-G.json').write_bytes(b)
print(hashlib.sha256(b).hexdigest())


