from pathlib import Path
import sys,json,hashlib,base64
r,stock=map(lambda p:Path(p).resolve(),sys.argv[1:3]);sha=lambda b:hashlib.sha256(b).hexdigest()
for t in ['Near','Far']:
 p=stock/('D-CURB-001-'+t+'.glb');q=json.loads((r/'source'/('CurbLipR3-'+t+'.byte-delta.json')).read_text());b=p.read_bytes();assert sha(b)==q['original_sha256'];c=bytearray(b)
 for offset,data in q['runs']:
  v=base64.b64decode(data);c[offset:offset+len(v)]=v
 assert sha(c)==q['corrected_sha256']and len(c)==q['original_and_corrected_bytes'];(r/'production'/('D-CURB-001-R3Candidate-'+t+'.glb')).write_bytes(c);print(t,len(c),sha(c))
