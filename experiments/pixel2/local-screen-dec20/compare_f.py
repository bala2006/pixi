import hashlib,json,zipfile,statistics,collections
from pathlib import Path
def J(f):return json.loads(Path(f).read_bytes())
out=Path('../outputs');dest=out/'Experiment-F'
summary={}
for arm,folder,source in [('E',out,'crows'),('F',dest,'frows')]:
 m=J(folder/f'metrics-{arm}.json')
 pool=J(source+'.json');order=J(arm.lower()+'-order.json')
 assert hashlib.sha256(Path(source+'.json').read_bytes()).hexdigest()==m['train_sha256']
 assert hashlib.sha256(Path(arm.lower()+'-order.json').read_bytes()).hexdigest()==m['order_sha256']
 assert len(set(order))==m['unique'] and m['examples']==len(order)
 assert sum(len(pool[i][2]) for i in order)==m['supervised_tokens']
 assert sum(len(pool[i][1])+len(pool[i][2])-1 for i in order)==m['actual']
 assert m['step']==12544+m['updates']
 summary[arm]=dict(checkpoint=m['step'],seconds=m['seconds'],updates=m['updates'],examples=len(order),unique=m['unique'],tokens=m['supervised_tokens'],tokens_per_second=m['supervised_tokens']/m['seconds'],examples_per_second=len(order)/m['seconds'],seconds_per_update=m['seconds']/m['updates'],answer_tokens_per_example=m['supervised_tokens']/len(order),allocated_GiB=m['peak_bytes']/2**30,reserved_GiB=m['reserved']/2**30,padding_pct=100*m['padding_fraction'],oom=m['oom_retries'],skips=m['skips'],first_teacher_pct=100*m['first_kd']/len(order))
assert J(out/'metrics-E.json')['parent_sha256']==J(dest/'metrics-F.json')['parent_sha256']
(dest/'throughput-F.json').write_text(json.dumps(summary,indent=2))
print(summary)
answers=J(dest/'answers-F.json')
scores=J(dest/'scores-F.json')
assert len(answers)==80 and all(len(r)==7 for r in answers)
for a in 'EF':
 for mode in [' Flash',' Pro']:
  key=a+mode
  assert sum(r[key]['correct'] for r in answers)==scores['scores'][key]['total']
assert (dest/'comparison-F.html').read_text(encoding='utf8').count('data-vals=')==160
for mode in [' Flash',' Pro']:
 print(mode,collections.Counter((r['E'+mode]['correct'],r['F'+mode]['correct']) for r in answers))
teacher=J(dest/'teacher-F.json')
for d in dict.fromkeys(t['group'] for t in teacher):
 print(d,sum(t['Teacher']['correct'] for t in teacher if t['group']==d))
with zipfile.ZipFile(dest/'experiment-F-scripts.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ['fast_f.py','loss_f.py','schedule_f.py','curriculum_e.py','lessons_f.py','teach_f.py','train_f.py','bench_f.py','train_d.py','score_f.py','teacher_f.py','candidates_f.py','report_f.py','compare_f.py','freeze_f.py','dashboard_f.py','live_f.py','sources.md','teacher/LICENSE','f-order.json','frows.json','dsrc/pixel2/model.py','dsrc/pixel2/training/lab_candidates.py','bench_f.log','train_f.log','score_f.log','teacher_f.log','candidates_f.log','teach_f.log']:
  z.write(f)
 z.write(dest/'test-F.json','test-F.json')
 z.writestr('README.md','Experiment F supplement. Keep private. Uses the existing work directory, previous dataset and parent, reference code, isolated CUDA environment and locally verified LiquidAI teacher. Start dashboard_f.py in a separate visible console. Run lessons_f.py, teach_f.py, freeze_f.py, train_f.py, score_f.py, report_f.py, teacher_f.py, candidates_f.py then compare_f.py. Use an empty outputs/Experiment-F directory in a private copy to avoid replacing the original. The data order and input pool are included. Optimizer state expects F packed matrices. See the GitHub run record for details.')
with zipfile.ZipFile(dest/'experiment-F-scripts.zip') as z:assert z.testzip() is None
