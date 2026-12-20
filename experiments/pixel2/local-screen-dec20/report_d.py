import html,json
from pathlib import Path
p=Path('../outputs')
rows=json.loads((p/'answers-D.json').read_bytes())
keys=list(rows[0])[3:]
h=html.escape
s="""<!doctype html><meta charset=utf-8><title>Pixi • generation comparison</title><style>body{font:16px system-ui;color:#142844;margin:3%}table{border-collapse:collapse;width:100%;table-layout:fixed}th{position:sticky;top:0;background:#18314d;color:white}td,th{padding:12px;text-align:left;vertical-align:top;overflow-wrap:anywhere;white-space:pre-wrap;border:1px solid #dbe2ea}td.ok{background:#daf7ed}b{color:#056652}select,button{font:inherit;padding:6px}small{color:#906012}</style><h1>Pixi • 80 fresh prompts</h1><p>Greedy decoding on RTX 4050. Green means correct. Android tasks use text only. Each row uses the same prompt for all three checkpoints. The answer key was fixed before generation.</p><p>Action JSON must match the expected object. Plans require the ordered labels. Code and instruction answers preserve case. Other short answers ignore punctuation and case. Caps are 48 tokens for actions, 32 for plans and 16 otherwise.</p><select id="mode"><option>Pro</option><option>Flash</option></select> <select id="grp"><option>All</option>"""
s+=''.join('<option>'+g+'</option>' for g in sorted(set(t['group'] for t in rows)))
s+='</select> <label><input type=checkbox id=diff>Only changed scores</label><p id=totals></p><table><thead><tr><th>Task and reference<th>Original · 12,544<th>A · 12,940<th>B · 12,990<th>C · balanced + teacher<th>D · corrected teacher and padding</tr></thead><tbody>'
for i,t in enumerate(rows):
 for mode in ['Pro','Flash']:
  results=[t[k+' '+mode] for k in ['Parent','A','B','C','D']]
  vals=''.join(str(int(r['correct'])) for r in results)
  exp=t['expected']
  s+=f'<tr data-group="{t["group"]}" data-mode="{mode}" data-vals="{vals}"><td>#{i+1} · {t["group"]}<br>'+h(t['prompt'])+'<br><br><b>'+h(exp if isinstance(exp,str) else json.dumps(exp))+'</b></td>'
  for r in results:s+='<td class="'+('ok' if r['correct'] else '')+'">'+h(r['answer'] or '(empty)')+('<br><small>Token limit reached</small>' if r['hit_limit'] else '')+'</td>'
  s+='</tr>'
s+='''</tbody></table><script>function show(){let n=0,c=[0,0,0,0,0];for(let r of document.querySelectorAll("tbody tr")){let d=r.dataset;r.hidden=d.mode!==mode.value||(grp.value!="All"&&grp.value!=d.group)||(diff.checked&&new Set(d.vals).size==1);if(!r.hidden){n++;c=c.map((v,i)=>v+Number(d.vals[i]))}}totals.textContent=n+" prompts • Correct answers — Original "+c[0]+" / A "+c[1]+" / B "+c[2]+" / C "+c[3]+" / D "+c[4]}document.onchange=show;show()</script>'''
(p/'comparison-D.html').write_text(s,encoding='utf8')

summary={}
for k in keys:
 hits=[int(t[k]['correct']) for t in rows]
 def parse(x):
  try:return json.loads(x).get('action')
  except Exception:return None
 summary[k]=dict(total=sum(hits),android=sum(hits[:40]),decision_plan=sum(hits[16:40]),general=sum(hits[40:]),actions=sum(hits[:16]),screen=sum(hits[16:32]),plan=sum(hits[32:40]),right_action_type=sum(parse(t[k]['answer'])==t['expected']['action'] for t in rows[:16]),click_prefix=sum(t[k]['answer'].startswith('{"action": "click"') for t in rows[:16]),reading=sum(hits[40:48]),math=sum(hits[48:56]),logic=sum(hits[56:64]),code=sum(hits[64:72]),instruction=sum(hits[72:]),truncated=sum(t[k]['hit_limit'] for t in rows))
 print(k,summary[k])
gates={}
for mode in [' Pro',' Flash']:
 gates[mode.strip()]={metric:summary['D'+mode][metric]>=max(summary[x+mode][metric] for x in ['Parent','A','B','C'])+delta for metric,delta in [('total',1),('decision_plan',1),('general',0)]}
passed=all(all(x.values()) for x in gates.values())
print('gate',passed,gates)
(p/'scores-D.json').write_text(json.dumps(dict(scores=summary,criteria='In each mode, exceed the best prior total and combined screen + plan score, and match or exceed the best prior general score.',gates=gates,accepted=passed),indent=2))
