from pathlib import Path
import sys,json,hashlib,base64
r,r4,r3,stock=map(lambda p:Path(p).resolve(),sys.argv[1:5]);sha=lambda b:hashlib.sha256(b).hexdigest();reg=json.loads((r/'production/R5-physical-register.json').read_text())
for t in ['Near','Far']:
 p=stock/('D-CURB-001-'+t+'.glb');old=p.read_bytes();q=r3/'source'/('CurbLipR3-'+t+'.byte-delta.json');assert sha(q.read_bytes())==reg['existing_R3_exact_delta_sha256'][t];d=json.loads(q.read_text());assert sha(old)==d['original_sha256'];c=bytearray(old)
 for off,enc in d['runs']:
  v=base64.b64decode(enc);c[off:off+len(v)]=v
 assert sha(c)==d['corrected_sha256'];z=r4/'source'/('CurbLipR4-'+t+'.from-R3.byte-delta.json');assert sha(z.read_bytes())==reg['existing_R4_exact_delta_sha256'][t];d=json.loads(z.read_text());assert sha(c)==d['exact_R3_input_sha256']
 for off,enc in d['runs']:
  v=base64.b64decode(enc);c[off:off+len(v)]=v
 assert sha(c)==d['R4_corrected_native_sha256']==reg['actual_native'][t]['exact_R4_input_sha256'];s=json.loads((r/'source'/('CurbLipR5-'+t+'.from-R4.byte-delta.json')).read_text());assert sha(c)==s['exact_R4_input_sha256']
 for off,enc in s['runs']:
  v=base64.b64decode(enc);c[off:off+len(v)]=v
 assert sha(c)==s['R5_corrected_native_sha256']==reg['actual_native'][t]['R5_corrected_native_sha256'];f=r/'production'/('D-CURB-001-R5PairedCandidate-'+t+'.glb');f.write_bytes(c);print(t,len(c),sha(c))
