"""Independent actual source compare: establish retained broad face under rigid rest adjustment."""
from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parents[1];old=P.parent/'Avenwood-R2';data={}
def vs(p):return np.array([tuple(map(float,q[2:].split()))for q in p.read_text().splitlines()if q.startswith('v ')])
for t in ['Near','Far']:
 f='production/meshes/SM_Avenwood_'+t+'.obj';a=vs(old/f);b=vs(P/f);core=a[:,0]<.074;bp=b[:len(a)];ac=a[core].mean(0);bc=bp[core].mean(0);U,S,Vh=np.linalg.svd((bp[core]-bc).T@(a[core]-ac));Q=U@Vh
 aligned=(b-bc)@Q+ac;d=np.linalg.norm(aligned[:len(a)]-a,axis=1)*1000
 nd=len(a)//2
 data[t]={'unchanged_outside_end_vertices':int(core.sum()),'retained_broad_face_max_aligned_um':float(d[core].max()*1000),'extra_terminating_fracture_ring_vertices':len(b)-len(a),'max_actual_end_displacement_mm':float(np.max(d)),'max_actual_underside_mm':float(np.max(d[:nd])),'max_actual_upper_face_mm':float(np.max(d[nd:])), 'changed_beyond10um_count':int((d>.01).sum())}
 assert d[core].max()<.006 and len(b)>len(a) and np.max(d)>1
(P/'proof/local-end-delta.json').write_text(json.dumps(data,indent=2)+'\n');print(data)
