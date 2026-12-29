"""Verify independent cap normals from the actual exported triangles of both revisions."""
import json,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def proof(root,tier):
 A=root/'production/Map001/Props/B-TRASH_CAN_DUMPSTER-004/meshes';reports={}
 for p in sorted(A.glob('*_'+tier+'.obj')):
  vs=[];norm=[];parts={};name=''
  for l in p.read_text().splitlines():
   if l.startswith('o '):name=l[2:];parts[name]=[]
   elif l.startswith('v '):vs.append(list(map(float,l.split()[1:])))
   elif l.startswith('vn '):norm.append(list(map(float,l.split()[1:])))
   elif l.startswith('f '):parts[name].append([list(map(int,k.split('/')))for k in l.split()[1:]])
  v=np.array(vs);n=np.array(norm)
  for name,f in parts.items():
   if not any(tag in name for tag in ['Removable_Front_Access_Panel','Raised_Original_Label_Face','Etched_Badge_Metal_Rim']):continue
   a=np.array(f);coords=v[a[:,:,0]-1];face=np.cross(coords[:,1]-coords[:,0],coords[:,2]-coords[:,0]);face/=np.linalg.norm(face,axis=1)[:,None]
   ids=np.abs(face[:,2])>.999999
   ng=n[a[:,:,2]-1];dots=np.sum(ng[ids]*face[ids,None,:],axis=2)
   err=np.degrees(np.arccos(np.clip(dots,-1,1)))
   reports[name]={'true_cap_triangles':int(ids.sum()),'max_corner_normal_angle_deg':float(err.max()),'nonplanar_normal_corners':int((err>.05).sum())}
 return reports
out={}
for tier in ('Near','Far'):
 old=proof(R.parent/'sorting',tier);new=proof(R,tier)
 assert all(p['nonplanar_normal_corners']==0 for p in new.values())
 assert any(p['nonplanar_normal_corners']>0 for p in old.values())
 out[tier]={'original':old,'corrected':new}
 print(tier,'old mismatched cap corners',sum(p['nonplanar_normal_corners']for p in old.values()),'new',sum(p['nonplanar_normal_corners']for p in new.values()),'corrected planar cap triangles',sum(p['true_cap_triangles']for p in new.values()))
(R/'proof/true-exported-planar-normals.json').write_text(json.dumps(out,indent=2)+'\n')
