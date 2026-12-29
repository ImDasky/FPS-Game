"""Direct actual native triangle top-surface ray sampling both emitted LODs and same exact licensed stock donor surfaces. Measures geometry, not real road engineering, GPU or hardware timing."""
from pathlib import Path
import sys,struct,json,hashlib,numpy as np
r,foundation=map(Path,sys.argv[1:3]);sys.path.insert(0,str(r/'source'));from build_fenbarrow_diagonal import planar
reg=json.loads((r/'production/geometry-register.json').read_text())
def read(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);raw=b[n+28:];out={}
 def ac(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];d={'SCALAR':1,'VEC3':3}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*d,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,d)
 for node in j['nodes']:
  if 'mesh'not in node:continue
  arr=[]
  for q in j['meshes'][node['mesh']]['primitives']:arr.append(ac(q['attributes']['POSITION'])[ac(q['indices']).reshape(-1,3)].astype(float))
  out[node['name']]=np.concatenate(arr)
 return out
def ray_factory(t):
 v=t[:,:,[0,2]];a=v[:,1]-v[:,0];b=v[:,2]-v[:,0];d=a[:,0]*b[:,1]-a[:,1]*b[:,0];g=abs(d)>1.e-12;t,v,a,b,d=t[g],v[g],a[g],b[g],d[g];y=t[:,:,1]
 def sample(x,z):
  q=np.array([x,z])-v[:,0];u=(q[:,0]*b[:,1]-q[:,1]*b[:,0])/d;w=(a[:,0]*q[:,1]-a[:,1]*q[:,0])/d;m=(u>=-2e-6)&(w>=-2e-6)&(u+w<=1.000002)
  heights=y[:,0]+(y[:,1]-y[:,0])*u+(y[:,2]-y[:,0])*w
  return None if not m.any()else float(max(heights[m]))
 return sample
curve={};stock={};roles={'Road':'D-ROAD-001','RightCurb':'D-CURB-001','RightWalk':'D-SIDEWALK-001','LeftCurb':'D-CURB-001','LeftWalk':'D-SIDEWALK-001'}
for T in ['Near','Far']:
 mesh=read(r/'production'/('FenbarrowDiagonal-'+T+'.glb'))
 for role,id in roles.items():
  p=foundation/(id+'-'+T+'.glb');assert hashlib.sha256(p.read_bytes()).hexdigest()==reg['original_donor_sha256'][p.name];curve[(role,T)]=ray_factory(mesh[role]);stock[(role,T)]=ray_factory(list(read(p).values())[0])
def local(role,x,t):
 if role=='Road':return x,-(t%4)
 if role.startswith('Right'):return x-8,-(t%4)
 return -x,-4+(t%4)
sets={'Road':[.17,.6,2.,4.,6.,7.4,7.83],'RightCurb':[8.055,8.09,8.145],'LeftCurb':[-.055,-.09,-.145],'RightWalk':[8.29,8.45,9.15,9.7],'LeftWalk':[-.29,-.45,-1.15,-1.7]}
out={}
for role,xs in sets.items():
 differences=[];base=[];extra=[];n=0
 # avoid knowingly exact stock face cuts or boundaries; compare actual source top height, not claimed collision plane.
 for t in np.arange(.071,12.,.247):
  for x in xs:
   xx,zz=planar(x,t);near=curve[role,'Near'](xx,zz);far=curve[role,'Far'](xx,zz);u,v=local(role,x,t);sn=stock[role,'Near'](u,v);sf=stock[role,'Far'](u,v)
   assert all(y is not None for y in [near,far,sn,sf]),(role,t,x,near,far,sn,sf)
   dif=abs(near-far);bd=abs(sn-sf);differences.append(dif);base.append(bd);extra.append(abs(dif-bd));n+=1
 out[role]={'actual_cross_section_rays_each_tier':n,'max_actual_near_far_height_difference_m':max(differences),'max_original_stock_near_far_height_difference_m':max(base),'p95_actual_near_far_height_difference_m':float(np.quantile(differences,.95)),'p95_original_stock_difference_m':float(np.quantile(base,.95)),'max_samplewise_absolute_donor_difference_delta_m':max(extra)}
 # Bound actual surface LOD differential by original measured donor envelope + conservative 1mm discretization; do not claim visual perfection.
 assert max(differences)<max(base)+.0015,(role,out[role])
terminal=[]
for role,xs in sets.items():
 for curr in ['Near','Far']:
  for other in ['Near','Far']:
   for t,opposite in [(0.002,3.998),(11.998,.002)]:
    for x in xs:
     xx,zz=planar(x,t);a=curve[role,curr](xx,zz);u,v=local(role,x,opposite);b=stock[role,other](u,v);u0,v0=local(role,x,t);a0=stock[role,curr](u0,v0)
     assert all(y is not None for y in [a,b,a0]);actual=abs(a-b);original=abs(a0-b)
     assert actual<=original+.0015,(role,curr,other,x,t,actual,original)
     terminal.append({'role':role,'curved_tier':curr,'stock_tier':other,'actual_grade_difference_m':actual,'original_stock_mate_grade_difference_m':original})
report={'per_actual_role':out,'actual_mixed_tier_terminal_source_grade_pairs':len(terminal),'actual_terminal_max_height_difference_m':max(x['actual_grade_difference_m']for x in terminal),'original_stock_terminal_baseline_max_difference_m':max(x['original_stock_mate_grade_difference_m']for x in terminal),'scope':'Actual visual triangle source height comparisons, not collision proxy or hardware performance; source-level intentional mortar/physical relief retained.'}
(r/'evidence/independent-actual-native-LOD-grade-compatibility.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
