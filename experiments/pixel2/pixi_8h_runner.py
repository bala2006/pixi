"""Pixi guarded production continuation, eight-hour wall clock. Exact replay and verified release gates."""
import argparse,json,os,signal,subprocess,sys,time,shutil
from pathlib import Path
from datetime import datetime,timezone
from lab_runner import prepare,case,changed,safe_result
from pixel2.research.recorder import atomic_json
from pixel2.research.flat_release import publish,INTERVAL
from pixel2.quality_guard import retention_failures
from pixel2.research.parent_quality import validate_parent_quality

DATA_SHA="710763ca0bd2e9934a7cb4d4df7e6d3aacc2bcf8d6b6c4d52c4fb8df4e9a0379"
MANIFEST_SHA="5c6558072e84ae45970d6a040b3fd73a18d1254c8521f2d8c3351816ae273588"
DATASET="sekhar826/pixi-2-guarded-production-12544-dec20"
ARCHIVED_PARENT="{\"quality\":{\"stage\":\"live_segment_complete\",\"step\":12544,\"updates\":63,\"supervised_tokens\":225649,\"training_seconds\":115.12781552399974,\"supervised_tps\":1959.9868109454471,\"domain_tokens\":{\"fineweb\":46119,\"story\":37445,\"qa\":3628,\"math\":46505,\"science\":41692,\"code\":47488,\"reasoning\":2772},\"peak_memory\":[{\"rank\":0,\"allocated_gib\":5.063795566558838,\"reserved_gib\":5.23828125},{\"rank\":1,\"allocated_gib\":5.06143856048584,\"reserved_gib\":5.265625}],\"retention_pass\":true,\"natural_retries\":0,\"model_sha256\":\"279e4d9e8fa6f53b567f4decc34e3279b7e89e76a48b23f31dfc0299b06ef3fc\",\"live_exact_replay_pass\":true,\"external_parent_sha256\":\"5efde21f2aecf88cd3df7f3cf2fa17da157fadd29cd61d887ee6ffa29b1152cd\",\"production_authorized\":true,\"source_offsets\":{\"fineweb\":579,\"story\":2557,\"qa\":2904,\"math\":420,\"science\":1930,\"code\":473,\"reasoning\":10974},\"checkpoint\":{\"file\":\"checkpoint-step-000000012544-dec7f817eb66.pt\",\"sha256\":\"dec7f817eb66c83ab0f4040c7a536858eca23873f02561fdad86840404832277\",\"step\":12544,\"total_tokens\":48750546,\"bytes\":1945637195,\"parent_sha256\":null,\"identity_sha256\":\"762c4154bd6e08fd9cf6469932a7c4f6b333a765e0ba1a766f728c3c35fe8ae6\"},\"purpose\":\"guarded\",\"retention_failures\":[],\"qa_panel\":{\"flash\":{\"em\":{\"before\":0.10546875,\"after\":0.125,\"drop\":-0.01953125,\"lower_95_one_sided\":-0.05166015625,\"failed\":false},\"f1\":{\"before\":0.15644700351731602,\"after\":0.19785494453463204,\"drop\":-0.04140794101731601,\"lower_95_one_sided\":-0.0761846607781707,\"failed\":false},\"ppl\":{\"before\":10.92321280176532,\"after\":8.47187232552517,\"ratio\":0.7755842973375028}},\"pro\":{\"em\":{\"before\":0.1015625,\"after\":0.1328125,\"drop\":-0.03125,\"lower_95_one_sided\":-0.06262672680731582,\"failed\":false},\"f1\":{\"before\":0.14997688943001444,\"after\":0.21063818993506495,\"drop\":-0.0606613005050505,\"lower_95_one_sided\":-0.0943596772560436,\"failed\":false},\"ppl\":{\"before\":10.734241891991271,\"after\":8.152360427012598,\"ratio\":0.7594723976823186}}},\"reference_updates\":1,\"qa_rehearsal_rows\":378},\"refs\":[{\"step\":12545,\"rows\":[[{\"domain\":\"math\",\"sha\":\"0de889c79ab18c5ee68ed18d159c6a2462e3451ec5d2720abc2c51a802d5517d\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"qa\",\"sha\":\"cc06b7a18bf93cd954199b92aaf34810a9288ae17fcce119b395f8c77289d8d7\",\"start\":104,\"origin\":\"qa_fresh\"},{\"domain\":\"qa\",\"sha\":\"05ecd0ccab522d5058760109dbf1e8f75830d601133f802b02a6fd9d361f17cc\",\"start\":118,\"origin\":\"qa_rehearsal\"},{\"domain\":\"story\",\"sha\":\"91ce36533520d7aeded7ec14bf4bce94affb6dec0878376f1e4da9bc6ebef41d\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"fineweb\",\"sha\":\"0fe671093a9533503cf764319c394accc07b7c27d9a25e6ef816a627951ecdcc\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"code\",\"sha\":\"3cb1fed87e1d93a8b2bf695107ed0c04f1cc572bbd017c8d03d5d200df6ee21e\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"math\",\"sha\":\"c82362bc7cfcfc4d972742774ddd99cde1778ea61727e2f7bc28de16f67a9de4\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"science\",\"sha\":\"03e400fa482bc3d92326d72db4220b67d115883d09ed3faa3e864c652d39eba3\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"reasoning\",\"sha\":\"83fa6f875e4e6a8fe4ae895fb2f3a628444dbdd423c1b229c52553285eccdefe\",\"start\":79,\"origin\":\"fresh\"},{\"domain\":\"story\",\"sha\":\"b06c26a087325fcdd09c404c121f61d6f029056f6f0c48ab1bc3a33dcc45e272\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"qa\",\"sha\":\"dc074bceb9041f457d30b96fcceb23c2397c374811a17201b8d4f4ffdbc0e7d8\",\"start\":90,\"origin\":\"qa_fresh\"},{\"domain\":\"reasoning\",\"sha\":\"2ea1fb2cf0ae9dc6a7b5e152e86528a7273a55dbe189e9f1247643b0bdd4b1b9\",\"start\":79,\"origin\":\"fresh\"},{\"domain\":\"reasoning\",\"sha\":\"6073aee10d90b81799db38a57b4113262d0082d0fe4fdf38c28934993d983a8a\",\"start\":90,\"origin\":\"fresh\"},{\"domain\":\"science\",\"sha\":\"5a6d4c7d61d82c455f8a9e8e8e5506f31616f8185cadfc03af1c04aac25530fc\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"science\",\"sha\":\"3ecb483bc5e6356485c8e1674e79739cb5add775021c4495e6dc5ae696a1aa6a\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"fineweb\",\"sha\":\"0775ed4a7917037f1a9e8343943e23447df42dc744c0b9262e1252d3f0031d52\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"story\",\"sha\":\"9e1067a05e2852b16658b53a15bb2949dfbee476b78e812fb844387f68479b7d\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"code\",\"sha\":\"e1f86100e9350220ff25d7d3f77a668e2e8b771a7d4add5f1f4556b769ffc09d\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"code\",\"sha\":\"4862ec8fe26ba90428de01f9d98b1e469f33628447be4f3a0dd8d2082e2d8639\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"qa\",\"sha\":\"361553f7c3aa52cc7f76ec8a3f4e0fb5d1fdb9969c0845ab272ff90d72a0d3a4\",\"start\":61,\"origin\":\"qa_rehearsal\"},{\"domain\":\"reasoning\",\"sha\":\"c324ab4d8c082cfc8448869082da8b7d74b287bbfcd1a54ad0bcd9546edaca06\",\"start\":101,\"origin\":\"fresh\"},{\"domain\":\"math\",\"sha\":\"9116beded8a281c398cfa1ae428471832e4ac07233b389a10c0a315a9b2fd2dd\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"fineweb\",\"sha\":\"5255b6134833bd5142103639dbeb429bef80a655f7b53016b904862120af9fb4\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"qa\",\"sha\":\"0d83c65c42170225079e39de454bf18a87973bf655a56aed63034914c038fd18\",\"start\":100,\"origin\":\"qa_rehearsal\"}],[{\"domain\":\"story\",\"sha\":\"26c5f740529a4d293d025acf351ebaa80e5528b649378d15436dd75388921750\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"code\",\"sha\":\"ec7024b435418bc8846923cd9d83ebf4229987add397e033ed7650ac5f82e355\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"reasoning\",\"sha\":\"311874fae4d157c62b6c1777a3d9ae1b25230c22b6c44078dd4fd691992ead31\",\"start\":100,\"origin\":\"fresh\"},{\"domain\":\"qa\",\"sha\":\"cad1a3b6551ecbe3440d6e5a5aa74aad736c0c72d74eb21ea8b8aeaacdeef562\",\"start\":108,\"origin\":\"qa_fresh\"},{\"domain\":\"science\",\"sha\":\"0972993bba607bbc15ec62de144b7da79b279aa983b645d077c27af4589bb9f3\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"qa\",\"sha\":\"5a16cd4432d4c83b08b096540ffe7f722a48e9d4da914f93f39eb97e148bc933\",\"start\":87,\"origin\":\"qa_rehearsal\"},{\"domain\":\"code\",\"sha\":\"02534b07935fa97675491e2e52edd458d9f7cc49c76b0c5b7861d61de155dc49\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"science\",\"sha\":\"c21dbc54935cf534317940f228fd8b1b6e8ca8854db4d1ae7c41337deed0feba\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"fineweb\",\"sha\":\"d74c16a8256963c9036e4a934436b4240cba33d1fd8d320dd6b033c453d29f76\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"qa\",\"sha\":\"882c278a228402bf85d7381aa9f62cd1220707f505890a2719bbc11fbdcfd445\",\"start\":109,\"origin\":\"qa_rehearsal\"},{\"domain\":\"story\",\"sha\":\"0af1a439ff258a6b937bb3c8c56546d70a070a2db2c41887ba5b9c96d7805ac4\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"reasoning\",\"sha\":\"e4b31105fa18131caae9d210b79306dc3cc325c01766e692a648ff130798e174\",\"start\":101,\"origin\":\"fresh\"},{\"domain\":\"reasoning\",\"sha\":\"74a79cf1fde3abaf5aa85c24caee13c272d3526691f4370dc51afac4cdb83448\",\"start\":102,\"origin\":\"fresh\"},{\"domain\":\"qa\",\"sha\":\"b499bcac45365fda159e65fb75d4a6356c1df767cc9736e9eadda3db3dc1e830\",\"start\":105,\"origin\":\"qa_fresh\"},{\"domain\":\"math\",\"sha\":\"db08ab790385d18bb36291467fd238d087eec3138d10ba801225a00c86d437f1\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"fineweb\",\"sha\":\"310b460f37627fe93a2e94f2620592d3747f16d2bfb7d38aac20d48827ac8e55\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"math\",\"sha\":\"47f1d2c8dbae2240e095c5e4b03eee394ca920a7e3976a1b26f518ed0454d353\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"math\",\"sha\":\"a0a75b5076f8f27e757b47867804d819c32eb7a08f752fc55c3cc0953f39f006\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"story\",\"sha\":\"141a6dedcd766908cf67a7213a5a760a383f8f98ae0d604e761d22ca3cc337df\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"code\",\"sha\":\"aabfe2e3709d718be440970a35a3ffd071a75c1c31db244bbc95d6cfbf4735cf\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"science\",\"sha\":\"3c39313e26c64dbb9d0063745a1747f80447c150a29b2e42974deb57fd1bfb77\",\"start\":0,\"origin\":\"fresh\"},{\"domain\":\"reasoning\",\"sha\":\"f2a1df7634d7305c4870ecb8ddaf34bbb29acb33b226cce5641abbc32ee12465\",\"start\":101,\"origin\":\"fresh\"},{\"domain\":\"qa\",\"sha\":\"5c8bfd0117517b8f4a96a159d68211185ec014e1e09c9b7c88f0255ffaeff68c\",\"start\":110,\"origin\":\"qa_rehearsal\"},{\"domain\":\"fineweb\",\"sha\":\"69d6e8605ab9144ac4fad86a736002af39c929ee5e77db30cdcd661bf3788eeb\",\"start\":0,\"origin\":\"fresh\"}]],\"loss\":3.3077621459960938,\"grad_norm\":2.3638172149658203,\"model_sha256\":\"08fdc94566738d3ff09c5cb9bbb1c21dd9022c76f3e992c0ac51b44fcf958e36\",\"optimizer\":[\"96474babcba2e0400614551260b33c719e93efbf838ef7bc7a37f78f3d0b4780\",\"96474babcba2e0400614551260b33c719e93efbf838ef7bc7a37f78f3d0b4780\"],\"scheduler\":\"cd64bca54f2b6084b1a693edc25c327d5462d582d32483ab5b7404d8da059810\",\"scaler\":\"25ca04cd2d5d8b92fdd72b93ae33ba4426cb0ce1d8877a60c6cfcce392c2637f\",\"rng\":[\"de5c979dee786f21a2343f4e4477219ac2923f9e5bf0256181db08b184ed7281\",\"d5a9cfa35e7391e2b03381c1df2430fb91a0343d723d2ec0ff6dff60146c27d9\"],\"cursor_sha256\":\"17f43c14b63c69400da7ff6ab54ae0e2577716d9faa1bba5113a37947c05cbdb\",\"lr\":0.00005}],\"inputs\":{\"parent\":\"/kaggle/input/datasets/sekhar826/pixel-2-session1-ce-checkpoints/checkpoint-step-000000011886-2b25421bccdf.pt\",\"parent_sha256\":\"2b25421bccdfdc91e426d6f73cc82c8a03db7284b3e485ceb2f8541156bde952\",\"data\":\"/kaggle/input/notebooks/sekhar826/pixel-2-balanced-ddp-smoke-v2/pixel2-balanced-ddp-smoke/prepared.json\",\"data_sha256\":\"710763ca0bd2e9934a7cb4d4df7e6d3aacc2bcf8d6b6c4d52c4fb8df4e9a0379\",\"manifest_sha256\":\"5c6558072e84ae45970d6a040b3fd73a18d1254c8521f2d8c3351816ae273588\",\"source\":\"150d15c89d711e5bf42d3fdd6bafedafd23f85dc\",\"pool_counts\":{\"fineweb\":512,\"story\":512,\"qa\":3600,\"math\":512,\"science\":512,\"code\":512,\"reasoning\":512},\"held\":272,\"scope\":\"Full parent SHA and prepared manifest row hashes; prepared whole-file SHA recorded, not independently pinned\",\"training_source\":\"83aeda040943fdb3e47528c14579233966a20c9b\"}}"

