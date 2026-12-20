import json,hashlib,zipfile
from pathlib import Path
o=Path('../outputs')
D,E=[json.loads((o/('metrics-'+k+'.json')).read_bytes()) for k in 'DE']
rows=json.loads(Path('crows.json').read_bytes())
order=json.loads(Path('e-order.json').read_bytes())
assert D['parent_sha256']==E['parent_sha256'] and D['train_sha256']==E['train_sha256']
assert sum(len(rows[i][2]) for i in order)==E['supervised_tokens']
assert len(order)==E['examples'] and len(set(order))==E['unique']
assert hashlib.sha256(Path('e-order.json').read_bytes()).hexdigest()==E['order_sha256']
data={}
for k,m in zip('DE',[D,E]):
 L=[len(p)+len(y)-1 for d,p,y in rows[:m['examples']]]
 data[k]=dict(seconds=m['seconds'],updates=m['updates'],examples=m['examples'],unique=m.get('unique',m['examples']),tokens=m['supervised_tokens'],tokens_per_sec=m['supervised_tokens']/m['seconds'],examples_per_sec=m['examples']/m['seconds'],allocated_GiB=m['peak_bytes']/2**30,padding=m.get('padding_fraction',1-sum(L)/sum(max(L[i:i+4])*4 for i in range(0,len(L),4))),skips=m['skips'])
print(data)
(o/'throughput-E.json').write_text(json.dumps(data,indent=2))
with zipfile.ZipFile(o/'experiment-E-scripts.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ['bench_e.py','bench_e_full.log','train_d.py','train_e.py','train_e.log','freeze_e.py','score_e.py','report_e.py','compare_e.py','fast_e.py','curriculum_e.py','e-order.json','crows.json','teach_d.py','sources.md','teacher/LICENSE','dsrc/pixel2/model.py','dsrc/pixel2/training/lab_candidates.py']:z.write(f)
 z.write(o/'test-E.json','test-E.json')
 z.writestr('README.md','''Pixi E • Run from the existing work directory with the isolated cuda Python. Reuse Experiment D dependencies, corrected teacher cache teach_d.pt, tokens.json, dsrc, original Pixi checkout and parent checkpoint. The test panel and metrics belong in ../outputs. train_e.py writes a new E checkpoint. score_e.py uses unchanged reference inference for D and E. report_e.py builds HTML and scores. compare_e.py checks and packages results. Preserve existing outputs before rerunning. The teacher weights, base checkpoint and runtime are external. Exported model keys follow the standard reference format. The packed optimizer state requires E training layout. Training uses a fixed skill priority schedule with length windows of 96, not an online sampler. In the benchmark, six batches were compared without optimizer steps. GPU batched routing uses full expert capacity, trading memory for reduced host overhead. No custom sparse kernels or reduced-precision optimizer state. New test items use familiar task formats. Scores are strict reference matches, not on-device Android execution.''')
