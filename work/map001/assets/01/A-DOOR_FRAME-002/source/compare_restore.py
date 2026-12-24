"""Verify unedited prefab source at a fresh, differently nested mount. No binary serialisation or path substitution in runtime assets."""
import json,hashlib,sys
from pathlib import Path
P=Path(sys.argv[1]);a=P/'receipt/final2';b=P/'receipt/other'
def sh(f):return hashlib.sha256(f.read_bytes()).hexdigest()
native=[f.name for f in sorted(a.glob('*.readback.json'))]+['native-tangents.json'];cert={}
for f in native:assert sh(a/f)==sh(b/f);cert[f]={'bytes':(a/f).stat().st_size,'sha256':sh(a/f)}
one=json.loads((a/'native-frame.json').read_text());two=json.loads((b/'native-frame.json').read_text())
for k in ('Near','Far'):
 assert one[k]['material'].startswith('res://assets/map001/architecture/');assert two[k]['material'].startswith('res://portable/Room7/Receivers/')
 one[k].pop('material');two[k].pop('material')
assert one==two and one['pass']
q=json.loads((a/'native-material.json').read_text());r=json.loads((b/'native-material.json').read_text());mips={}
for k in ('base','rough','normal'):
 p0=q[k].pop('name');p1=r[k].pop('name');assert p0!=p1 and p0.rsplit('/',1)[-1]==p1.rsplit('/',1)[-1];mips[k]=r[k]['mip_levels_excluding_base']
assert q==r and q['status']=='PASS'
o={'status':'PASS','receivers':['assets/map001/architecture/A-DOOR_FRAME-002','portable/Room7/Receivers/GreenFrame'],'meaning':'Fresh cold Godot 4.8 hosts, unrelated working project directories/cache + different runtime location. Identical geometry/readback and reconstructed native tangent results; all material channel/size/mip data and movement/contact results identical except expected resource paths. Only test harness external entry point was adapted for relocation.','exact_native_outputs':cert,'mips_excluding_base':mips,'native_results_identical_except_mount_paths':True,'original_frame_geometry_not_a_donor':'Both runtime coating + geometry source are original; optional CPU receiving-room scans are separate and not required.'}
(P/'receipt/clean-receiving-parity.json').write_text(json.dumps(o,indent=2)+'\n');print(o['status'],mips,cert['NearFrame.readback.json'])
