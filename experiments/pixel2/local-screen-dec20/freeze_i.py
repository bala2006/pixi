from prepare_i import *
tests=[]
def add(d,q,a):tests.append(dict(group=d,prompt=q,expected=a))
for app in ['Kestrel Studio','Olive Routes','Pebble Courier','Tulip Market']:
 add('action','Android action JSON for: Open the '+app+' app',dict(action='open_app',app=app))
for d,items in [('click',['Tap the Ivy luggage badge','Click on the Mist weather tile','Select the Willow parcel','Tap on the Lagoon venue card']),('long_press',['Long press the Iris task','Press and hold the Falcon invoice','Touch and hold the Ocean receipt','Long press on the Comet bookmark'])]:
 for q in items:add('action','Android action JSON for: '+q,dict(action=d,target_instruction=q))
for direction in ['up','down','right','left']:add('action','Android action JSON for: Scroll '+direction+' in the Drift reading list',dict(action='scroll',direction=direction))
for line in """Archive, Reply, Forward|Respond to the author of the Orchid message|Reply
Install, Update, Uninstall|Remove this parking app from the device|Uninstall
Save, Reset, Print|Preserve my changes to the Violet poster|Save
Refresh, Next, Sort|Fetch current ratings for the Copper cafe|Refresh
Cancel, Copy, Move|Put the Harbor booking code on the clipboard|Copy
Delete, Edit, Share|Send my Cliff itinerary to a friend|Share
Mute, Report, Star|Silence the cycling group|Mute
Reject, Allow, Details|Permit the app to access my calendar|Allow
Rotate, Upload, Download|Keep the online lodge brochure on this phone|Download
Stop, Pause, Record|Temporarily halt the lecture recording|Pause
Call, Chat, Mail|Speak to Ravi over the phone|Call
Replace, Save, Undo|Reverse the most recent brush stroke|Undo
Paint, Crop, Zoom|Trim the borders off the skyline picture|Crop
Rename, Add, Remove|Give this playlist a different title|Rename
Play, Repeat, Shuffle|Listen to this rain track|Play
Close, Filter, Search|Find a document named Glacier|Search""".splitlines():
 opts,goal,y=line.split('|');assert y in opts.split(', ');add('screen',screen(opts.split(', '),goal),y)
novel=['Deck > Shuffle','Fleet > Locate','Pantry > Herbs > Basil','ArchiveBox > Taxes > Receipts','Compass > Trails > Alpine > Navigate','Ledger > March > Payroll > Approve','Theater > Shows > Comedy > Tickets > Reserve','Campus > Classes > Biology > Lab > Enroll']
for j,a in enumerate(novel):add('plan',path(a.split(' > ')[::-1],3+j%2),a)
for d,block in zip(['reading','math','logic','code','instruction'],"""Rani stored a coin in drawer V and a key in drawer P. Which drawer holds the key?|P
A flight left Oslo for Bern. Where did it land?|Bern
The show moved from July to January. Which month is it now scheduled for?|January
Ira owns a white mug and Kit owns a tan mug. Which color belongs to Ira?|white
Rui gave a kite to Di and a shirt to Ali. Who got the shirt?|Ali
We toured Kobe on Wednesday and Kyoto on Friday. When did we tour Kobe?|Wednesday
Tia gathered a shell and Vic gathered a leaf. What did Vic gather?|leaf
Before dinner Lyn drank cocoa. After dinner Lyn drank juice. What did she drink after dinner?|juice

How many is 8 plus 17?|25
What is 43 minus 16?|27
What is 7 multiplied by 8?|56
Share 54 pins equally among 9 children. How many each?|6
A ferry departs at 11:51 and takes 28 minutes. Arrival in HH:MM?|12:19
Find one half of 78 stamps.|39
Area of a rectangle 7 by 13 in square units?|91
Zia has 12 gems and buys 9 then gives away 8. How many remain?|13

Esme is older than Troy. Troy is older than Omi. Who is youngest?|Omi
Esme is older than Troy. Troy is older than Omi. Who is oldest?|Esme
All yims whistle. Finn is a yim. Does Finn whistle? Yes or no.|yes
All yims whistle. Finn is a yim. Does Finn fail to whistle? Yes or no.|no
The bead is silver or purple. It is not purple. Which color is it?|silver
Which day is five days after Wednesday?|Monday
Roe finished after Nia and before Cid. Who finished second?|Roe
Gina is west of Neil. Where is Neil relative to Gina, east or west?|east

print('walnut'[1:4])|aln
print(61 % 8)|5
print(len(set([1,8,1,7,2,2])))|4
print('poppy'.count('p'))|3
print(sum(range(2, 11, 2)))|30
print([43, 19, 57, 23][-2])|57
print('peony'.upper())|PEONY
print(51 // 8 + 4)|10

Give only the second word of this phrase: tall rust tower.|rust
Write GARLIC in lowercase.|garlic
Reverse the letters in murak.|karum
Copy the following code exactly: V9-SL3.|V9-SL3
Give uppercase initials of Delta Grove Pier with no spaces.|DGP
Join the pieces without spaces: ni ro ba.|niroba
Return the last three digits of 1358749.|749
Replace every k in zkqkk with s.|zsqss""".split('\n\n')):
 for line in block.splitlines():
  q,a=line.split('|')
  if d=='code':q='What does this Python code print?\n'+q
  add(d,q+(suffix if d!='instruction' else ''),a)
