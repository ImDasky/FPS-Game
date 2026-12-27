from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parents[1];ans={}
for tier in ['Near','Far']:
 v=[];f=[]
 for l in (P/'production/meshes'/f'SM_Avenwood_{tier}.obj').read_text().splitlines():
  if l.startswith('v '):v.append(tuple(map(float,l[2:].split())))
  if l.startswith('f '):f.append(tuple(int(z.split('/')[0])-1 for z in l[2:].split()))
 a,b,c=np.array(v)[np.array(f)].transpose((1,0,2));ab=b-a;ac=c-a;d=ab[:,0]*ac[:,2]-ab[:,2]*ac[:,0]
 use=abs(d)>1e-14;a,ab,ac,d=[q[use]for q in [a,ab,ac,d]]
 sec=[]
 for x in [-.092,-.037,.022,.072,.100]:
  for z in [-.025,.004,.023]:
   dx=x-a[:,0];dz=z-a[:,2];u=(dx*ac[:,2]-dz*ac[:,0])/d;w=(ab[:,0]*dz-ab[:,2]*dx)/d;take=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6);y=np.sort((a[:,1]+ab[:,1]*u+ac[:,1]*w)[take]);y=y[np.r_[True,np.diff(y)>4e-6]]if len(y)else y
   if len(y)==2 and y[1]-y[0]>.0016:sec.append({'xz':[x,z],'y':y.tolist()})
 assert len(sec)>=10,(tier,sec)
 ans[tier]=sec
(P/'proof/sections.json').write_text(json.dumps(ans,indent=2)+'\n')
