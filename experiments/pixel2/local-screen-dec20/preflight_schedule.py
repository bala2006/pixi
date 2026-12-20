import random,math,collections,torch
class Scheduler:
 def __init__(self,train,cache):
  self.rows=train;self.r=random.Random(451);self.loss={};self.count=collections.Counter();self.updates=[]
  self.quality=[];self.first=[];self.el=[]
  self.groups=collections.defaultdict(list)
  for i,(d,p,y) in enumerate(train):
   u=cache[i][:,0];ok=(u[:,0].long()==torch.tensor(y))&(u[:,0,1]>=.5)
   self.first.append(int(ok[0]));self.el.append(int(ok.sum()))
   self.quality.append(.6*int(ok[0])+.4*float(ok.float().mean()))
   self.groups[d].append(i)
  self.baseline={k:sum(self.first[i] for i in v)/len(v) for k,v in self.groups.items()}
  self.start()
 def start(self):
  self.queues={k:sorted(v,key=lambda i:self.r.random()+.35*self.quality[i]) for k,v in self.groups.items()}
 def observe(self,domains,losses):
  for d,x in zip(domains,losses):
   self.loss[d]=.9*self.loss.get(d,x)+.1*x
 def window(self):
  priority={'calc':1.25,'arithmetic':1.3,'python':1.25,'extract':1.25,'intent':1.35,'launch':.6,'candidate':.8,'scroll':2,'click':1.8,'long_press':1.8,'open_app':1.5}
  if sum(map(len,self.queues.values()))<96:self.start()
  b=[]
  for _ in range(96):
   active=[d for d,v in self.queues.items() if v]
   w=[len(self.queues[d])*priority.get(d,1)*min(1.6,max(.65,self.loss.get(d,2)**.5/1.4)) for d in active]
   d=self.r.choices(active,w)[0];b.append(self.queues[d].pop())
  b.sort(key=lambda i:len(self.rows[i][1])+len(self.rows[i][2]))
  batches=[b[i:i+8] for i in range(0,len(b),8)];self.r.shuffle(batches)
  return batches
def store_inputs(train,cache):
 p=[];labels=[];weights=[];begin=[0]
 for d,x,y in train:
  p.append(torch.tensor((x+y)[:-1]));labels.extend(y)
  ws=[1.]*len(y);ws[0]=2.
  if d in ['open_app','launch','long_press','click','scroll']:
   for j in range(3,len(y)-2):ws[j]=2.
  ws[-1]=.25
  total=sum(ws);weights.extend(z/total for z in ws);begin.append(len(labels))
 data=torch.nn.utils.rnn.pad_sequence(p,batch_first=True).cuda()
 targets=torch.tensor(labels,device='cuda')
 scales=torch.tensor(weights,device='cuda')
 scores=torch.cat(cache).cuda()
 def get(sub):
  n=max(len(p[i]) for i in sub)
  pos=[];sel=[];length=[]
  for j,i in enumerate(sub):
   d,x,y=train[i]
   pos.extend(range(j*n+len(x)-1,j*n+len(x)-1+len(y)))
   sel.extend(range(begin[i],begin[i+1]));length.append(len(p[i]))
  args=torch.tensor(sub+length+pos+sel,dtype=torch.long,pin_memory=True).cuda(non_blocking=True)
  ix,ln,idx,s=args.split([len(sub),len(sub),len(pos),len(sel)])
  return data.index_select(0,ix)[:,:n].contiguous(),dict(index=idx,valid=torch.arange(n,device='cuda')[None,:]<ln[:,None],targets=targets.index_select(0,s),weights=scales.index_select(0,s)/len(sub)),scores.index_select(0,s)
 return get
