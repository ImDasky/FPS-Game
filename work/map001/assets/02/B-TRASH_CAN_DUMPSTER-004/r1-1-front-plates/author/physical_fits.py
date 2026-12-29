"""Probe emitted OBJ triangles, not only design parameters, including a deliberately separated carrier control."""
import sys,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]);A=R/'production/Map001/Props/B-TRASH_CAN_DUMPSTER-004/meshes'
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
 base='Folded_Floating_Kick_Base';shelf='Common_Internal_Load_Shelf';body='Powder_Coated_Continuous_Formed_Shell';div='Central_Returned_Rim_Crossmember'
 for k in [k for k in pp if k.startswith('LoadBearing_Foot_Sole_')]:contact(k,base)
 contact(base,shelf);contact(shelf,body);contact(div,body)
 for i in ('Paper','Mixed'):
  rim=i+'_Raised_Folded_Rim';inner=i+'_Recessed_Deep_Removable_Liner'
  contact(rim,body);contact(rim,div);contact(inner,body);contact(inner,rim);contact(i+'_Removable_Front_Access_Panel',body);contact(i+'_Etched_Badge_Metal_Rim',i+'_Removable_Front_Access_Panel');contact(i+'_Raised_Original_Label_Face',i+'_Etched_Badge_Metal_Rim')
  for k in [k for k in pp if k.startswith(i+'_Badge_Captive_Head_')]:contact(k,i+'_Etched_Badge_Metal_Rim')
 contact('Rear_Folded_Service_Strip',body)
 for k in [k for k in pp if k.startswith('Rear_Recessed_Hardware_')]:contact(k,'Rear_Folded_Service_Strip')
 contact('Lower_Continuous_Wall_Return_Skirt',body);contact('Lower_Continuous_Wall_Return_Skirt',base)
 # True distinct lip bodies must not interpenetrate one another, and a raised liner must lose physical seating.
 rim_intersection=intersect('Paper_Raised_Folded_Rim','Mixed_Raised_Folded_Rim')
 raised={}
 for i in ('Paper','Mixed'):
  part=pp[i+'_Recessed_Deep_Removable_Liner'];raised[i]=len(bv(*part,shift=(0,.04,0)).overlap(bs[body]))
 # Liner only intersects main shell through bottom floor. Exact physical lift removes that.
 results[tier]={'contacts':pairs,'adjacent_rim_intersections':rim_intersection,'raised_liner_to_shell_negative':raised}
 print(tier,'CONTACTS',[(x['a'],x['b'],x['intersecting_faces'])for x in pairs], 'rim collision',rim_intersection,'lifted controls',raised,flush=True)
(R/'proof/true-exported-assembly-fits.json').write_text(json.dumps(results,indent=2)+'\n')
