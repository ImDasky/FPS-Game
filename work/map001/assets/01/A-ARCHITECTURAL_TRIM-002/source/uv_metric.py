"""Per-physical-area proportions of actual Godot native mesh UV deformation; known tile size 2m."""
import numpy as np,json,sys
from pathlib import Path
p=Path(sys.argv[1]); out={'method':'Per-face physical→2m UV Jacobian singular values; triangle area-weighted percentiles. Exposure labels are object space, not visibility or painted images.'}
for tag in ['Near','Far','FinishedStopNear','FinishedStopFar']:
 d=json.loads((p/(tag+'.readback.json')).read_text());q=np.asarray(d['idx']).reshape(-1,3);v=np.asarray(d['p'])[q];t=2*np.asarray(d['uv'])[q];e=v[:,1]-v[:,0];f=v[:,2]-v[:,0]
 l=np.linalg.norm(e,axis=1);x=np.sum(f*e,axis=1)/l;hh=np.linalg.norm(f-(x/l)[:,None]*e,axis=1);A=l*hh/2;du=(t[:,1]-t[:,0])/l[:,None];dv=((t[:,2]-t[:,0])-x[:,None]*du)/hh[:,None];S=np.linalg.svd(np.stack([du,dv],axis=1),compute_uv=False);ratio=S[:,0]/S[:,1];norm=np.cross(f,e);norm/=np.linalg.norm(norm,axis=1)[:,None];c=v.mean(1)
 exposed=(c[:,2]>.0001)&(c[:,1]<.1839); terminal=exposed&(c[:,0]>1.8481)&(c[:,0]<1.9999)
 def stat(mask):
  ii=np.where(mask)[0];ii=ii[np.argsort(ratio[ii])];es=A[ii];ww=(np.cumsum(es)-.5*es)/es.sum();pr=np.interp([.5,.95,.99],ww,ratio[ii]);return {'triangles':int(len(ii)),'area_m2':round(float(es.sum()),6),'p50':round(float(pr[0]),3),'p95':round(float(pr[1]),3),'p99':round(float(pr[2]),3),'max':round(float(ratio[ii].max()),3)}
 out[tag]={'all':stat(np.ones(len(q),bool)),'visible_profile':stat(exposed)}
 if terminal.any():out[tag]['exposed_terminal']=stat(terminal)
(p/'uv-stretch.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
