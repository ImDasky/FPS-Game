"""Physical coverage tests on true imported Godot meshes (not proxy collider planes).
Use Blender -b -t 1 --python ... -- CHECKS. No asset regenerated or filtered."""
import sys,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
r=Path(sys.argv[sys.argv.index('--')+1]);results={};passed=True
def read(f):
 data=json.loads(f.read_text());q=data['indices'];return BVHTree.FromPolygons(data['vertices'],[(q[i],q[i+2],q[i+1]) for i in range(0,len(q),3)],all_triangles=True)
def down(bvs,x,z,back=False):
 o=Vector((x,.4 if back else -.4,z));v=Vector((0,-1 if back else 1,0));hits=[]
 for k,b in bvs.items():
  p,no,idx,d=b.ray_cast(o,v,1.)
  if p:hits.append((d,k,p.y,tuple(no)))
 return min(hits) if hits else None
for tier in ['Near','Far']:
 bvs={p.name.split('-')[1].split('.')[0]:read(p) for p in sorted(r.glob(tier+'-*.geometry.json'))}
 assert len(bvs)==5,bvs.keys()
 open_sample=[];seat=[];backs=[];body=[];st=[]
 for k in range(128):
  th=(k+.29)*2*math.pi/128;t=(math.cos(th),math.sin(th))
  for radius in [.008,.021,.041,.05,.0535,.0565,.0576]:
   x,z=2+radius*t[0],2+radius*t[1];open_sample.append(down(bvs,x,z) is None and down(bvs,x,z,True) is None)
  for radius in [.0606,.0635,.067,.0698,.0720]:
   x,z=2+radius*t[0],2+radius*t[1];h=down(bvs,x,z);seat.append([h[1],h[2],h[3][1]] if h else ['MISSING',-999,0])
  for radius in [.0584,.0590,.0596,.070,.0762,.0789,.081,.0850,.0960]:
   x,z=2+radius*t[0],2+radius*t[1];h=down(bvs,x,z);body.append(h is not None)
  x,z=2+.091*t[0],2+.091*t[1];h=down(bvs,x,z,True);backs.append(h[2] if h else -999.)
 # Deterministic staggered coverage over complete four-metre bay, constrained to outside the deliberate hole.
 tested=0;bad=[]
 for i in range(71):
  for j in range(73):
   x=(i+.31+(j%3)*.068)*4/71;z=(j+.46)*4/73
   if math.hypot(x-2,z-2)<.0585:continue
   tested+=1
   if down(bvs,x,z) is None or down(bvs,x,z,True) is None:bad.append([x,z])
 for z in [.145,.501,.967,1.40,1.775,2.38,2.68,3.09,3.825]:
  for side in (1.,-1.):
   vals=[]
   for x in (.9,1.369,1.4):
    xx=x if side==1 else 4-x;h=down(bvs,xx,z);vals.append((h[1],h[2]) if h else ('MISSING',-99.))
   st.append(vals)
 jointok=sum(a[0][0]=='SteppedDoubleSoffitFields' and abs(a[0][1]-.0045)<.00004 and a[1][0]=='ServiceCeilingSubstrate' and abs(a[1][1]-.019)<.00004 and a[2][0]=='PiercedCentralServiceCassette' and abs(a[2][1]-.0015)<.00004 for a in st)
 actual=np.array([x[1] for x in seat]);norms=np.array([x[2] for x in seat])
 e={'actual_original_meshes':len(bvs),'open_bore_test_radii_m':[.008,.021,.041,.05,.0535,.0565,.0576],'true_open_bidirectional':int(sum(open_sample)),'expected_open':len(open_sample),'single_spun_seat_hits':sum(x[0]=='SpunServiceSocketReturn' for x in seat),'total_seat':len(seat),'seat_y_mm':(float(actual.min()*1000),float(actual.max()*1000)),'worst_room_facing_seat_normal_dot':float(-norms.max()),'material_continuous_beyond_bore_samples':int(sum(body)),'material_continuous_beyond_bore_total':len(body),'core_top_height_mm_minmax':[1000*min(backs),1000*max(backs)],'coverage_field_fully_hit':tested-len(bad),'field_tested':tested,'unintended_open_stations':bad,'longitudinal_true_shadow_joint_sections':jointok,'longitudinal_sections_total':len(st),'geometry_sections_m':[list(x) for x in st[0]],'intended_depths':'flank underside +4.5mm; deliberate 8mm wide channel inside exposes actual substrate at +19mm; centre service pan +1.5mm. Main 116mm circular opening stays clear.'}
 passed=passed and all(open_sample) and e['single_spun_seat_hits']==len(seat) and np.max(np.abs(actual))<.000012 and e['worst_room_facing_seat_normal_dot']>.998 and all(body) and min(backs)>.15998 and not bad and jointok==len(st)
 results[tier]=e
J={'asset':'A-CEILING-002','pass':bool(passed),'scope':'Actual Godot geometry only, separate from coarser static overhead collision or optional O-ILIGHT-006. No image or illumination assertion.','tests':results}
(r/'actual-multi-surface-cover-and-datum.json').write_text(json.dumps(J,indent=2)+'\n');print('ORIGINAL_GEOMETRY',passed,[(q,results[q]['true_open_bidirectional'],results[q]['coverage_field_fully_hit'],results[q]['longitudinal_true_shadow_joint_sections']) for q in results]);sys.exit(0 if passed else 4)
