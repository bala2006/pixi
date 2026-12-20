from prepare_i import *
import html,statistics
R=J(out/'answers-I.json')
P=J(out/'test-I.json')
keys=[a+' '+b for a in 'EFGHI' for b in ('Flash','Pro')]
assert all({k:r[k] for k in t}==t for t,r in zip(P['main']+P['transfer'],R['main']+R['transfer']))
assert [len(R[g]) for g in ['main','transfer','states']]==[80,44,16]
assert all(all(k in t for k in keys) for section in ['main','transfer','states','acquisition'] for t in R[section])
s={}
for k in keys+(['I570 Flash','I570 Pro'] if 'I570 Flash' in R['main'][0] else []):
 rows=R['main']; aux=R['transfer']; seen=R['acquisition']
 def hits(items):return sum(int(t[k]['correct']) for t in items)
 def group(items):return {g:[hits([t for t in items if t['group']==g]),sum(t['group']==g for t in items)] for g in dict.fromkeys(t['group'] for t in items)}
 pairs=collections.Counter()
 for i in range(0,36,2):
  x,y=aux[i:i+2];assert x['group']==y['group']
  pairs[x['group']]+=int(x[k]['correct'] and y[k]['correct'])
 eq=[t for t in aux if t['group']=='equation']
 lhs=sum(t[k]['answer'].count('=')==1 and t[k]['answer'].split('=')[0].replace(' ','')==t['expected'].split('=')[0].replace(' ','') for t in eq)
 num=sum(bool(re.search(r'(?<![\d.])-?\d+\s*\.?$',t[k]['answer'])) and re.search(r'(?<![\d.])-?\d+\s*\.?$',t[k]['answer']).group().strip().rstrip('.')==t['expected'].split('= ')[1] for t in eq)
 episodes={f:sum(x['success'] for x in data) for f,data in R['episodes'][k].items()}
 invalid=sum(t[k]['answer'].strip().lower() not in t['prompt'].split(': ')[1].split('. Goal')[0].lower().split(', ') for t in rows[16:32])
 a=dict(total=hits(rows),android=hits(rows[:40]),general=hits(rows[40:]),main=group(rows),transfer=group(aux),both=pairs,expression=lhs,numeric=num,acquisition=group(seen),sim=episodes,invalid=invalid,constrained=sum(t[k]['choice_correct'] for t in rows[16:32]),capped=sum(t[k]['hit_limit'] for t in rows))
 a['empty_actions']=sum(not t[k]['answer'] for t in rows[:16])
 s[k]=a
 print(k,a['total'],a['android'],a['general'],a['main'],a['both'],a['sim'])
gate={};changes={}
for mode in [' Flash',' Pro']:
 g=s['I'+mode];gate[mode]={}
 for metric in ['action','logic','plan']:
  best=max(s[x+mode]['main'][metric][0] for x in 'EFGH')
  gate[mode][metric]=g['main'][metric][0]>=best+int(metric!='action')
 for arm in 'EFGH':
  diff=[int(t['I'+mode]['correct'])-int(t[arm+mode]['correct']) for t in R['main']]
  changes[arm+mode]=dict(gains=diff.count(1),losses=diff.count(-1))
save(out/'scores-I.json',dict(scores=s,gates=gate,accepted=all(all(x.values()) for x in gate.values()),changes=changes))
summary={}
for arm,source in zip('EFGHI',['c','f','g','h','i']):
 folder=out.parent if arm=='E' else out.parent/('Experiment-'+arm)
 m=J(folder/f'metrics-{arm}.json')
 order=J(arm.lower()+'-order.json');pool=J(source+'rows.json')
 assert m['train_sha256']==sha(source+'rows.json') and m['order_sha256']==sha(arm.lower()+'-order.json')
 assert len(order)==m['updates']*8==m['examples'] and m['step']==12544+m['updates']
 assert m['parent_sha256']==J(out/'metrics-I.json')['parent_sha256']
 tokens=sum(len(pool[i][2]) for i in order)
 assert tokens==m['supervised_tokens'] and sum(len(pool[i][1])+len(pool[i][2])-1 for i in order)==m['actual']
 summary[arm]=dict(seconds=m['seconds'],updates=m['updates'],step=m['step'],tokens=tokens,examples=len(order),distinct_prompts=len({tuple(pool[i][1]) for i in order}),rate=tokens/m['seconds'],allocated=m['peak_bytes']/2**30,reserved=m['reserved']/2**30,padding_pct=m['padding_fraction']*100,skips=m['skips'],oom=m['oom_retries'])
