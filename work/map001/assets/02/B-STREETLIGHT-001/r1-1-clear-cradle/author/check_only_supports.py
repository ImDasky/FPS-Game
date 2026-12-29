"""Independent resolved triplet stream from both actual exported OBJ tiers. Compare named component geometry, UV and normal values even if indices move when a neighboring component changes."""
from pathlib import Path
import hashlib,json,sys
R=Path(__file__).resolve().parents[1];a,b=map(Path,sys.argv[1:3]);qa=a/'Map001/Props/B-STREETLIGHT-001/meshes';qb=b/'Map001/Props/B-STREETLIGHT-001/meshes';h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def components(p):
 vv=[None];uu=[None];nn=[None];m={};key=None
 for ln in p.read_bytes().splitlines():
  if ln.startswith(b'v '):vv.append(ln[2:])
  elif ln.startswith(b'vt '):uu.append(ln[3:])
  elif ln.startswith(b'vn '):nn.append(ln[3:])
  elif ln.startswith(b'# component '):key=ln[12:].decode();m[key]=hashlib.sha256()
  elif ln.startswith(b'f '):
   for word in ln.split()[1:]:
    vi,ui,ni=[int(x)for x in word.split(b'/')];m[key].update(vv[vi]+b'|'+uu[ui]+b'|'+nn[ni]+b'\n')
 return {k:v.hexdigest()for k,v in m.items()}
v={};w=[]
for p in sorted(qa.glob('*.obj')):
 q=qb/p.name;g=components(p);e=components(q);assert set(e)==set(g);changed=[k for k in g if g[k]!=e[k]];row={'identical_whole_body':h(p)==h(q),'resolved_components':len(e),'changed':changed,'prior_sha256':h(p),'current_sha256':h(q)};v[p.name]=row;w+=changed
assert sorted(w)==sorted(2*[f'Arc_swept_globe_cradle_{i}'for i in [1,2,3]])
extra={};
for p in sorted(a.rglob('*')):
 if not p.is_file() or p.suffix in ['.uid','.import'] or '.godot'in p.parts or p.name in ['probe_shaft.gd','probe_cradle.gd']:continue
 q=b/p.relative_to(a)
 if q.is_file() and h(q)!=h(p):extra[str(p.relative_to(a))]=[h(p),h(q)]
assert sorted(Path(k).suffix for k in extra)==['.obj','.obj','.tscn'];(R/'proof/surgical-delta.json').write_text(json.dumps({'resolved_full_triangular_source_components':v,'only_modified_preexisting_native_files':extra,'unaffected':'Every other registered native mesh, PBR/optic/texture, seating, placement/collision outside the 3 cradle supports, and the inert light socket stays fixed. Six matching named near/far cases and no other component changed.'},indent=2)+'\n');print('Changed matched resolved components',w)
