"""Exact semantic per-corner comparison. Set FEN_BASIN_R1 to the preserved previous candidate root to rerun."""
from pathlib import Path
import json,hashlib,os,struct
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('FEN_BASIN_R1',str(R.parent/'basin')));D=Path('project/Map001/Props/C-BATHROOM_FIXTURE-001');I={};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
 vs=[];uv=[];ns=[];names={};now=None
 for line in p.read_text().splitlines():
  sp=line.split()
  if line.startswith('v '):vs.append(tuple(map(float,sp[1:])))
  if line.startswith('vt '):uv.append(tuple(map(float,sp[1:])))
  if line.startswith('vn '):ns.append(tuple(map(float,sp[1:])))
  if line.startswith('# part '):now=line[7:];names[now]=[]
  if line.startswith('f '):
   trip=[]
   for t in sp[1:]:
    a,b,c=[int(x)-1 for x in t.split('/')];trip.append(vs[a]+uv[b]+ns[c])
   names[now].append(trip)
 return {name:hashlib.sha256(b''.join(struct.pack('<8d',*v)for tr in ts for v in tr)).hexdigest() for name,ts in names.items()}
for lod in ['Near','Far']:
 fn='meshes/SM_Fen_Washbasin_'+lod+'.obj';a,b=load(P/D/fn),load(R/D/fn)
 assert set(a)==set(b);changes={k:{'r1_semantic_sha':a[k],'r2_semantic_sha':b[k]}for k in a if a[k]!=b[k]};assert list(changes)==['left_apron_connection'];I[lod]={'unchanged_12_components':{k:a[k]for k in a if k not in changes},'changed':changes,'r1_native_source':sha(P/D/fn),'r2_native_source':sha(R/D/fn)}
files=[f for f in (R/D).rglob('*') if f.is_file() and not(f.name.endswith('.obj')or f.name.endswith('.import'))]
unchanged={str(f.relative_to(R/D)):sha(f)for f in files};assert all(sha(P/D/f)==digest for f,digest in unchanged.items())
j={'asset':'C-BATHROOM_FIXTURE-001','revision':'R2','scope':'Exactly the inward/front end of the hidden left mounting stay shortened from z73.0 to 67.4mm. No alteration to ceramic surfaces, right stay, native PBR roles, actual drain, spout, outer envelope, game proxy or seat positions.','per_corner_validation':'Full triangle corner x,y,z,u,v,nx,ny,nz serialized as little-endian doubles per mesh group; stable despite moving OBJ index numbers.','twelve_unchanged_per_lod':I,'runtime_material_scene_and_texture_sha256_unchanged':unchanged}
(R/'proof/prior-scope.json').write_text(json.dumps(j,indent=2,sort_keys=True)+'\n')
print([len(q['unchanged_12_components'])for q in I.values()],len(unchanged))
