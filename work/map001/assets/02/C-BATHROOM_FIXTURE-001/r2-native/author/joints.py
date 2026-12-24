"""Independent source receiver: physically sample the split components without consulting author functions."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np,json
r=Path(__file__).resolve().parents[1];report={}
def point(tree,o,d):
 p,n,i,dist=tree.ray_cast(o,d,1500)
 return None if p is None else [round(float(z),4) for z in p]
for path in sorted((r/'project/Map001/Props/C-BATHROOM_FIXTURE-001/meshes').glob('*.obj')):
 v=[];parts={};name=None
 for l in path.read_text().splitlines():
  if l.startswith('v '):v.append([float(w)*1000 for w in l.split()[1:]])
  elif l.startswith('# part '):name=l[7:];parts[name]=[]
  elif l.startswith('f '):parts[name].append([int(t.split('/')[0])-1 for t in l.split()[1:]])
 trees={k:BVHTree.FromPolygons(v,f,all_triangles=True)for k,f in parts.items()};pv={};tt=list(trees)
 for i,k in enumerate(tt):
  for j in tt[i+1:]:
   z=len(trees[k].overlap(trees[j]))
   if z:pv[k+' / '+j]=z
 shell=trees['vitreous_shell_and_inset_overflow'];ring=[]
 for a in np.arange(24)*2*np.pi/24:
  x=63+20.4*np.cos(a);z=43+20.4*np.sin(a);p=point(shell,(x,240,z),(0,-1,0));ring.append(None if not p else p[1])
 report[path.stem]={'crossing_triangle_pairs_between_closed_components':pv,'actual_ceramic_under_spout_outer_foot_y_mm':ring}
(r/'proof/separate-joints.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
