from prepare_i import *
orig=J('answers_i_initial.json')
cur=J(out/'answers-I.json')
assert len(orig['episodes'])==8
def valid(s):
 try:
  z=json.loads(s)
  return isinstance(z,dict) and z.get('action') in ['click','scroll','open_app','long_press']
 except ValueError:return False
res={}
for key in cur['episodes']:
 rows=cur['main'][:16]
 res[key]=dict(json_action_objects=sum(valid(t[key]['answer']) for t in rows),empty=sum(not t[key]['answer'] for t in rows),tab_stop=sum(t[key]['ids']==[707] and t[key]['stop']==7 for t in rows),early_stop=sum(not t[key]['ids'] for t in rows),capped=sum(t[key]['hit_limit'] for t in rows))
print(res)
diff=[]
for name in ('main','states','transfer','acquisition'):
 for i,(x,y) in enumerate(zip(orig[name],cur[name])):
  assert x['prompt']==y['prompt']
  for key in orig['episodes']:
   if x[key]!=y[key]:diff.append(dict(section=name,id=i+1,key=key,initial=x[key],replay=y[key]))
print('differences',len(diff))
save(out/'diagnostic-I.json',dict(action_audit=res,replay_changes=diff))
