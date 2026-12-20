from prepare_h import *
tests=[]
def add(d,q,a):tests.append(dict(group=d,prompt=q,expected=a))
for app in ['Basil Reader','Jade Journal','Falcon Meter','Maple Tickets']:
 add('action','Android action JSON for: Open the '+app+' app',dict(action='open_app',app=app))
for d,items in [('click',['Tap the Neon parcel badge','Click on the Cove transit tab','Select the Topaz bookmark','Tap on the Lumen station card']),('long_press',['Long press the Slate contact','Press and hold the Violet chart','Touch and hold the Twig message','Long press on the Vista clip'])]:
 for q in items:add('action','Android action JSON for: '+q,dict(action=d,target_instruction=q))
for direction in ['up','down','right','left']:add('action','Android action JSON for: Scroll '+direction+' in the Walnut trip log',dict(action='scroll',direction=direction))
for line in """Cancel, Copy, Share|Put the parcel number on my clipboard|Copy
Uninstall, Open, Update|Get the newest version of the app|Update
Save, Reset, Close|Keep the edits to the taxi receipt|Save
Sort, Refresh, Back|Fetch the latest cricket scores|Refresh
Send, Print, Archive|Make a paper copy of this invoice|Print
Repeat, Play, Shuffle|Listen to the Elm interview|Play
Mute, Delete, Star|Quiet notifications for this broadcast|Mute
Block, Allow, Report|Permit the app to read my contacts|Allow
Exit, Upload, Download|Store a local copy of the ferry guide|Download
Stop, Skip, Pause|Temporarily halt the podcast|Pause
Call, Email, Chat|Talk to Riya over the phone|Call
Forward, Undo, Restore|Reverse the most recent edit|Undo
Crop, Rotate, Paint|Cut off the outer edges of a picture|Crop
Turn off, Lock, Restart|Reboot the device|Restart
Add, Rename, Move|Change the name of a folder|Rename
Share, Search, Replace|Find a note about maple syrup|Search""".splitlines():
 opts,goal,y=line.split('|');assert y in opts.split(', ');add('screen',screen(opts.split(', '),goal),y)
novel=['Dock > Sync','Studio > Render','Vault > Keys > Export','Wallet > Cards > Freeze','Library > Albums > Jazz > Queue','Device > Network > Hotspot > Enable','Travel > Flights > Seats > Aisle > Confirm','Planner > Week > Monday > Lunch > Reschedule']
for j,a in enumerate(novel):add('plan',path(a.split(' > ')[::-1],3+j%2),a)
for d,block in zip(['reading','math','logic','code','instruction'],"""Lena put a pear in bin A and a peach in bin K. Which bin holds the pear?|A
A bus left Turin for Nice. What was the destination?|Nice
The play moved from April to August. Which month is it now scheduled for?|August
Ivo owns a red bowl and Ren owns a navy bowl. Which color belongs to Ren?|navy
Pia handed a pen to Ray and a nut to Sid. Who received the nut?|Sid
On Tuesday we visited Lima. On Friday we visited Quito. When did we visit Lima?|Tuesday
Vik collected a coin and Ola collected a pin. What did Ola collect?|pin
Before school Gia drank milk. After school Gia drank tea. What did she drink before school?|milk

How many is 7 plus 12?|19
What is 26 minus 9?|17
What is 4 multiplied by 8?|32
Share 42 beads equally among 6 people. How many each?|7
A tram leaves at 18:47 and takes 19 minutes. Arrival in HH:MM?|19:06
Find one half of 94 marbles.|47
Area of a rectangle 5 by 12 in square units?|60
Lee has 16 stamps and buys 8 then gives away 5. How many remain?|19

Suki is older than Nala. Nala is older than Bo. Who is youngest?|Bo
Suki is older than Nala. Nala is older than Bo. Who is oldest?|Suki
All pels climb. Uma is a pel. Does Uma climb? Yes or no.|yes
All pels climb. Uma is a pel. Does Uma fail to climb? Yes or no.|no
The cap is gold or green. It is not gold. Which color is it?|green
Which day is four days after Monday?|Friday
Yan finished after Val and before Zak. Who finished second?|Yan
Dee is south of Mae. Where is Mae relative to Dee, north or south?|north

print('silver'[1:4])|ilv
print(52 % 7)|3
print(len(set([3,4,3,5,6,4])))|4
print('pepper'.count('p'))|3
print(sum(range(1, 8, 2)))|16
print([13, 81, 42, 69][-2])|42
print('lychee'.upper())|LYCHEE
print(46 // 7 + 3)|9

Give only the second word of this phrase: round scarlet moon.|scarlet
Write HAZEL in lowercase.|hazel
Reverse the letters in vedal.|ladev
Copy the following code exactly: B6-ZD2.|B6-ZD2
Give uppercase initials of Maple Star Field with no spaces.|MSF
Join the pieces without spaces: vo ka ri.|vokari
Return the last three digits of 4968217.|217
Replace every n in rnqnn with p.|rpqpp""".split('\n\n')):
 for line in block.splitlines():
  q,a=line.split('|')
  if d=='code':q='What does this Python code print?\n'+q
  add(d,q+(suffix if d!='instruction' else ''),a)
