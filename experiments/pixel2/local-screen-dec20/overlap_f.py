from pathlib import Path
import json,re,sys
sys.path.append('toklib')
from tokenizers import Tokenizer
T=Tokenizer.from_file('cache/tok')
def norm(q):return ' '.join(re.findall(r'\w+',q.lower().split('\nanswer only')[0]))
keys={norm(t['prompt']) for t in json.loads(Path('../outputs/Experiment-F/test-F.json').read_bytes())}
for a in ['crows','frows']:
 known={norm(T.decode(p,skip_special_tokens=False).split('user\n',1)[1].split('<|im_end|>')[0]) for _,p,y in json.loads(Path(a+'.json').read_bytes())}
 print(a,len(keys&known))
 assert not keys&known
