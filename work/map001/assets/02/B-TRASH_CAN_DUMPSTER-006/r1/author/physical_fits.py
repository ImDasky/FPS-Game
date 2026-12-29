"""Actual triangle seating and through-punch ray controls; no alpha substitutions."""
from pathlib import Path
import json,sys,math,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=Path(os.environ.get('KINSL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-006/meshes'
def parts(tier):
 out={}
 for path in sorted(A.glob('*_'+tier+'.obj')):
  vs=[];k=''
  for l in path.read_text().splitlines():
   if l.startswith('o '):k=l[2:];out[k]=[vs,[]]
   elif l.startswith('v '):vs.append(tuple(map(float,l.split()[1:])))
   elif l.startswith('f '):out[k][1].append(tuple(int(q.split('/')[0])-1 for q in l.split()[1:]))
 for k,(v,f)in out.items():
  ids=sorted({q for t in f for q in t});idx={q:i for i,q in enumerate(ids)};out[k]=([Vector(v[i])for i in ids],[tuple(idx[j]for j in t)for t in f])
 return out
def bvh(v,f,shift=(0,0,0)):return BVHTree.FromPolygons([q+Vector(shift)for q in v],f,all_triangles=True,epsilon=0.)
holes=json.loads((R/'proof/actual-punched-hole-coordinate-index.json').read_text());out={}
for tier in ('Near','Far'):
 pp=parts(tier);bs={k:bvh(*x)for k,x in pp.items()}
 base='Separate_Grade_D_Plinth';seat='Hidden_Inner_Load_Seat';lower='Lower_Returned_Skin_Carrier';panel='Continuously_Punched_D_Curved_Front_Skin';rear='Flat_Rear_Service_Skin';lid='Raised_Contoured_Returned_Upper_Rim';liner='Deep_Empty_Independent_D_Liner'
 pairs=[(base,seat),(seat,lower),(lower,panel),(lower,rear),(seat,liner),(lid,panel),(lid,rear),(lid,liner)]
 for i in range(2):
  ret='Pressed_Edge_Return_'+str(i);pairs +=[(ret,panel),(ret,rear),(ret,lower),(ret,lid)]
 contacts=[{'a':a,'b':b,'actual_crossing_tri_pairs':len(bs[a].overlap(bs[b]))}for a,b in pairs]
 hole_probes=[]
 for q in holes[tier]:
  u=q['u_rad'];pt=Vector(q['outer_center']);norm=Vector((math.sin(u)/.207,0,math.cos(u)/.193)).normalized()
  # True open punch centers: actual ray across 3mm closed sheet enters physical clearance gap before dark liner.
  ray=bs[panel].ray_cast(pt+norm*.017,-norm,.026)
  uw=u+.003;wn=Vector((math.sin(uw)/.207,0,math.cos(uw)/.193)).normalized();wp=Vector((.207*math.sin(uw),q['y_m']+.0307,-.065+.193*math.cos(uw)))
  wall=bs[panel].ray_cast(wp+wn*.017,-wn,.026)
  inside=bs[liner].ray_cast(pt+norm*.010,-norm,.060)
  hole_probes.append({'col':q['column'],'row':q['row'],'actual_open_center_clear':ray[0]is None,'adjacent_solid_web_crossing':wall[0]is not None,'actual_independent_liner_behind':inside[0]is not None,'liner_recess_from_outer_m':float(inside[3]-.010)if inside[0]is not None else None})
 negative={'lifted_liner_40mm_base_contact':len(bvh(*pp[liner],shift=(0,.040,0)).overlap(bs[seat]))}
 out[tier]={'contacts':contacts,'hole_probes':hole_probes,'negative':negative}
 print(tier,len(contacts),'missing',[(q['a'],q['b'])for q in contacts if not q['actual_crossing_tri_pairs']],'holes',sum(q['actual_open_center_clear']and q['adjacent_solid_web_crossing']and q['actual_independent_liner_behind']for q in hole_probes),'/',len(hole_probes),'negative',negative,flush=True)
(R/'proof/true-exported-assembly-and-through-hole-fits.json').write_text(json.dumps(out,indent=2)+'\n')