def emit(stage,**kw):print(json.dumps(dict(stage=stage,**kw),allow_nan=False),flush=True)
def matched_updates(batch):
    if 1344%(2*batch):raise ValueError("Incompatible matched-data batch")
    return 1344//(2*batch)
def next_deadline(start,last,end):
    # Both notebook-clock boundaries and elapsed time from last verified release.
    return min(end,(start if last is None else last)+INTERVAL)
def run():
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);p.add_argument("--seconds",type=int,default=28560);a=p.parse_args()
    if not 900<=a.seconds<=28560:raise ValueError("Guarded session budget")
    root=Path(a.output);root.mkdir(parents=True,exist_ok=False)
    start=float(os.environ.get("PIXEL_NOTEBOOK_START",str(time.monotonic())));end=start+a.seconds
    work=Path("/tmp/pixel2-qualification-releases");work.mkdir(exist_ok=False)
    source=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    inputs=prepare(root,source,min(start+800,end))
    inp=json.loads(inputs.read_text())
    if inp["data_sha256"]!=DATA_SHA or inp["manifest_sha256"]!=MANIFEST_SHA:raise ValueError("Prepared pool differs from measured V2")
    parent=dict(step=11886,dataset="sekhar826/pixel-2-session1-ce-checkpoints/3",sha256=inp["parent_sha256"],kind="previously durable parent, bytes reverified this run")
    seq=0;last=None;receipts=[];attempts=[];reports=[];checkpoint=None
    def release():
        nonlocal seq,last
        due=next_deadline(start,last,end-30)
        if due-time.monotonic()<20:raise TimeoutError("No safe release budget")
        seq+=1
        emit("release_start",sequence=seq,due_elapsed_s=due-start,has_candidate=bool(checkpoint))
        receipt,remote=publish(root,work,DATASET,seq,parent,due,checkpoint)
        last=receipt["verified_monotonic"];receipts.append(receipt)
        emit("release_verified",sequence=seq,elapsed_s=last-start,verification=receipt["verification"],checkpoint_kind=receipt["checkpoint_kind"],sha256=receipt["checkpoint_sha256"],publication_seconds=receipt["publication_seconds"],parts=receipt["parts"],download_attempts=receipt["download_attempts"])
        return remote
    def launch(cfg,kind,deadline,cap=100,resume=None,expected=None):
        d=root/(cfg["id"]+"-"+kind);d.mkdir(exist_ok=False)
        budget=min(cap,int(deadline-time.monotonic()))
        rec=dict(case=cfg,kind=kind,budget_s=budget,state="NOT_RUN")
        attempts.append(rec);atomic_json(root/"attempts.json",attempts)
        if budget<35:rec["reason"]="release_or_session_deadline";atomic_json(root/"attempts.json",attempts);return None,d
        if kind!="live":raise ValueError("V13 launcher is live-only")
        env=dict(os.environ,OMP_NUM_THREADS="1",TOKENIZERS_PARALLELISM="false",TORCH_NCCL_ASYNC_ERROR_HANDLING="1")
        if cfg.get("deterministic"):env["CUBLAS_WORKSPACE_CONFIG"]=":4096:8"
        if cfg.get("allocator"):env["PYTORCH_CUDA_ALLOC_CONF"]=cfg["allocator"]
        cmd=[sys.executable,"-u",str(Path(__file__).with_name("guarded_v4_rank_launcher.py")),"--inputs",str(inputs),"--case",json.dumps(cfg),"--output",str(d)]
        if kind in ("parity","profile"):cmd+=["--"+kind]
        if kind in ("quality","replay","live"):cmd+=["--seconds",str(budget-5)]
        if resume:cmd+=["--resume",str(resume)]
        if expected:cmd+=["--expected",str(expected)]
        rec["state"]="RUNNING";atomic_json(root/"attempts.json",attempts)
        emit("case_start",case=cfg,kind=kind,budget_s=budget)
        log=d/"execution.log.txt";t=time.monotonic();offset=0;heartbeat=t;next_gpu=t;proc=None
        try:
            with log.open("wb") as f:proc=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,env=env,start_new_session=True)
            while True:
                now=time.monotonic()
                with log.open("rb") as f:f.seek(offset);chunk=f.read(262144);offset=f.tell()
                if chunk:heartbeat=now;print(chunk.decode("utf-8",errors="replace"),end="",flush=True)
                rc=proc.poll()
                if rc is not None:
                    with log.open("rb") as f:f.seek(offset);print(f.read().decode("utf-8",errors="replace"),end="",flush=True)
                    rec["returncode"]=rc
                    if rc:raise RuntimeError("worker exit "+str(rc))
                    break
                if now-t>=budget or now>=deadline:raise TimeoutError("case deadline")
                if now-heartbeat>110:raise TimeoutError("case heartbeat")
                if now>=next_gpu:
                    try:
                        sample=subprocess.check_output(["nvidia-smi","--query-gpu=index,name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw","--format=csv,noheader,nounits"],text=True,timeout=4)
                        with (d/"gpu-telemetry.jsonl").open("a") as f:f.write(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),elapsed_s=now-t,raw_csv=sample))+"\n")
                    except (OSError,subprocess.SubprocessError):pass
                    next_gpu=now+5
                time.sleep(.25)
            file=d/{"benchmark":"result.json","parity":"parity.json","profile":"result.json","quality":"quality-summary.json","live":"quality-summary.json","replay":"replay.json"}[kind]
            result=json.loads(file.read_text())
            # A successful exit must be observed by the direct launcher, not inferred from a marker inside Python.
            records=[]
            for line in log.read_text(errors="replace").splitlines():
                try:records.append(json.loads(line))
                except ValueError:pass
            if not any(isinstance(x,dict) and x.get("stage")=="rank_processes_exited" and x.get("returncodes")==[0,0] for x in records):raise RuntimeError("Missing actual rank process exit confirmation")
            rec.update(state="COMPLETE",result=str(file.relative_to(root)),rank_returncodes=[0,0])
            return result,d
        except (OSError,RuntimeError,TimeoutError,ValueError) as exc:
            rec.update(state="FAILED",reason=str(exc));emit("case_failed",case=cfg["id"],kind=kind,reason=str(exc))
            return None,d
        finally:
            if proc is not None:
                try:os.killpg(proc.pid,signal.SIGTERM)
                except ProcessLookupError:pass
                try:proc.wait(timeout=3)
                except subprocess.TimeoutExpired:pass
                try:os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                proc.wait(timeout=3)
            rec["elapsed_s"]=time.monotonic()-t;atomic_json(root/"attempts.json",attempts)
    def summary(state,**kw):
        atomic_json(root/"summary.json",dict(state=state,source=source,attempts=len(attempts),receipts=receipts,production_authorized=True,scope="guarded segmented foundation; no unconditional promotion",**kw))
    try:
        prior=json.loads(ARCHIVED_PARENT)
        from pixel2.research.flat_release import verify, safe_cli, HEADER
        from pixel2.persistent_checkpoint import load_latest
        from pixel2.evaluation.qa_panel import panel_sha
        import tarfile
        accepted=prior["quality"]; refs=prior["refs"]
        step=12544; sha=accepted["checkpoint"]["sha256"]; version=5
        parent_ref="sekhar826/pixel-2-guarded-cont-12296-20261217/5"
        training_source="83aeda040943fdb3e47528c14579233966a20c9b"
        for k in ("parent_sha256","data_sha256","manifest_sha256"):
            if prior["inputs"][k]!=inp[k]:raise ValueError("DEC17_V5 input identity mismatch: "+k)
        inp["training_source"]=training_source
        atomic_json(inputs,inp)
        old=work/"v25";old.mkdir()
        remote=None
        for path in sorted(Path("/kaggle/input").rglob("release-manifest.json")):
            try:m=json.loads(path.read_text())
            except (OSError,ValueError):continue
            if m.get("sequence")==version and m.get("checkpoint_sha256")==sha:
                remote=path.parent
                break
        if remote is None:
            remote=old/"download";remote.mkdir()
            safe_cli(["datasets","download","-d",parent_ref,"-p",str(remote),"--unzip","-o"],min(start+690,end-180),260)
        manifest=json.loads((remote/"release-manifest.json").read_text())
        if manifest.get("checkpoint_kind")!="candidate" or manifest.get("sequence")!=version or manifest.get("checkpoint_sha256")!=sha or manifest.get("checkpoint_bytes")!=accepted["checkpoint"]["bytes"] or manifest.get("evidence_archive",{}).get("sha256")!="a7d0601e3f9ed40a55d798121e0c93d90f4fbe6040798d94cdbeea01b465edb3":
            raise ValueError("DEC17_V5 accepted release identity mismatch")
        current=old/"restored"
        verify(remote,manifest,current)
        state,entry=load_latest(current)
        if entry["sha256"]!=sha or entry["step"]!=step or state["identity"]["kind"]!="guarded-foundation-v3" or state["identity"]["source"]!=training_source:raise ValueError("DEC17_V5 checkpoint identity")
        if state["dataset_cursor"]["schema"]!="buffered-raw-offset-v2" or not state["dataset_cursor"]["queue"]:raise ValueError("DEC17_V5 iterator state missing")
        del state
        names={"evidence/qa-panel.json","evidence/qa-baseline.json","evidence/segment-004-live/quality-summary.json","evidence/segment-004-live/expected-live-replay.json"}
        docs={}
        with (remote/"evidence.bin").open("rb") as stream:
            if stream.read(len(HEADER))!=HEADER:raise ValueError("DEC17_V5 evidence header")
            with tarfile.open(fileobj=stream,mode="r|gz") as tf:
                for member in tf:
                    if member.name in names:
                        if not member.isfile() or member.size>4*1024*1024 or member.name in docs:raise ValueError("Unexpected DEC17_V5 evidence member")
                        docs[member.name]=json.load(tf.extractfile(member))
        if set(docs)!=names:raise ValueError("DEC17_V5 required evidence files missing")
        validate_parent_quality(docs["evidence/segment-004-live/quality-summary.json"],accepted,step,sha)
        if docs["evidence/segment-004-live/expected-live-replay.json"]!=refs or [e["step"] for e in refs]!=[12545]:raise ValueError("DEC17_V5 exact next-update reference mismatch")
        original_panel=docs["evidence/qa-panel.json"]
        if panel_sha(original_panel)!="9f759feb4242b1039f90fe62178aaf60a9d3ee49881cbb2065c69b1377f49101":raise ValueError("DEC17_V5 QA panel identity")
        panel=root/"qa-panel.json";qa_baseline=root/"qa-baseline.json";expected=root/"initial-expected-live-replay.json"
        atomic_json(panel,original_panel)
        atomic_json(qa_baseline,docs["evidence/qa-baseline.json"])
        atomic_json(expected,refs)
        chosen=dict(version=version,step=step,sha256=sha)
        parent=dict(kind="verified_candidate",sha256=sha,dataset=parent_ref,step=step,original_parent=parent)
        atomic_json(root/"resume-parent.json",chosen)
        emit("resume_parent_verified",**chosen,verification="FULL_BYTES_VERIFIED",training_source=training_source,execution_source=source)
        summary("DEC17_V5_PARENT_VERIFIED",resume=chosen);release()
        previous_local=None;previous_remote=None
        segments=[]; consecutive_failures=0; window=115
        for idx in range(1,101):
            pub=[r["publication_seconds"] for r in receipts if r["checkpoint_kind"]=="candidate"]
            reserve=min(620,max(420,int(max(pub,default=330)+100)))
            due=next_deadline(start,last,end-30);cutoff=due-reserve
            if cutoff-time.monotonic()<240:
                if end-time.monotonic()<900:break
                # No optimizer update while publication budget is insufficient.
                emit("budget_refresh",remaining_s=end-time.monotonic())
                release();continue
            if shutil.disk_usage(work).free<12*2**30:raise RuntimeError("Insufficient free disk for safe checkpoint staging")
            available=int(cutoff-time.monotonic())
            seconds=max(25,min(window,available-170))
            c=case("segment-%03d"%idx,"masked",24,chunked=True,deterministic=True,purpose="guarded",updates=100000,fixed_updates=False,train_seconds=seconds,reference_updates=1,qa_panel=str(panel),qa_baseline=str(qa_baseline))
            res,d=launch(c,"live",cutoff,cap=min(450,seconds+235),resume=current,expected=expected)
            ready=d/"checkpoint-ready.json"
            candidate=None
            if ready.is_file():
                partial=json.loads(ready.read_text());candidate=d/"checkpoints"/partial["checkpoint"]["file"]
            ok=bool(res and candidate and candidate.is_file() and res["retention_pass"] and res["natural_retries"]==0 and res["live_exact_replay_pass"] is True)
            if not ok:
                consecutive_failures+=1
                checkpoint=None
                summary("RECOVERY_ROLLBACK",segments=segments,rejected=res,accepted_step=parent["step"],consecutive_failures=consecutive_failures)
                emit("recovery_rollback",attempt=consecutive_failures,parent_step=parent["step"],next_window_s=max(25,seconds//2))
                # Publish diagnostic evidence with a reference to the last accepted weights.
                release()
                if candidate is not None:candidate.unlink(missing_ok=True)
                if consecutive_failures>=3:raise RuntimeError("Bounded recovery exhausted; accepted checkpoint preserved")
                window=max(25,seconds//2)
                continue
            expected_new=d/"expected-live-replay.json"
            if not expected_new.is_file():raise RuntimeError("Missing reference")
            new_refs=json.loads(expected_new.read_text())
            if len(new_refs)!=1 or new_refs[0]["step"]!=res["step"]+1:raise ValueError("Reference identity mismatch")
            if res["external_parent_sha256"]!=parent["sha256"] or res["step"]<=parent["step"]:raise ValueError("Parent lineage mismatch")
            checkpoint=candidate
            segments.append(res);summary("SEGMENT_READY",segments=segments,accepted_step=res["step"])
            remote=release()
            if previous_local is not None:previous_local.unlink(missing_ok=True)
            if previous_remote is not None:shutil.rmtree(previous_remote)
            if previous_remote is None:shutil.rmtree(old)
            previous_local=checkpoint;previous_remote=remote
            parent=dict(kind="verified_candidate",sha256=receipts[-1]["checkpoint_sha256"],dataset=DATASET+"/"+str(receipts[-1]["dataset_version"]),step=res["step"])
            current=remote;checkpoint=None;expected=expected_new
            consecutive_failures=0
            window=min(180,seconds+15)
            summary("SEGMENT_VERIFIED",segments=segments,accepted_step=res["step"],latest_verified_release=receipts[-1])
            emit("guarded_progress",segment=idx,step=res["step"],training_seconds=sum(x["training_seconds"] for x in segments),new_supervised_tokens=sum(x["supervised_tokens"] for x in segments),verified_releases=len(receipts),elapsed_s=time.monotonic()-start)
        if len(segments)<1:raise RuntimeError("Initial recovery not verified")
        # No new updates after last verified segment. Final evidence-only release
        # references exact final weights and verifies final reports before timeout.
        summary("SESSION_BUDGET_COMPLETE",segments=segments,accepted_step=segments[-1]["step"],training_seconds=sum(x["training_seconds"] for x in segments),new_supervised_tokens=sum(x["supervised_tokens"] for x in segments),latest_verified_release=receipts[-1],session_elapsed_s=time.monotonic()-start)
        release()
        emit("guarded_session_complete",segments=len(segments),step=segments[-1]["step"],training_seconds=sum(x["training_seconds"] for x in segments),new_supervised_tokens=sum(x["supervised_tokens"] for x in segments),elapsed_s=time.monotonic()-start,production_authorized=True)
    except BaseException as e:
        # Fail closed. Never continue training after missed/failed publication.
        atomic_json(root/"failure.json",dict(error_type=type(e).__name__,reason=str(e),last_verified_release=receipts[-1] if receipts else None,production_authorized=True))
        emit("fatal",error_type=type(e).__name__,reason=str(e));raise
if __name__=="__main__":run()
