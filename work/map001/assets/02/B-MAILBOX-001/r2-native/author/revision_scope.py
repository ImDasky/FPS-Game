"""Independent resolved face-corner compare of actual R1/R2 Wavefront files incl material projection.
Invocation: python author/revision_scope.py ../mailbox (immutable earlier source)."""
from pathlib import Path
from collections import defaultdict
import numpy as np,json,sys,hashlib
here=Path(__file__).resolve().parents[1];old=Path(sys.argv[1]);A=Path('project/Map001/Props/B-MAILBOX-001');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def parse(p):
 v=[];n=[];uv=[];g={};k=None
 for l in p.read_text().splitlines():
  if l.startswith('v '):v.append(tuple(map(float,l.split()[1:])))
  elif l.startswith('vn '):n.append(tuple(map(float,l.split()[1:])))
  elif l.startswith('vt '):uv.append(tuple(map(float,l.split()[1:])))
  elif l.startswith('# part '):k=l[7:];g[k]=[]
  elif l.startswith('f '):
   for c in l.split()[1:]:
    a,b,d=map(int,c.split('/'));g[k].append(v[a-1]+uv[b-1]+n[d-1])
 return {k:np.asarray(v) for k,v in g.items()}
out={'asset':'B-MAILBOX-001','reason':'R1 allowed the remote wall to show between the far folded cheek and hidden back pan at grazing angles. Widen only the hidden rear panel, preserving original R1.','prior_git':'53c0f31c1178ef3ff20140d1c006b9d03d2eb382','role':'Only tolerance-correcting artifact, not an additional inventory item.','exact_nonmesh_resources':{},'by_lod':{}}
for f in sorted(i for i in (here/A).rglob('*') if i.is_file() and i.suffix!='.obj'):
 rel=f.relative_to(here);assert sha(f)==sha(old/rel);out['exact_nonmesh_resources'][str(rel.relative_to(A))]=sha(f)
for lod in ['Near','Far']:
 pp=A/'meshes'/('SM_Fenside_47_'+lod+'.obj');a=parse(old/pp);b=parse(here/pp);assert a.keys()==b.keys()
 unchanged=[];delta=None
 for k in a:
  if k!='folded_back_pan':assert np.array_equal(a[k],b[k]),k;unchanged.append(k)
  else:
   assert a[k].shape==b[k].shape;d=b[k]-a[k];assert abs(d[:,1:3]).max()==0 and abs(d[:,0]).max()<.00410001
   delta={'max_abs_x_delta_mm':round(float(abs(d[:,0]).max()*1000),6),'original_and_corrected_width_mm':[round(float(np.ptp(t[:,0])*1000),6) for t in [a[k],b[k]]],'max_yz_delta':float(abs(d[:,1:3]).max()),'same_resolved_geometry_corner_count':len(a[k]),'old_new_native_OBJ_sha256':[sha(old/pp),sha(here/pp)]}
 out['by_lod'][lod]={'unchanged_parts':unchanged,'unchanged_all_resolved_attributes':len(unchanged),'changed':{'folded_back_pan':delta}}
p=here/'proof/revision-scope.json';p.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(p))
