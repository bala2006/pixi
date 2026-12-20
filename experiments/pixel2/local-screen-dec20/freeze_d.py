from pathlib import Path
import json,re,hashlib
from tokenizers import Tokenizer
O=Path('../outputs')
tests=[]
def add(g,q,a):tests.append(dict(group=g,prompt=q,expected=a))
for app in ['Oriole Travel','Hearth Radio','Garnet Guide','Alpine Pulse']:
 add('action','Android action JSON for: Open the '+app+' app',dict(action='open_app',app=app))
for verb,ss in [('click',['Tap the Mirage prices tab','Click on the Bumble notes button','Select the Glider timeline','Tap on the Cosmos fare card']),('long_press',['Long press the Fir bookmark','Press and hold the Junco call log','Touch and hold the Asteria folder','Long press on the Orchid sticker'])]:
 for s in ss:add('action','Android action JSON for: '+s,dict(action=verb,target_instruction=s))
for d in 'left down right up'.split():add('action','Android action JSON for: Scroll '+d+' in the Nimbus chat history',dict(action='scroll',direction=d))
for line in """Export, Clear, Import|Bring contacts from a local file into Zephyr|Import
Later, Install, Skip|Apply the available update immediately|Install
Shuffle, Repeat, Stop|Play the same track again automatically|Repeat
Info, Share, Rename|Change the name of my Otter notebook|Rename
Sort, Select, Cancel|Arrange the files by date|Sort
Sign out, Profile, Security|End my session on this phone|Sign out
Continue, Discard, Save|Throw away the unfinished Harbor edit|Discard
Refresh, New tab, History|Find a page visited yesterday|History
Reply, Star, Translate|Read a foreign message in my own language|Translate
Camera, Microphone, Storage|Let Sonata record my voice|Microphone
Sync, Restore, Erase|Recover the last backup of Cedarfield|Restore
Italic, Bold, Underline|Draw a line beneath the selected text|Underline
Archive, Mark unread, Mute|Stop alerts for the Dulcet group|Mute
Scan, Print, Copy|Make a paper version of a document|Print
Dark, Light, System|Match the device theme automatically|System
Cancel, Retry, Help|Attempt a failed upload one more time|Retry""".splitlines():
 opts,goal,y=line.split('|');assert y in opts.split(', ')
 add('screen',f'Android screen buttons: {opts}. Goal: {goal}. Reply with only the button label to tap.',y)
for a in ['Weather > Cities > Add > Oslo','Clock > Alarm > 07:23 > Enable','Music > Albums > Cello > Play','Mail > Drafts > Picnic > Send','Maps > Saved > Bakery > Directions','Contacts > Lili > Edit > Save','Settings > Battery > Saver > On','Files > Downloads > Sketch > Print']:
 add('plan','Android route shown backwards: '+' / '.join(a.split(' > ')[::-1])+'. Write the forward path with > between labels.',a)
for g,block in zip(['reading','math','logic','code','instruction'],"""Etta brought peaches. Amin brought grapes. Who brought peaches?|Etta
The vessel docked at Galway after leaving Cadiz. Where did it dock?|Galway
A brass ring is inside a sock. A bead is in a cup. What is in the cup?|bead
The Yarrow class starts in March and ends in July. Which month does it end?|July
Tavi painted a wall grey and a chair orange. What color was the chair?|orange
Mo put the pass on shelf H and the ticket on shelf V. Which shelf has the pass?|H
The Nix parade was postponed from Wednesday to Sunday. On which day will it now occur?|Sunday
Kian gave Uma a peach and Drew a plum. Who received the plum?|Drew

A tray holds 16 muffins. I add 9 and sell 7. How many remain?|18
How much is 92 minus 35?|57
Four teams each bring 13 flags. How many flags altogether?|52
Divide 72 coins equally between 9 people. How many each?|8
A train leaves at 16:48 and travels 29 minutes. Arrival in HH:MM?|17:17
What is half of 86?|43
A rectangle is 7 cm by 12 cm. Area in square cm?|84
A stamp costs 6 cents. How many cents do 11 stamps cost?|66

Every nelf glows. Yubi is a nelf. Does Yubi glow? Yes or no.|yes
No blems have horns. Kobi is a blem. Does Kobi have horns? Yes or no.|no
A sash is violet or cream. It is not cream. What color is it?|violet
Reva ran faster than Neri. Neri ran faster than Hugo. Who ran slowest?|Hugo
What day comes three days after Tuesday?|Friday
If the hatch is locked then the lamp is off. The lamp is on. Can the hatch be locked? Yes or no.|no
First comes Pio, followed by Tia and then Odo. Who is in the middle?|Tia
Bim is south of Nao. Is Nao north or south of Bim?|north

print('orchard'[2:5])|cha
print(51 % 8)|3
print(len(set([7,4,4,2,1,7])))|4
print('ripple'.count('p'))|2
print(sum(range(1, 10, 3)))|12
print([55, 81, 46, 10][-2])|46
print('jasmin'.upper())|JASMIN
print(22 // 5 + 9)|13

Return only the second word: frosty hill comet.|hill
Convert LAGOON to lowercase.|lagoon
Reverse the letters in sulam.|malus
Copy this identifier exactly: F8-NY2.|F8-NY2
Provide the capital initials of Bronze Hazel Reef without spaces.|BHR
Combine these fragments without spaces: pi na zu.|pinazu
Output only the last four digits of 4759306.|9306
Change each v in bvcvd to t.|btctd""".split('\n\n')):
 for l in block.splitlines():
  q,y=l.split('|')
  if g=='code':q='What does this Python code print?\n'+q
  add(g,q+('\nAnswer only, no explanation.' if g!='instruction' else ''),y)
T=Tokenizer.from_file('cache/tok')
def norm(q):return ' '.join(re.findall(r'\w+',q.lower().split('\nanswer only')[0]))
keys={norm(t['prompt']) for t in tests}
known={norm(t['prompt']) for name in ['fresh-test','test-C','paired-probes'] for t in json.loads((O/(name+'.json')).read_bytes())}
for split in ['train','dev']:known.update(norm(json.loads(x)['prompt']) for x in Path('data/'+split+'.jsonl').read_bytes().splitlines())
for _,p,y in json.loads(Path('crows.json').read_bytes()):known.add(norm(T.decode(p,skip_special_tokens=False).split('user\n',1)[1].split('<|im_end|>')[0]))
assert len(keys)==len(tests)==80 and not keys&known,keys&known
b=json.dumps(tests,indent=2).encode()
(O/'test-D.json').write_bytes(b)
print(hashlib.sha256(b).hexdigest())
