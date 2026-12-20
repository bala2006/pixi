import os,json,hashlib,urllib.request as url,concurrent.futures as cf,time
from pathlib import Path
D=Path("cache");D.mkdir(exist_ok=True)
sources={"chat":"OpenAssistant/oasst1/resolve/fdf72ae0827c1cda404aff25b6603abec9e3399b/2023-04-12_oasst_ready.messages.jsonl.gz",
"android":"endlesswinds/AndroidControl-JSON-Splits/resolve/966f6fae4fe1bb44e7e037afa68c6759facdcc69/train-AndroidControl.json",
"qa":"rajpurkar/squad/resolve/7b6d24c440a36b6815f21b70d25016731768db1f/plain_text/train-00000-of-00001.parquet",
"math":"openai/gsm8k/resolve/740312add88f781978c0658806c59bc2815b9866/main/train-00000-of-00001.parquet",
"dolly":"databricks/databricks-dolly-15k/resolve/bdd27f4d94b9c1f951818a7da7fd7aeea5dbff1a/databricks-dolly-15k.jsonl",
"arc":"allenai/ai2_arc/resolve/210d026faf9955653af8916fad021475a3f00453/ARC-Easy/train-00000-of-00001.parquet",
"challenge":"allenai/ai2_arc/resolve/210d026faf9955653af8916fad021475a3f00453/ARC-Challenge/train-00000-of-00001.parquet",
"code":"google-research-datasets/mbpp/resolve/4bb6404fdc6cacfda99d4ac4205087b89d32030c/full/train-00000-of-00001.parquet",
"safety":"nvidia/Aegis-AI-Content-Safety-Dataset-2.0/resolve/d86bb8bedff51d25ac834ab7838f1cc61acb7a2c/train.json",
"story":"roneneldan/TinyStories/resolve/f54c09fd23315a6f9c86f9dc80f725de7d8f9c64/TinyStories-train.txt",
"tok":"LiquidAI/LFM2.5-350M/resolve/9921cd4d82c0e3986887aa4b376f9446729ef8a3/tokenizer.json"}
def fetch(k):
 p=D/k
 for i in range(4):
  try:
   if not p.exists():
    address='https://huggingface.co/'+('' if k=='tok' else 'datasets/')+sources[k]
    n={'story':10000000}.get(k)
    with url.urlopen(url.Request(address,headers={'Range':f'bytes=0-{n-1}'} if n else {}),timeout=70) as r:b=r.read(n)
    assert len(b)>5000 and (not n or len(b)==n)
    p.write_bytes(b)
   print(k,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True);return
  except Exception as e:print(k,e,flush=True);time.sleep(1)
with cf.ThreadPoolExecutor(8) as pool:list(pool.map(fetch,sources))

