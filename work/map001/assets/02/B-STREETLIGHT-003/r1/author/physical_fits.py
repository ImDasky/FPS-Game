"""Real emitted triangle fit checks. No structural engineering or real component capacity."""
import sys,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]);A=R/'production/Map001/Props/B-STREETLIGHT-003/meshes'
def parts(tier):
 out={}
 for p in sorted(A.glob('*_'+tier+'.obj')):
  vs=[];k=''
  for l in p.read_text().splitlines():
   if l.startswith('o '):k=l[2:];out[k]=[vs,[]]
   if l.startswith('v '):vs.append(tuple(map(float,l.split()[1:])))
   if l.startswith('f '):out[k][1].append(tuple(int(x.split('/')[0])-1 for x in l.split()[1:]))
 for k,(v,f) in out.items():
  ids=sorted({i for tri in f for i in tri});d={j:i for i,j in enumerate(ids)};out[k]=([Vector(v[j])for j in ids],[tuple(d[j]for j in ff)for ff in f])
 return out
def bvh(v,f,shift=(0,0,0)):return BVHTree.FromPolygons([x+Vector(shift)for x in v],f,all_triangles=True,epsilon=0.)
result={}
for tier in ('Near','Far'):
 pp=parts(tier);bs={k:bvh(*v)for k,v in pp.items()}
 tests=[('Seated_Rear_Wall_Seal','Beveled_Cast_Wall_Plate'),('Beveled_Cast_Wall_Plate','Swept_Cast_Arm'),('Swept_Cast_Arm','Arm_Returned_Collar'),('Swept_Cast_Arm','Cast_Roof_With_Real_Recess'),('Arm_Returned_Collar','Cast_Roof_With_Real_Recess'),('Cast_Roof_With_Real_Recess','Return_Bezel'),('Return_Bezel','Inset_Dark_Seat_Ring'),('Inset_Dark_Seat_Ring','Opaque_Frosted_Fixed_Insert')]
 for i in range(2):
  for j in range(2):
   tests.append(('Beveled_Cast_Wall_Plate','Rounded_Plate_Head_'+str(i)+str(j)))
   tests.append(('Return_Bezel','Bezel_Captive_Round_'+str(i)+str(j)))
 rows=[{'a':a,'b':b,'actual_crossing_face_pairs':len(bs[a].overlap(bs[b]))}for a,b in tests]
 # Deliberately separating the actual lens down by 40mm destroys its gasket contact; move arm forward 40mm removes its plate contact.
 neg={'lens_moved_down_40mm':len(bvh(*pp['Opaque_Frosted_Fixed_Insert'],shift=(0,-.04,0)).overlap(bs['Inset_Dark_Seat_Ring'])),'arm_moved_forward_40mm':len(bvh(*pp['Swept_Cast_Arm'],shift=(0,0,.04)).overlap(bs['Beveled_Cast_Wall_Plate']))}
 result[tier]={'contacts':rows,'negative':neg}
 print(tier,len(rows),'missing',[(q['a'],q['b'])for q in rows if not q['actual_crossing_face_pairs']],'negative',neg,flush=True)
(R/'proof/true-exported-assembly-fits.json').write_text(json.dumps(result,indent=2)+'\n')
