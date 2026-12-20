from pathlib import Path
from live_h import live
live('Diagnostics','Sampling per-domain gradients on the verified H checkpoint')
source=Path('train_h.py').read_text()
init=source[:source.index("torch.cuda.empty_cache();torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats()")]
init=init.replace("assert not (root/'pixi-experiment-H.pt').exists()","assert (root/'metrics-H.json').exists()").replace("torch.load(parent,map_location='cpu',weights_only=False)","torch.load(root/'pixi-experiment-H.pt',map_location='cpu',weights_only=True,mmap=True)")
import hashlib,json
root=Path('../outputs/Experiment-H')
with (root/'pixi-experiment-H.pt').open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==json.loads((root/'metrics-H.json').read_bytes())['checkpoint_sha256']
exec(init)
meter.on=False
order=J('h-order.json')
domains=collections.defaultdict(list)
for i in order:
 if len(domains[train[i][0]])<2:domains[train[i][0]].append(i)
stats={}
for d,sub in domains.items():
 opt.zero_grad(set_to_none=True)
 ids,kw=pack([train[i] for i in sub],True)
 teacher=torch.cat([cache[i] for i in sub]).cuda()
 with torch.autocast('cuda'):loss=m(ids,batch=kw,mode='masked')
 sc.scale(loss).backward()
 norm=torch.nn.utils.clip_grad_norm_(m.parameters(),float('inf')).item()/sc.get_scale()
 assert math.isfinite(norm) and math.isfinite(loss.item())
 stats[d]=dict(indices=sub,loss=loss.item(),norm=norm)
 print(d,stats[d],flush=True)
(root/'domains.json').write_text(json.dumps(stats,indent=2))
live('Diagnostics','Profiling one forward and backward pass without a weight update')
activities=[torch.profiler.ProfilerActivity.CPU]
if torch.profiler.ProfilerActivity.CUDA in torch.profiler.supported_activities():activities.append(torch.profiler.ProfilerActivity.CUDA)
print('supported',activities,flush=True)
torch.cuda.synchronize()
with torch.profiler.profile(activities=activities,record_shapes=False,with_stack=False) as profile:
 grad(batches[0])
 torch.cuda.synchronize()
profile.export_chrome_trace(str(root/'profile.json'))
events=profile.events()
gpu=[e for e in events if 'CUDA' in str(e.device_type)]
summary=dict(activities=list(map(str,activities)),gpu_events=len(gpu),cuda_us=sum(e.time_range.elapsed_us() for e in gpu),top_cpu=[dict(op=e.key,calls=e.count,self_us=e.self_cpu_time_total) for e in sorted(profile.key_averages(),key=lambda e:-e.self_cpu_time_total)[:12]])
(root/'profile-summary.json').write_text(json.dumps(summary,indent=2))
print(summary,flush=True)
