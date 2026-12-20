from pathlib import Path
import json
p=Path('../outputs')
a=json.loads((p/'teacher-answers.json').read_bytes())
for k in ['Parent Flash','Parent Pro','D Flash','D Pro']:
 print(k,[i for i,t in enumerate(a) if t[k]['correct']], [i for i,t in enumerate(a) if t[k]['correct'] and t['Teacher']['correct']])
s=Path('report_d.py').read_text(encoding='utf8').split('summary={}')[0]
s=s.replace('answers-D.json','teacher-answers.json').replace('comparison-D.html','teacher-comparison.html')
s=s.replace('each row','each row').replace('Each row uses the same prompt for all three checkpoints.', 'Each row compares the same prompt across the teacher, the original Pixi model and Experiment D. Teacher scores 25/80. D Flash matches 5 of the 25 correct responses and D Pro matches 4. This overlap cannot isolate the effect of distillation.')
s=s[:s.index('<th>Original')]+"""<th>Teacher · LFM2.5-350M<th>Original · 12,544<th>Experiment D · 12,937</tr></thead><tbody>'
"""+s[s.index('for i,t in enumerate(rows):'):]
s=s.replace("[t[k+' '+mode] for k in ['Parent','A','B','C','D']]","[t['Teacher'],t['Parent '+mode],t['D '+mode]]").replace('c=[0,0,0,0,0]','c=[0,0,0]').replace('Original "+c[0]+" / A "+c[1]+" / B "+c[2]+" / C "+c[3]+" / D "+c[4]','Teacher "+c[0]+" / Original "+c[1]+" / D "+c[2]')
exec(s)
h=(p/'teacher-comparison.html').read_text(encoding='utf8')
assert h.count('data-vals=')==160 and 'c[4]' not in h
