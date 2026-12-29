"""Probe emitted OBJ triangles, not only design parameters, including a deliberately separated carrier control."""
import sys,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]);A=R/'production/Map001/Props/B-TRASH_CAN_DUMPSTER-005/meshes'
def parts(tier):
 out={}
 for f in sorted(A.glob('*_'+tier+'.obj')):
  vs=[];current=''
  for l in f.read_text().splitlines():
   if l.startswith('o '):current=l[2:];out[current]=[vs,[]]
   if l.startswith('v '):vs.append(tuple(map(float,l.split()[1:])))
   if l.startswith('f '):out[current][1].append(tuple(int(x.split('/')[0])-1 for x in l.split()[1:]))
 for k,(v,f) in out.items():
  ids=sorted({j for tri in f for j in tri});m={j:i for i,j in enumerate(ids)}
  out[k]=([Vector(v[j])for j in ids],[tuple(m[j]for j in tri)for tri in f])
 return out
def bv(v,f,shift=(0,0,0)):
 return BVHTree.FromPolygons([a+Vector(shift)for a in v],f,all_triangles=True,epsilon=0.0)
results={}
for tier in ['Near','Far']:
 pp=parts(tier);bs={k:bv(*v)for k,v in pp.items()}
 def intersect(a,b):return len(bs[a].overlap(bs[b]))
 pairs=[]
 def contact(a,b):pairs.append({'a':a,'b':b,'intersecting_faces':intersect(a,b)})

 for a,b in [('Cast_Grade_Plinth','Hidden_Raised_Seat'),('Hidden_Raised_Seat','Tapered_Pressed_Outer_Shell'),('Tapered_Pressed_Outer_Shell','Deep_Independent_Empty_Liner'),('Tapered_Pressed_Outer_Shell','Cast_Returned_Upper_Opening_Rim'),('Deep_Independent_Empty_Liner','Cast_Returned_Upper_Opening_Rim')]:contact(a,b)
 for i in range(2):
  cheek='Cast_Canopy_Cheek_'+str(i);roof='Shallow_Domed_Cast_Rain_Cover'
  contact(cheek,'Cast_Returned_Upper_Opening_Rim');contact(cheek,roof)
  plate='Small_Enamel_Lettering_Backing_'+str(i)
  contact(plate,'Tapered_Pressed_Outer_Shell');contact(plate,'Original_Civic_Label_'+str(i))
  side='Side_Stamped_Service_Plate_'+str(i);contact(side,'Tapered_Pressed_Outer_Shell')
  for j in range(2):
   contact(plate,'Civic_Badge_Rounded_Head_'+str(i)+str(j))
   contact(side,'Service_Plate_Rounded_Head_'+str(i)+str(j))
 # Lift the ACTUAL hood 40 mm from its formed cheeks. Neither cheek should still touch it.
 shifted=bv(*pp[roof],shift=(0,.040,0));negative=[len(shifted.overlap(bs['Cast_Canopy_Cheek_'+str(i)]))for i in range(2)]
 results[tier]={'actual_contacts':pairs,'lifted_cover_negative':negative}
 print(tier,[(p['a'],p['b'],p['intersecting_faces'])for p in pairs],negative,flush=True)
(R/'proof/true-exported-assembly-fits.json').write_text(json.dumps(results,indent=2)+'\n')
