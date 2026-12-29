"""Actual exported triangle intersection proof of decorative stationary enclosure assembly, not any real electrical or field installation test."""
import sys,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]);A=R/'production/Map001/Props/B-STREETLIGHT-002/meshes'
def parts(tier):
 out={}
 for p in sorted(A.glob('*_'+tier+'.obj')):
  vs=[];c=''
  for l in p.read_text().splitlines():
   if l.startswith('o '):c=l[2:];out[c]=[vs,[]]
   elif l.startswith('v '):vs.append(tuple(map(float,l.split()[1:])))
   elif l.startswith('f '):out[c][1].append(tuple(int(x.split('/')[0])-1 for x in l.split()[1:]))
 for k,(v,f) in out.items():
  ids=sorted({j for t in f for j in t});m={j:i for i,j in enumerate(ids)};out[k]=([Vector(v[j])for j in ids],[tuple(m[j]for j in t)for t in f])
 return out
def bv(v,f,shift=(0,0,0)):return BVHTree.FromPolygons([a+Vector(shift)for a in v],f,all_triangles=True)
out={}
for t in ('Near','Far'):
 p=parts(t);b={k:bv(*v)for k,v in p.items()}
 def cross(a,c):return len(b[a].overlap(b[c]))
 rows=[]
 def contact(a,c):rows.append({'a':a,'b':c,'actual_intersecting_triangle_pairs':cross(a,c)})
 flange='Grade_Flat_Flange_Plinth';foot='Drafted_Six_Flute_Cast_Foot';seat='Separate_Upper_Foot_Seat_Ring';shaft='Tapered_Column_With_Actual_Rolled_Breaks';cup='Head_Lower_Cast_Cup_Seat';seal='Seated_Optic_Dark_Elastomer_Collar';optic='Recessed_Opal_Optic_With_Formed_Longitudinal_Flutes';hood='Shaped_Hollow_Underside_Canopy';rim='Canopy_Returned_Edge_Rim';crown='Crown_Decorative_Raised_Cap'
 contact(flange,foot)
 for k in range(4):contact(flange,'Flange_Visible_Anchor_Head_'+str(k))
 contact(foot,seat);contact(foot,shaft);contact(seat,shaft);contact(shaft,cup);contact(cup,seal);contact(seal,optic);contact(hood,rim);contact(hood,crown)
 gaps={};wrong={}
 for i in range(3):
  k='Open_Cast_Hood_Upright_'+str(i);contact(k,cup);contact(k,hood);gaps[k]=cross(k,optic)
  a=i*math.tau/3;wrong[k]=len(bv(*p[k],shift=(.18*math.cos(a),0,.18*math.sin(a))).overlap(b[hood]))
 out[t]={'contacts':rows,'upright_vs_optic_no_intersection':gaps,'removed_contact_shift_negative':wrong}
 print(t,'actual contacts',len(rows),'noncontact failures',[q for q in rows if q['actual_intersecting_triangle_pairs']==0], 'optic gap',gaps,'moved control',wrong,flush=True)
(R/'proof/true-exported-assembly-fits.json').write_text(json.dumps(out,indent=2)+'\n')
