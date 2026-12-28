"""Identify compatible genuinely captured intact buff sandstone, not a digital recolor. Use formal CC0 sources, pinned original delivery bytes."""
from pathlib import Path
import concurrent.futures,urllib.request,hashlib,json
r=Path(__file__).resolve().parents[1];p=r/'provider';p.mkdir(exist_ok=True)
def req(url):return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Map001 environmental art material authoring; official CC0 source collection'}),timeout=100).read()
def fetch(a):
 d=p/a;d.mkdir(exist_ok=True);meta=d/'meta.json';inv=d/'files.json'
 if not meta.exists():meta.write_bytes(req('https://api.polyhaven.com/info/'+a))
 if not inv.exists():inv.write_bytes(req('https://api.polyhaven.com/files/'+a))
 ff=json.loads(inv.read_text());role=next(k for k in ff if k.lower() in ('diff','diffuse'))
 j=ff[role]['1k']['jpg'];f=d/'1k-source-diff.jpg'
 if not f.exists():f.write_bytes(req(j['url']))
 b=f.read_bytes();assert len(b)==j['size'] and hashlib.md5(b).hexdigest()==j['md5'];return a
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as t:print(list(t.map(fetch,['sandstone_cracks','sandstone_blocks_04'])))
