"""Independent analysis of delivered decimal OBJ bytes. Chooses disjoint sample sites in the physical three-dimensional shells, shared by both LODs, with a flattened-surface negative."""
from pathlib import Path
import numpy as np,json,sys
P=Path(__file__).resolve().parents[1];from form import parts
def obj(p):
 v=[];f=[]
 for l in p.read_text().splitlines():
  if l.startswith('v '):v.append(list(map(float,l[2:].split())))
  elif l.startswith('f '):f.append([int(k.split('/')[0])-1 for k in l[2:].split()])
 return np.array(v),np.asarray(f)
def hits(a,b,c,x,z):
 aa=b[:,[0,2]]-a[:,[0,2]];bb=c[:,[0,2]]-a[:,[0,2]];q=np.array([x,z])-a[:,[0,2]];det=aa[:,0]*bb[:,1]-aa[:,1]*bb[:,0];safe=np.where(abs(det)>1e-13,det,1.);u=(q[:,0]*bb[:,1]-q[:,1]*bb[:,0])/safe;v=(aa[:,0]*q[:,1]-aa[:,1]*q[:,0])/safe;mask=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)&(abs(det)>1e-13)
 yy=np.sort((a[:,1]+(b[:,1]-a[:,1])*u+(c[:,1]-a[:,1])*v)[mask]);return yy[np.r_[True, np.diff(yy)>.000003]] if len(yy) else yy
result={}
for k in parts:
 n=k['n'];geo={};raw={}
 for t in ['Near','Far']:
  v,f=obj(P/f'production/meshes/{t}_{n}.obj');geo[t]=(v[f[:,0]],v[f[:,1]],v[f[:,2]]);raw[t]=v
 v=raw['Near'];lo=v.min(0);hi=v.max(0);stations=[];targets=np.array([[.285,.27],[.55,.57],[.72,.39],[.40,.76]])
 g=np.stack(np.meshgrid(np.linspace(.15,.85,12),np.linspace(.15,.85,12)),axis=2).reshape((-1,2))
 for q in targets:
  for u,w in g[np.argsort(np.sum((g-q)**2,axis=1))]:
   pos=lo[[0,2]]+(hi[[0,2]]-lo[[0,2]])*[u,w];hh={t:hits(*geo[t],*pos)for t in geo}
   if not all(len(v)==2 and .0013<v[1]-v[0]<.02 for v in hh.values()):continue
   if max(abs((hh['Near']-hh['Far'])))>.00115:continue
   if any(np.linalg.norm(np.array(s['xz_m'])-pos)<.002 for s in stations):continue
   stations.append({'xz_m':pos.tolist(),'near_y_m':hh['Near'].tolist(),'far_y_m':hh['Far'].tolist(),'negative_y_scale':.012});break
 assert len(stations)==4,n
 result[n]={'stations':stations,'reference_lowest':{t:raw[t][np.argmin(raw[t][:,1])].tolist()for t in raw}}
(P/'proof/sections.json').write_text(json.dumps(result,indent=2)+'\n')
