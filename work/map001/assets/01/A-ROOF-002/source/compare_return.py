"""Compare complete unindexed production triangle corner streams, not combined file hashes liable to change on UV vertex splitting."""
import json,sys,hashlib
import numpy as np
from pathlib import Path
old,new=map(Path,sys.argv[1:3]);last,now=[json.loads((d/'scan-wrap.json').read_text()) for d in (old,new)]
r={};
for n in ['WestRun-Near','WestRun-Far','ReturnedCasting-Near','ReturnedCasting-Far','JointA-Near','JointA-Far']:
 mats=[]
 for d in (old,new):
  p=json.loads((d/(n+'.readback.json')).read_text());ids=np.asarray(p['idx'])
  mats.append([np.asarray(p[k],dtype='<f4')[ids] for k in ['p','n','uv']])
 q={}; 
 for i,kind in enumerate(['positions','normals','UVs']):
  a=mats[0][i];b=mats[1][i];assert a.shape==b.shape
  q[kind]={'corners':int(a.shape[0]),'changed':int(np.count_nonzero(np.any(a!=b,axis=1))),'earlier_sha256':hashlib.sha256(a.tobytes()).hexdigest(),'revised_sha256':hashlib.sha256(b.tobytes()).hexdigest()}
 q['area_weighted_95th_anisotropy_before_after']=[x[n+'.readback']['whole']['uv_anisotropy']['p95'] for x in (last,now)]
 assert q['positions']['changed']==0 and q['normals']['changed']==0
 r[n]=q
(new/'corrected-corner-wrap.json').write_text(json.dumps({'scope':'Actual native R2 vs current R3, same complete indexed triangle positions/normals expanded per corner. Separate engine Mikk regeneration gate.','roles':r},indent=2)+'\n')
