"""Clean kit-native glTF metadata; no alteration of compiled coordinate, texel or index bytes."""
from pathlib import Path
import json,struct,hashlib
def identify(p,label,record):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);native=b[20+n:];j['asset']['generator']='Original Map001 Calver Yard three-port street kit';j['scenes'][0]['name']=label;used=sorted({pr['material']for ob in j['meshes']for pr in ob['primitives']});lookup={old:i for i,old in enumerate(used)};j['materials']=[j['materials'][q]for q in used]
 for me in j['meshes']:
  for pr in me['primitives']:pr['material']=lookup[pr['material']]
 js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);raw=struct.pack('<III',0x46546c67,2,20+len(js)+len(native))+struct.pack('<II',len(js),0x4e4f534a)+js+native;p.write_bytes(raw);record['bytes']=len(raw);record['sha256']=hashlib.sha256(raw).hexdigest();return record
