from pathlib import Path
from urllib.request import Request,urlopen
import sys,json,hashlib
p=Path(sys.argv[1]); root='https://collectionapi.metmuseum.org/public/collection/v1/objects/'
def fetch(u,t=20):
 with urlopen(Request(u,headers={'User-Agent':'Map001-material-art-research/1.0'}),timeout=t) as rsp:return rsp.read()
for i in [3665,196886]:
 try:
  j=json.loads(fetch(root+str(i)));q={k:j.get(k) for k in ['objectID','isPublicDomain','primaryImage','primaryImageSmall','objectURL','title','medium','objectDate','creditLine','dimensions','artistDisplayName']};print(i,q['isPublicDomain'],q['primaryImageSmall'],flush=True)
  if q['isPublicDomain'] and q['primaryImageSmall']:
   raw=fetch(q['primaryImageSmall']);p.joinpath('provider','reference-'+str(i)+'.jpg').write_bytes(raw);q['small_photo_sha256']=hashlib.sha256(raw).hexdigest();q['bytes']=len(raw)
  p.joinpath('evidence','museum-source-'+str(i)+'.json').write_text(json.dumps(q,indent=2)+'\n')
 except Exception as e:print(type(e).__name__,str(e)[:180])
