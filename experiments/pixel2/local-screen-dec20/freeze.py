import json,re,random,hashlib
from pathlib import Path
O=Path('../outputs'); tests=[]
def add(g,q,a):tests.append(dict(group=g,prompt=q,expected=a))
for app in ['Rustle Weather','Parchment Inbox','Velvet Rides','Dune Audio']:
 add('action','Android action JSON for: Open the '+app+' app',dict(action='open_app',app=app))
for verb,ss in [('click',['Tap the Prism fares tab','Click on the Linden trips button','Select the Magenta playlist','Tap on the Poppy route badge']),('long_press',['Long press the Willow fare card','Press and hold the Lunar audio clip','Touch and hold the Daisy totals tile','Long press on the Zinnia profile'])]:
 for s in ss:add('action','Android action JSON for: '+s,dict(action=verb,target_instruction=s))
for d in 'right left up down'.split():add('action','Android action JSON for: Scroll '+d+' in the Russet news feed',dict(action='scroll',direction=d))
def lines(g,text):
 for line in text.splitlines():
  q,a=line.split('|');add(g,q,a)
for line in """Details, Snooze, Dismiss|Remind me about the Dover call later|Snooze
Rotate, Compress, Rename|Reduce the size of my Pinecone video|Compress
Cancel, Overwrite, Keep both|Retain both versions of my Azure design|Keep both
Block, Report, Allow|Stop this user from contacting me again|Block
Accept, Decline, Maybe|Confirm I will attend the River dinner|Accept
Reply, Forward, Delete|Send this message on to a different person|Forward
Start, Reset, Lap|Set the stopped stopwatch back to zero|Reset
Monthly, Weekly, Daily|Repeat the Lumen task every day|Daily
Landscape, Portrait, Auto|Fix the view to be wider than tall|Landscape
Select all, Paste, Cut|Insert the text I just copied|Paste
Brightness, Language, Sound|Change the system text to Spanish|Language
Zoom out, Zoom in, Compass|Make the labels on the dune map larger|Zoom in
Uninstall, Force stop, Open|Remove the Cobalt app from this device|Uninstall
Upload, Edit, Download|Save the online Briar track to my phone|Download
Sort, Filter, Add|Hide all completed tasks from this view|Filter
Silent, Vibrate, Ring|Get tactile alerts without sound|Vibrate""".splitlines():
 labels,goal,key=line.split('|')
 assert key in labels.split(', ')
 add('screen',f'Android screen buttons: {labels}. Goal: {goal}. Reply with only the button label to tap.',key)
for path in ['Gallery > Willow > Edit > Rotate > Save','Mail > Compose > Recipients > Kira','Clock > Timer > 08:30 > Start','Settings > Sound > Ringtone > Chimes','Files > Birchwood > Share > Bluetooth','Calendar > June 4 > Add > Workshop','Settings > Storage > Photos > Review','Journal > New > Sunset > Save']:
 add('plan','Android navigation. These steps are listed last to first: '+' / '.join(path.split(' > ')[::-1])+'. Give the forward sequence using > between labels.',path)
lines('reading',"""Jori drives a van and Yana drives a truck. Who drives the truck?|Yana
Vale hid a brass bell under the stairs and a flute under the bed. What is under the bed?|flute
Lea served tea at noon and cider at dusk. Which drink was served at noon?|tea
The Crux team has nine painters and four cooks. How many cooks are there? Use digits.|4
Sol mailed a jar to Bea and a mug to Fen. Who received the jar?|Bea
The wren landed on a bench while the finch perched on a fence. Where did the wren land?|bench
Reed wore silver on Friday and pink on Sunday. What color did Reed wear on Sunday?|pink
The Zuno show moved from Tuesday to Saturday. Which day is it now scheduled for?|Saturday""")
lines('math',"""A parcel has 18 red tiles and 14 blue tiles. How many tiles altogether?|32
Mira splits 63 stamps evenly among 7 kids. How many per child?|9
What is 73 minus 28?|45
Each of six baskets contains eight apricots. How many apricots altogether?|48
I left at 14:38 and walked for 17 minutes. What time did I arrive in HH:MM?|14:55
One quarter of 84 beans sprout. How many sprout?|21
Ned has 27 tickets, sells 12 and receives 8. How many now?|23
A square has side length 11 cm. What is its area in square cm?|121""")
lines('logic',"""All drens fly. Tigo is a dren. Can Tigo fly? Yes or no.|yes
Paz finished ahead of Ula. Ula finished ahead of Gio. Who finished last?|Gio
The pin is black or white. It is not white. What color is it?|black
No trils are mammals. A jex is a tril. Is a jex a mammal? Yes or no.|no
What day is two days before Saturday?|Thursday
The red key must be used after the brass key. Which key must be used first? Answer with the material or color.|brass
A lit beacon means the tunnel is open. The beacon is lit. Is the tunnel open? Yes or no.|yes
Lom lies north of Sek. Is Sek north or south of Lom?|south""")
for expr in ["'nectar'[2:5]","49 % 9","len(set([2,3,2,1,6]))","'cocoa'.count('o')","sum(range(2,11,3))","[42,18,29,11][-3]","'thorn'.upper()","17 // 5 + 8"]:
 add('code','What does this Python code print?\nprint('+expr+')',str(eval(expr,{'__builtins__':{},'len':len,'set':set,'sum':sum,'range':range})))
for t in tests[40:]:t['prompt']+='\nAnswer only, no explanation.'
lines('instruction',"""Give only the third word: desert amber orchid noon.|orchid
Convert IVORY into lowercase.|ivory
Spell tunef backwards.|fenut
Copy this code exactly: Q6-HV8.|Q6-HV8
Give the uppercase initials of Coral Tulip Pine without spaces.|CTP
Join these pieces without spaces: la nu ko.|lanuko
Output just the first four digits of 9043715.|9043
Change every q in mqnqk to r.|mrnrk""")
norm=lambda x:' '.join(re.findall(r'\w+',x.lower().split('\nanswer only')[0]))
prev=json.loads((O/'fresh-test.json').read_bytes())
known={norm(t['prompt']) for t in prev}
for split in ['train','dev']:
 known.update(norm(json.loads(l)['prompt']) for l in Path('data/'+split+'.jsonl').read_bytes().splitlines())
keys={norm(t['prompt']) for t in tests}
assert len(keys)==len(tests)==80 and not keys&known
(O/'test-C.json').write_text(json.dumps(tests,indent=2))
print('Test frozen',hashlib.sha256((O/'test-C.json').read_bytes()).hexdigest())
