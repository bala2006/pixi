from pathlib import Path
import hashlib,json,statistics,math
dest=Path('../outputs')
A,B=[json.loads((dest/f'metrics-{k}.json').read_bytes()) for k in 'AB']
assert A['parent_sha256']==B['parent_sha256'] and A['train_sha256']==B['train_sha256']
assert max(abs(v-B['before'][k]) for k,v in A['before'].items())<.001
for r in [A,B]:
 with (dest/('pixi-experiment-'+r['arm']+'.pt')).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r['checkpoint_sha256']
 print(r['arm'],{k:r[k] for k in ('examples','updates','seconds','supervised_tokens','peak_bytes','skips')})
lines=['# Pixi 50k laptop comparison','','Lower held-out answer cross-entropy is better. The mean gives equal weight to each domain and each model mode. Each domain has 50 examples.','','| Domain | Parent | A | B |','|---|---:|---:|---:|']
for domain in sorted(set(k.split('_')[0] for k in A['after']))+['All','Flash','Pro']:
 values=[statistics.mean(x for k,x in obj.items() if domain=='All' or k.startswith(domain+'_') or k.endswith('_'+domain.lower())) for obj in [A['before'],A['after'],B['after']]]
 lines.append('| '+domain+' | '+' | '.join(f'{n:.5f}' for n in values)+' |')
lines+=['','Both candidates use independent fresh AdamW optimizers and FP16 mixed precision. A weights examples equally. B doubles the relative weight of reasoning. Each uses a batch of eight via two microbatches. Equal time can result in different numbers of updates. Template overlap is possible. These losses do not measure free generation accuracy or Android task success.']
print('\n'.join(lines))
(dest/'comparison.md').write_text('\n'.join(lines),encoding='utf8')
