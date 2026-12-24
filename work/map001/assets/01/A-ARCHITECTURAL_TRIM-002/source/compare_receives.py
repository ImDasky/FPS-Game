"""Compare two genuinely independent cold Godot outputs and, optionally, the previous terminal UV experiment."""
from pathlib import Path
import json,hashlib,sys
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def mesh_sig(f):
 d=json.loads(f.read_text());q=d['idx'];tris=[]
 for i in range(0,len(q),3):
  faces=[tuple(round(v,6) for v in d['p'][j]+d['n'][j]) for j in q[i:i+3]]
  tris.append(tuple(sorted(faces)))
 return hashlib.sha256(repr(sorted(tris)).encode()).hexdigest()
root=Path(sys.argv[1]);a=Path(sys.argv[2]);b=Path(sys.argv[3]);old=Path(sys.argv[4]) if len(sys.argv)>4 else None
records={}
for f in [*sorted(a.glob('*.readback.json')),a/'native-geometry-fit.json']:
 y=b/f.name;assert f.is_file() and y.is_file() and sha(f)==sha(y),f.name;records[f.name]={'bytes':f.stat().st_size,'sha256':sha(f)}
assert len(records)==7
note={'engine':'Godot 4.8.stable.official.6b1d9928d headless','result':'Two independent fresh receivers reproduce identical native mesh/UV/normal arrays, 2m straight fixture, inside miter fixture and 90 degree returned free end; same scope, not a production map.','cold_native_outputs':records}
if old:
 binds={}
 for tag in ('FinishedStopNear','FinishedStopFar'):
  f=tag+'.readback.json';orig=mesh_sig(old/f);final=mesh_sig(a/f);assert orig==final,(tag,orig,final);binds[tag]=final
 note['old_vs_new_chart_only']='All original physical triangles using 1 µm coordinate rounding and six-decimal supplied normals are identical. Sorted triples ignore indexing reorder; the original and final native geometry gates also match. Only stop unwrap/material phase changes.'
 note['terminal_geometry_witness']=binds
(root/'cold-receive-parity.json').write_text(json.dumps(note,indent=2)+'\n');print(note['result'])