print(summary)
save(out/'throughput-I.json',summary)
h=html.escape
parts=['''<!doctype html><meta charset=utf-8><title>Pixi I • Answer comparison</title><style>body{font:16px system-ui;color:#122943;margin:3%}table{border-collapse:collapse;table-layout:fixed;width:100%}th,td{padding:12px;vertical-align:top;white-space:pre-wrap;overflow-wrap:anywhere;border:1px solid #ced9e4;text-align:left}th{background:#123651;color:white;position:sticky;top:0}td.ok{background:#d8f5e9}small{color:#48627b}select{padding:6px;font:inherit}b{color:#14534b}</style><h1>Pixi I • Flash and Pro</h1><p>Green means correct raw output. The smaller line shows a separate constrained choice. Acquisition uses H training prompts. State rows include unreached states. Episode success requires two correct choices.</p><select id="mode"><option>Flash</option><option>Pro</option></select> <select id="panel"><option>main</option><option>transfer</option><option>states</option><option>acquisition</option></select> <select id="domain"><option>All</option>''']
parts.extend('<option>'+h(d)+'</option>' for d in sorted({t['group'] for name in ('main','transfer','states','acquisition') for t in R[name]}))
parts.append('</select> <label><input type=checkbox id=diff>Only changed scores</label><p id=totals></p><table><thead><tr><th>Prompt and reference<th>E<th>F<th>G<th>H<th>I</tr></thead><tbody>')
for section in ('main','transfer','states','acquisition'):
 for i,t in enumerate(R[section]):
  for mode in ('Flash','Pro'):
   answers=[t[k+' '+mode] for k in 'EFGHI']
   vals=''.join(str(int(a['correct'])) for a in answers)
   exp=t['expected']
   parts.append(f'<tr data-panel="{section}" data-mode="{mode}" data-group="{t["group"]}" data-score="{vals}"><td>{i+1} • {t["group"]}<br>'+h(t['prompt'])+'<br><br><b>'+h(exp if isinstance(exp,str) else json.dumps(exp))+'</b></td>')
   for x in answers:parts.append('<td class="'+('ok' if x['correct'] else '')+'">'+h(x['answer'] or '(empty)')+('<br><small>Limit reached</small>' if x['hit_limit'] else '')+('<br><small>Choice • '+h(x['constrained'])+'</small>' if 'constrained' in x else '')+'</td>')
   parts.append('</tr>')
parts.append('''</tbody></table><script>const el=id=>document.getElementById(id);function show(){let n=0,c=[0,0,0,0,0];for(let r of document.querySelectorAll("tbody tr")){let d=r.dataset;r.hidden=d.panel!==el("panel").value||d.mode!==el("mode").value||(el("domain").value!="All"&&el("domain").value!=d.group)||(el("diff").checked&&new Set(d.score).size==1);if(!r.hidden){n++;c=c.map((v,i)=>v+Number(d.score[i]))}}el("totals").textContent=n+" prompts • "+c.map((x,i)=>"EFGHI"[i]+" "+x).join(" / ")}document.onchange=show;show()</script>''')
assert ''.join(parts).count('data-score=')==2*(140+len(R['acquisition']))
(out/'comparison-I.html').write_text(''.join(parts),encoding='utf8')
