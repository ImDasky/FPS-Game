"""Direct actual emitted rim BVH witness. Distinguish native numerical seam from missing geometry."""
from pathlib import Path
import sys,os,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=Path(os.environ.get('VELL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve()
out={}
for t in ('Near','Far'):
 p=P/'Map001/Props/B-STREET_SIGN-001/meshes'/f'SM_Vellwick_zinc_{t}.obj';v=[];f=[];part=''
 for l in p.read_text().splitlines():
  if l.startswith('o '):part=l[2:]
  elif l.startswith('v '):v.append(Vector(tuple(map(float,l.split()[1:]))))
  elif l.startswith('f ')and part=='Continuous_Physically_Rolled_Plaque_Metal_Edge':f.append(tuple(int(q.split('/')[0])-1 for q in l.split()[1:]))
 b=BVHTree.FromPolygons(v,f,all_triangles=True);r=[]
 for x in (-.343,-.342,-.3413,-.3407,.3407,.3413,.342,.343):
  for y in (.019,.0197,.0207):
   hit,n,i,d=b.ray_cast(Vector((x,y,.065)),Vector((0,0,-1)),.049)
   r.append({'x':x,'y':y,'z_actual':float(hit.z)if hit is not None else None})
 out[t]=r;print(t,[(q['x'],q['y'],q['z_actual'])for q in r],flush=True)
(R/'proof/actual-exported-side-roll-ray-witness.json').write_text(json.dumps(out,indent=2)+'\n')