assert len(tests)==80
extra=[]
for j,(a,b,c) in enumerate([('Aya','Kai','Moe'),('Tao','Ena','Vik'),('Ara','Bo','Len'),('Jin','Neve','Izzy'),('Sol','Meg','Cy'),('Ali','Rex','Lua')]):
 for word,y in [('youngest',c),('oldest',a)]:
  q=f'{b} is older than {c}. {a} is older than {b}. Who is {word}?'
  add('age',q+suffix,y)
 for verb,y in [('squeak','yes'),('fail to squeak','no')]:
  add('binary',f'All lims squeak. {b} is a lim. Does {b} {verb}? Yes or no.'+suffix,y)
 x=18+j;y=j+3
 for triple in ([(x,'-',y),(y,'-',x)] if j<3 else [(j,'*',11),(j,'+',11)]):
  add('equation',mathq(*triple),equation(*triple))
for a in ['Mint > Lake','Settings > Radio','Fox > Bee > Files','West > Edit > Gold','Home > Work > North > Book','Call > New > Page > Send','Save > Red > Bear > Apps > Open','Blue > Clock > Back > Wind > News']:
 add('familiar_path',path(a.split(' > ')[::-1],4),a)
sim=[]
for line in """Settings, Music, Docs|Settings|Privacy, Display, About|Display|adjust the screen brightness
Calendar, Photos, Phone|Photos|Crop, Send, Print|Crop|trim the edges of my photo
Radio, Clock, Contacts|Clock|Timer, Alarm, Stopwatch|Alarm|wake up tomorrow morning
Notes, Maps, Store|Maps|Transit, Walk, Drive|Walk|get walking directions
Files, Weather, Mail|Mail|Reply, Compose, Forward|Compose|write a brand new email
Reader, Camera, Wallet|Camera|Video, Portrait, Scan|Scan|read a QR code
Music, Phone, Settings|Music|Pause, Shuffle, Replay|Shuffle|play tracks in random order
Gallery, News, Browser|Browser|History, Downloads, Tabs|History|review websites I previously visited""".splitlines():
 x,y,z,w,goal=line.split('|')
 sim.append([dict(prompt=screen(labels.split(', '),goal),options=labels.split(', '),expected=ans) for labels,ans in [(x,y),(z,w)]])
def norm(q):return " ".join(re.findall(r"[\w]+|[+*/-]",q.lower().split("\nanswer only")[0]))
known={norm(t['prompt']) for name in ['fresh-test','test-C','test-D','test-E','paired-probes','Experiment-F/test-F','Experiment-G/test-G'] for t in J(out.parent/(name+'.json'))}
known.update(norm(t['prompt']) for t in J('probes_h.json')['probes'])
for split in ['train','dev']:known.update(norm(json.loads(x)['prompt']) for x in Path('data/'+split+'.jsonl').read_bytes().splitlines())
for name in 'cfgh':known.update(norm(unpack(p)) for _,p,y in J(name+'rows.json'))
keys=[norm(t['prompt']) for t in tests+sum(sim,[])]
assert not set(keys)&known and len(keys)==len(set(keys)),set(keys)&known
save(out/'test-H.json',dict(main=tests[:80],transfer=tests[80:],sim=sim))
print(len(keys),sha(out/'test-H.json'))
