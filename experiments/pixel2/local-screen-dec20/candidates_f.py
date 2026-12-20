from pathlib import Path
exec(Path('score_f.py').read_text().split("for arm in ['E','F']")[0])
records=[]
for arm in 'EF':
 folder=out if arm=='F' else out.parent
 p=folder/f'pixi-experiment-{arm}.pt'
 m.load_state_dict(torch.load(p,map_location='cpu',weights_only=True)['model'])
 for pro in [False,True]:
  live('Candidate selection',arm+(' Pro' if pro else ' Flash')+' | ranking visible buttons separately')
  for rotation in range(3):
   prompts=[];opts=[]
   for row in tests[16:32]:
    labels=row['prompt'].split(': ',1)[1].split('. Goal:')[0].split(', ')
    labels=labels[rotation:]+labels[:rotation]
    task=row['prompt'].split('Goal: ')[1].split('. Reply with')[0]
    opts.append(labels)
    prompts.append(encode('Available controls: '+', '.join(f'{j+1}={o}' for j,o in enumerate(labels))+'. To '+task[0].lower()+task[1:]+', return only the control number.'))
   n=max(map(len,prompts))
   ids=torch.tensor([x+[0]*(n-len(x)) for x in prompts],device='cuda')
   choices=[T.encode(str(j),add_special_tokens=False).ids for j in [1,2,3]]
   assert all(len(v)==1 for v in choices)
   with torch.inference_mode(),torch.autocast('cuda'):
    h=m.up(m.emb(ids))
    for block in m.blocks:h,_=block(h,pro)
    h=m.norm(h)[range(16),[len(x)-1 for x in prompts]]
    z=torch.nn.functional.linear(torch.nn.functional.linear(h,m.up.weight.T),m.emb.weight).float()
    ix=z[:,[v[0] for v in choices]].argmax(1).tolist()
   for i,j in enumerate(ix):
    ans=opts[i][j]
    records.append(dict(mode=arm+(' Pro' if pro else ' Flash'),rotation=rotation,question=i+17,index=j+1,answer=ans,correct=ans==tests[i+16]['expected']))
for k in ['E Flash','E Pro','F Flash','F Pro']:
 sub=[r for r in records if r['mode']==k]
 print(k,sum(r['correct'] for r in sub),sum(len({x['answer'] for x in sub if x['question']==j})==1 for j in range(17,33)))
(out/'candidate-F.json').write_text(json.dumps(records,indent=2))
