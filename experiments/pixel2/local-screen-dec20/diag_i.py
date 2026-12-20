from score_i import *
import score_i
p=out/'pixi-experiment-I.pt'
assert digest(p)==J(out/'metrics-I.json')['checkpoint_sha256']
m.load_state_dict(torch.load(p,map_location='cpu',weights_only=True,mmap=True)['model'])
score_i.active='diagnostic I Flash'
batch=tests['main'][16:32]
print('batched',generate(batch,False,16)[0])
print('solo',generate(batch[:1],False,16)[0])
