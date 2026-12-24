"""Independent area-weighted metric at the original 1.4m material scale on Godot CPU native triangles."""
import numpy as np,sys,json
from pathlib import Path
p=Path(sys.argv[1]);r={}
def qa(val,a):
 idx=np.argsort(val);v=val[idx];xa=np.cumsum(a[idx]);return {f'p{n}':float(np.interp(n*xa[-1]/100,xa,v)) for n in [5,50,90,95,99,100]}
for file in sorted(p.glob('*.readback.json')):
 d=json.loads(file.read_text());v=np.array(d['p']);uv=np.array(d['uv'])*1.4;id=np.array(d['idx']).reshape(-1,3);x=v[id];t=uv[id];ex=x[:,1]-x[:,0];ey=x[:,2]-x[:,0];el=np.linalg.norm(ex,axis=1);exn=ex/el[:,None];dx=np.sum(exn*ey,axis=1);h=np.linalg.norm(ey-dx[:,None]*exn,axis=1);a=el*h*.5
 m=np.zeros((len(id),2,2));m[:,0,:]=(t[:,1]-t[:,0])/el[:,None];m[:,1,:]=((t[:,2]-t[:,0])-dx[:,None]*m[:,0,:])/h[:,None]
 s=np.linalg.svd(m,compute_uv=False);ratio=s[:,0]/s[:,1];g=np.cross(ey,ex);g/=np.linalg.norm(g,axis=1)[:,None];pos=x.mean(axis=1)
 breakdown={}
 for n,k in [('whole',np.ones(len(id),dtype=bool)),('walkup_crown',g[:,1]>.80),('skirt',np.abs(g[:,1])<.48),('turned_90deg',(pos[:,0]>.805)&(pos[:,0]<1.197)&(pos[:,2]>-.205)&(pos[:,2]<.172))]:
  if k.any():breakdown[n]={'area_m2':float(a[k].sum()),'uv_anisotropy':qa(ratio[k],a[k]),'density_geometric_mean':qa(np.sqrt(s[k,0]*s[k,1]),a[k])}
 r[file.stem]=breakdown
(p/'scan-wrap.json').write_text(json.dumps(r,indent=2)+'\n');print({k:(round(b['whole']['uv_anisotropy']['p95'],3),round(b['walkup_crown']['uv_anisotropy']['p95'],3),round(b['skirt']['uv_anisotropy']['p95'],3)) for k,b in r.items()})
