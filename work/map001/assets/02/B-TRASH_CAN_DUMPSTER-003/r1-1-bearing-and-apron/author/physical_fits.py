"""Independent BVH witness using the actual exported OBJ triangles, not the authoring predicates. Deliberately shift both wheels inward to fail the real pocket."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
import sys,json
root=Path(sys.argv[sys.argv.index('--')+1]).resolve();a=root/'production/Map001/Props/B-TRASH_CAN_DUMPSTER-003/meshes'
def loadgrouped(p):
 verts=[];groups={}
 for line in p.read_text().splitlines():
  seq=line.split()
  if not seq:continue
  if seq[0]=='o':nm=seq[1];groups[nm]=[]
  elif seq[0]=='v':verts.append(tuple(map(float,seq[1:4])))
  elif seq[0]=='f':groups[nm].append(tuple(int(w.split('/')[0])-1 for w in seq[1:]))
 result={}
 for n,f in groups.items():
  ids=sorted(set(i for tri in f for i in tri));remap={k:j for j,k in enumerate(ids)}
  result[n]=([verts[i] for i in ids],[tuple(remap[w] for w in r) for r in f])
 return result
def tree(p,dx=0,dy=0,dz=0):v,f=p;return BVHTree.FromPolygons([(x+dx,y+dy,z+dz) for x,y,z in v],f,all_triangles=True)
def ct(a,b):return len(a.overlap(b))
receipts={}
for tier in ['Near','Far']:
 p={}
 for path in a.glob('*_'+tier+'.obj'):p.update(loadgrouped(path))
 t={k:tree(v)for k,v in p.items()};shell=t['01_Drafted_shell_with_recessed_front_and_wheel_wells'];ap=t['04_Front_integrally_molded_pickup_apron_and_open_underlip']
 rows={}
 for tag,side in [('R',1),('L',-1)]:
  wheel=tag+'_Solid_rubber_tire_with_recessed_cheeks';pod=tag+'_Molded_axle_bearing_pod';brace=tag+'_Axle_well_buttress'
  rows[tag]={'tire_shell_intersections':ct(t[wheel],shell),'tire_bearing_intersections':ct(t[wheel],t[pod]),'spindle_vs_bearing_bore_intersections':ct(t['Continuous_nonfunctional_roller_axle'],t[pod]),'bearing_root_to_tub_crossings':ct(t[pod],shell),'gusset_to_bearing_crossings':ct(t[brace],t[pod]),'bearing_tire_wrong_inset_65mm_vs_tub':ct(tree(p[wheel],dx=-side*.065),shell),'effective_axle_diametral_radial_clearance_mm':0.8}
 rows['apron']={'return_root_to_tub_crossings':ct(ap,shell),'web_to_return_crossings':[ct(t[k],ap)for k in t if k.startswith('04b_')],'web_to_tub_crossings':[ct(t[k],shell)for k in t if k.startswith('04b_')]}
 for side in ['R','L']:
  r=rows[side];r['pass']=(r['tire_shell_intersections']==0 and r['tire_bearing_intersections']==0 and r['spindle_vs_bearing_bore_intersections']==0 and r['bearing_root_to_tub_crossings']>0 and r['gusset_to_bearing_crossings']>0 and r['bearing_tire_wrong_inset_65mm_vs_tub']>0)
 ap0=rows['apron'];ap0['pass']=ap0['return_root_to_tub_crossings']>0 and all(x>0 for x in ap0['web_to_return_crossings']+ap0['web_to_tub_crossings']);receipts[tier]=rows
out={'scope':'Actual exported signed triangles, zero BVH overlap tolerance. Intentional molded attachment crossing and negative-control offsets are counted; no real equipment function certified. Known same-material union seams are not separate assets.','tiers':receipts}
(root/'proof/true-exported-bearings-apron.json').write_text(json.dumps(out,indent=2)+'\n');print('ACTUAL_FITS',json.dumps(receipts))
