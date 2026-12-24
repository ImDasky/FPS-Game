from pathlib import Path
import numpy as np,json
r=Path(__file__).resolve().parents[1];j=json.loads((r/'host/runtime/native-meshes.json').read_text())
out={}
for lod,z in j.items():
 z=z[0];p=np.array(z['p']);u=np.array(z['u']);i=np.array(z['ix']).reshape(-1,3);f=p[i];uv=u[i];a=f[:,1]-f[:,0];b=f[:,2]-f[:,0];x=uv[:,1]-uv[:,0];y=uv[:,2]-uv[:,0];det=x[:,0]*y[:,1]-x[:,1]*y[:,0]
 du=(a*y[:,1,None]-b*x[:,1,None])/det[:,None];dv=(-a*y[:,0,None]+b*x[:,0,None])/det[:,None];vals=np.linalg.svd(np.stack([du,dv],axis=2),compute_uv=False);ratio=vals[:,0]/vals[:,1];cent=f.mean(1);area=np.linalg.norm(np.cross(a,b),axis=1)/2
 mask=(cent[:,1]>.095)&(cent[:,1]<.379);row={}
 for name,m in [('shaft',mask),('rails',~mask)]:
  j0=ratio[m];weight=area[m];o=np.argsort(j0);cum=np.cumsum(weight[o])/weight.sum()
  row[name]={'triangles':int(len(j0)),'weighted_p50_p95_p99_ratio':np.interp([.5,.95,.99],cum,j0[o]).tolist(),'max_ratio':float(j0.max()),'surface_area_fraction_ratio_gt2':float(weight[j0>2].sum()/weight.sum())}
 out[lod]=row
q={'asset':'D-RAIL-002 R2','scope':'Physical UV0 Jacobian anisotropy across actual native limestone mesh, area-weighted. Measures chart distortion, not visual texture quality or actual GPU raster.','lods':out}
(r/'evidence/uv-metric.json').write_text(json.dumps(q,indent=2)+'\n');print(out)
