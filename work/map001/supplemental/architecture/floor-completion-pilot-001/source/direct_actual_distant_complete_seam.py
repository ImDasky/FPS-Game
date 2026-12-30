import numpy as np,json,sys
from pathlib import Path
d=json.loads(Path(sys.argv[1]).read_text());p=np.array([v['pos']for v in d['DistantTile']['all_actual_native_vertices']],float);q=np.array([v['pos']for v in d['DistantCollar']['all_actual_native_vertices']],float);rows={}
for x,z in [(.1525,.1525),(1.8475,.1525),(1.8475,1.8475),(.1525,1.8475)]:
 target=np.array([x,z]);a=p[np.linalg.norm(p[:,[0,2]]-target,axis=1)<.00005];a=a[a[:,1]>-.006];assert len(a)>0
 b=q[np.linalg.norm(q[:,[0,2]]-target,axis=1)<.00005];b=b[b[:,1]>-.006];assert len(b)>0
 er=np.linalg.norm(a[:,None,:]-b[None,:,:],axis=2).min(1);rows[f'{x},{z}']={'source_actual_vertices':a.tolist(),'collar_actual_vertices':b.tolist(),'max_actual_native_distance_m':float(er.max()),'pass':bool(er.max()<.00008)}
Path(sys.argv[2]).write_text(json.dumps({'scope':'Actual complete decoded distant native mesh vertices compared at all four authored shared corners; same frozen physical maximum 0.08mm. Previous filtered source export omitted a genuinely float-shifted corner, and earlier failure remains. No visual optics claim.','checks':rows,'failed':[k for k,v in rows.items()if not v['pass']]},indent=2)+'\n');print([(k,v['max_actual_native_distance_m'],v['pass'])for k,v in rows.items()])
