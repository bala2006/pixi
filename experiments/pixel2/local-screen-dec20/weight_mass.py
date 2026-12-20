from prepare_h import *
from collections import Counter
rows=J('hrows.json');old=J('crows.json');order=J('h-order.json')
assert sha('hrows.json')==J(out/'metrics-H.json')['train_sha256']
assert order==J('e-order.json')[:len(order)]
actions={'open_app','click','scroll','long_press'}
def weights(d,y,mask,bonus):
 w=[1.]*len(y)
 assert y[-2:]==[7,708]
 if mask:w[-1]=0.
 if bonus and d in {'age','equation','binary','path','screen'}:
  w[0]=2.
  if d=='equation':w[-3]=2.
 den=sum(w)
 return [x/den for x in w]
def summary(pool,mask,bonus):
 sums=Counter()
 for i in order:
  d,p,y=pool[i]
  w=weights(d,y,mask,bonus)
  assert abs(sum(w)-1)<1e-6
  if d in actions:
   assert pool[i]==old[i] and y[0]==38685
   sums['action_opening']+=w[0];sums['actions']+=1
  if d in {'age','binary','equation','path','screen'}:sums['lesson_opening']+=w[0]
  sums['opening']+=w[0];sums['stop']+=w[-2];sums['newline']+=w[-1]
  sums['tab']+=sum(z for k,z in zip(y,w) if k==707)
 return {k:round(100*v/len(order),5) for k,v in sums.items()}
if __name__=='__main__':
 results={name:summary(rows,m,b) for name,m,b in [('uniform',0,0),('newline_only',1,0),('bonus_only',0,1),('H',1,1)]}
 results['original_E_slots']=summary(old,0,0)
 for k,v in results.items():print(k,v)
 print('tab starts',sum(rows[i][2][0]==707 for i in order))
 save('weight_mass.json',results)