assert len(tests)==80
for j,(a,b,c) in enumerate([('Ari','Nico','Pia'),('Lex','Jai','Miri'),('Ola','Ben','Tia'),('Sia','Dax','Kai'),('Max','Nell','Yuri'),('Zoe','Dia','Ray')]):
 for word,y in [('youngest',c),('oldest',a)]:
  add('age',f'{b} is older than {c}. {a} is older than {b}. Who is {word}?'+suffix,y)
 for verb,y in [('hum','yes'),('fail to hum','no')]:add('binary',f'All tups hum. {b} is a tup. Does {b} {verb}? Yes or no.'+suffix,y)
 x=25+j;y=j+4
 for triple in ([(x,'-',y),(y,'-',x)] if j<3 else [(j,'*',13),(j,'+',13)]):
  add('equation',mathq(*triple),equation(*triple))
for a in ['Star > Voice','Radio > Page','Menu > Red > Wind','West > Cloud > Sun','Edit > Music > West > Green','Alarm > Inbox > New > Book','City > One > Clock > Home > Bear','South > Blue > Fox > North > Tree']:
 add('familiar_path',path(a.split(' > ')[::-1],4),a)
sim=[]
for line in """Settings, Alarm, Gallery|Settings|Battery, Storage, Privacy|Storage|check remaining disk space
Books, Maps, Music|Music|Pause, Lyrics, Shuffle|Lyrics|read the words of a song
Timer, Camera, Notes|Camera|Portrait, Scan, Video|Video|record a movie
Calendar, Phone, Clock|Clock|Stopwatch, Alarm, Timer|Stopwatch|measure how long my lap takes
Contacts, Mail, Travel|Mail|Sent, Trash, Drafts|Drafts|find an unfinished email
Maps, Reader, Browser|Maps|Walk, Drive, Transit|Transit|find a bus route
Store, Photos, Weather|Photos|Rotate, Crop, Print|Rotate|turn my picture sideways
Music, Notes, Browser|Browser|Bookmarks, History, Tabs|Bookmarks|see my saved website links""".splitlines():
 x,y,z,w,goal=line.split('|')
 sim.append([dict(prompt=screen(labels.split(', '),goal),options=labels.split(', '),expected=ans) for labels,ans in [(x,y),(z,w)]])
def norm(q):return " ".join(re.findall(r"[\w]+|[+*/-]",q.lower().split("\nanswer only")[0]))
known={norm(t['prompt']) for name in ['fresh-test','test-C','test-D','test-E','paired-probes','Experiment-F/test-F','Experiment-G/test-G'] for t in J(out.parent/(name+'.json'))}
known.update(norm(t['prompt']) for t in J('probes_h.json')['probes'])
prev=J('../outputs/Experiment-H/test-H.json')
known.update(norm(t['prompt']) for t in prev['main']+prev['transfer']+sum(prev['sim'],[]))
for split in ['train','dev']:known.update(norm(json.loads(x)['prompt']) for x in Path('data/'+split+'.jsonl').read_bytes().splitlines())
for name in 'cfghi':known.update(norm(unpack(p)) for _,p,y in J(name+'rows.json'))
keys=[norm(t['prompt']) for t in tests+sum(sim,[])]
assert not set(keys)&known and len(keys)==len(set(keys))==140,set(keys)&known
save(out/'test-I.json',dict(main=tests[:80],transfer=tests[80:],sim=sim))
print(len(keys),sha(out/'test-I.json'))
