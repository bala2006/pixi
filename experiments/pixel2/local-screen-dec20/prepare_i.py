from prepare_h import *
out=Path('../outputs/Experiment-I')
def prepare():
 old=J('crows.json');h=J('hrows.json')
 assert sha('crows.json')==J('../outputs/metrics-E.json')['train_sha256']
 assert sha('hrows.json')==J('../outputs/Experiment-H/metrics-H.json')['train_sha256']
 slots=[i for i,t in enumerate(h) if t[0] in ('age','binary','equation')]
 assert len(slots)==600
 rows=old.copy()
 for i in slots:
  assert old[i][0] in ('short','calc')
  rows[i]=h[i]
 order=J('h-schedule.json')
 selected=[rows[i] for i in order if i in slots]
 assert selected[:300]==selected[300:] and len(set(tuple(p) for d,p,y in selected))==300
 assert all(rows[i]==old[i] for i in range(len(rows)) if i not in slots)
 Path('irows.json').write_text(json.dumps(rows))
 save(out/'slots.json',slots)
 print(sha('irows.json'))
if __name__=='__main__':prepare()
