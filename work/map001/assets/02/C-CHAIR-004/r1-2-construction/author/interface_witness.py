"""Exact BVH intersections of actual exported indexed surfaces, separately from real physical-height probes. Comparisons do not inspect a renderer, an AABB, a projected control silhouette or named design dimensions."""
import sys,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];w=Path(args[0]).resolve();prior=(Path(args[1]).resolve() if len(args)>1 else w.parent/'atley-r11')
def load(p):
 v=[];names={};name=None;ret={}
 for line in p.read_text().splitlines():
  if line.startswith('v '):v.append(Vector(tuple(float(t) for t in line[2:].split())))
  elif line.startswith('# component '):name=line[12:];names[name]=[]
  elif line.startswith('f '):names[name].append(tuple(int(t.split('/')[0])-1 for t in line[2:].split()))
 for k,f in names.items():ret[k]=BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=.00000001)
 return ret
def label(n,src,target):return {'part':n,'intersecting_triangle_pairs':len(src.overlap(target))}
def test(path):
 allc={}
 for lv in ['Near','Far']:
  c={}
  for p in (path/'production/Map001/Props/C-CHAIR-004/meshes').glob('*_'+lv+'.obj'):c.update(load(p))
  checks={}
  for side in [-1,1]:
   for part in ['Rear_shell_yoke_','Curved_cantilever_arm_','Pedestal_receiver_seat_branch_']:
    ka=part+str(side);checks[ka]=[label(k,c[ka],c[k])for k in ['Tailored_oxblood_saddle_seat','Injection_formed_vaulted_underpan','Tailored_wrapping_lumbar_and_shoulder_back','Shaped_back_external_shell']]
  allc[lv]=checks
 return allc
out={'atley-r11':test(prior),'atley-r12':test(w)} if prior.exists() else {'atley-r12':test(w)};(w/'proof/whole-component-intersections.json').write_text(json.dumps(out,indent=2)+'\n');print('ATLEY_ARRANGED_JOIN',out)
