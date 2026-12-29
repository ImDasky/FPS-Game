"""Independent assembly membership from actual exported triangle sets; R1 control and R1.1 candidate. Positive original wrist/saddle union attach, missing-carrier negative is explicitly measured in both LODs."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
import sys,json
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
args=sys.argv[sys.argv.index('--')+1:];old,new=map(lambda v:Path(v).resolve(),args);report=[]
def group(n):
 for i,c in enumerate(['green','amber','red'],1):
  if n.startswith('Chamber_'+str(i)+'_') or n=='Signed_open_visor_'+str(i) or n=='Molded_convex_optical_lens_'+c:return i
 return 0
def get(root,tier):
 pp={}
 for f in (root/'production/Map001/Props/B-TRAFFIC_LIGHT-001/meshes').glob('*_'+tier+'.obj'):pp.update(loadgrouped(f))
 return pp
def parse(tier):
 before=get(old,tier);after=get(new,tier);assert all(before[n]==after[n] for n in before)
 t={n:tree(p) for n,p in after.items()};g2=[n for n in before if group(n)==2];rest=[n for n in before if group(n)!=2]
 nlegacy=sum(ct(t[x],t[y])for x in g2 for y in rest)
 nominal=min(min(v[1]for v in before[n][0])for n in g2)-max(max(v[1]for v in before[n][0])for n in before if group(n)==1)
 spine='Continuous_three_cell_folded_rear_carrier'
 pairs=[];out=[]
 for k in range(1,4):
  shell=f'Chamber_{k}_dished_moulded_service_back';saddle='Carrier_saddle_at_housing_'+str(k)
  own=ct(t[saddle],t[shell]);track=ct(t[saddle],t[spine]);returns=ct(t[spine],t[shell]);pairs.append({'housing':k,'saddle_rear_cover':own,'saddle_to_continuous_rail':track,'rail_return_into_cover':returns,'pass':own>0 and track>0})
 for k in (1,2):
  direct=ct(t[spine],t['Bent_support_arm_'+str(k)]);br=ct(t[spine],t['Back_return_boss_'+str(k)]);out.append({'end_bracket':k,'arm_to_continuous_rail':direct,'end_boss_to_rail':br,'pass':max(direct,br)>0})
 return {'tier':tier,'original_middle_all_external_crossing_pairs':nlegacy,'original_lower_to_middle_min_y_gap_mm':nominal*1000,'unchanged_original_mesh_parts':len(before),'added_closed_mesh_parts':len(after)-len(before),'housing_contacts':pairs,'support_contacts':out,'pass':not nlegacy and nominal>.001 and all(x['pass']for x in pairs+out)}
for tier in ['Near','Far']:report.append(parse(tier))
out={'asset':'B-TRAFFIC_LIGHT-001','scope':'Decorative, assembled triangle geometry only. Original negative contains the exact exported old meshes without the novel visible carrier. No real equipment load or control function asserted.','results':report}
(new/'proof/registered-three-cell-carrier.json').write_text(json.dumps(out,indent=2)+'\n');print('BRIAR_CARRIER_RESULT',json.dumps(report))
