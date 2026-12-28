"""Acquire licensed source from official provider only. Preserve exact published bytes and checksums. No asset-zone/camera claims yet."""
import os,sys,pathlib,hashlib,json,urllib.request,concurrent.futures
r=pathlib.Path(__file__).resolve().parents[1];p=r/'provider';p.mkdir(exist_ok=True)
def req(u):
 Q=urllib.request.Request(u,headers={'User-Agent':'Map001 environment art source research (educational; official public data only)'});return urllib.request.urlopen(Q,timeout=105).read()
for route,out in [('info/rock_06','metadata.json'),('files/rock_06','inventory.json')]:
 f=p/out
 if not f.exists():f.write_bytes(req('https://api.polyhaven.com/'+route))
info=json.loads((p/'metadata.json').read_text());allfiles=json.loads((p/'inventory.json').read_text())
print('stock',info.get('name'),info.get('dimensions'),list(allfiles)[:15],flush=True)
jobs=[]
for k,fmt in [('diff','jpg'),('rough','jpg'),('nor_gl','jpg'),('disp','png'),('ao','jpg')]:
 allkeys=list(allfiles)
 role=k if k in allfiles else {'diff':'Diffuse','rough':'Rough','disp':'Displacement','ao':'AO'}.get(k,k)
 f=allfiles[role]['4k'][fmt];jobs.append((role,f))
def get(row):
 k,j=row;u=j['url'];assert u.startswith('https://dl.polyhaven.org/');f=p/pathlib.PurePosixPath(u).name
 if not f.exists():f.write_bytes(req(u))
 data=f.read_bytes();assert len(data)==j['size'] and hashlib.md5(data).hexdigest()==j['md5']
 return {'map':k,'file_name':f.name,'source_url':u,'bytes':len(data),'provider_md5':j['md5'],'sha256':hashlib.sha256(data).hexdigest()}
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as t:stock=list(t.map(get,jobs))
d={'asset':'K-STONE-003 Oriel Reach source candidate','stock':'Rock 06, Rob Tuytel / Poly Haven, CC0. https://polyhaven.com/a/rock_06','scale':'Provider reports nominal 1.5m width (1 pixel in 4K nominally 0.366mm); not a field calibration claim.','origin':'Legally reusable material source only. Original drafted belt, edge condition and compatible vertical architectural strip are developed here.','files':stock}
(r/'evidence/provenance.json').write_text(json.dumps(d,indent=2)+'\n')
print('Verified stock',sum(a['bytes']for a in stock),flush=True)
