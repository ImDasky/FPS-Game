"""Compare actual imported Godot mesh UV and full face elevation at matching real world sockets.
Negative control compares the preserved R1 incorrect phase and local wall mounting."""
import numpy as np,json,sys
from pathlib import Path
P,O=map(Path,sys.argv[1:]);rows=[]
def load(k):
 return np.fromfile(P/(k+'.xyz'),'<f4').reshape(-1,3),np.fromfile(P/(k+'.uv'),'<f4').reshape(-1,2),np.fromfile(P/(k+'.idx'),'<i4').reshape(-1,3)
def curve(k,bound_axis,edge,normal_axis,plane):
 v,uv,ix=load(k);t=v[ix];n=np.abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]));main=n[:,normal_axis]>.25*np.max(n,axis=1);ids=ix[main].ravel();a=v[ids]
 sel=(abs(a[:,bound_axis]-edge)<2e-6)&(abs(a[:,normal_axis]-plane)<.0005)
 i=ids[sel];assert len(i)>3,(k,edge,plane,len(i));a=v[i];q=uv[i];v0=np.column_stack([a[:,1],a[:,normal_axis],q]);return v0[np.argsort(v0[:,0],kind='stable')]
def interp(c,h):
 y,idx=np.unique(c[:,0],return_index=True);return np.column_stack([np.interp(h,y,c[idx,j])for j in range(1,4)])
h=np.linspace(.001,2.999,241)
for tier in ['Near','Far']:
 for label,bound,edge,normal,plane,oldx,oldz,offset in [
 ('front-out',0,0,2,0,4,.25,-.25),('front-in',0,0,2,-.25,4,0,-.25),
 ('return-out',2,-.5,0,.5,0,.25,.25),('return-in',2,-.5,0,.25,0,0,.25)]:
  a=interp(curve('prior'+tier,0,oldx,2,oldz),h);a[:,0]+=offset
  b=interp(curve('TrowelgateR2'+tier,bound,edge,normal,plane),h)
  c=interp(curve('Trowelgate'+tier,bound,edge,normal,plane),h)
  diff=b[:,1:]-a[:,1:];err=np.abs(diff-np.round(diff));neg=c[:,1:]-a[:,1:];neg=np.abs(neg-np.round(neg))
  e=float(np.max(err));de=float(np.max(abs(b[:,0]-a[:,0]))*1000);nn=float(neg.max())
  assert e<.00015 and de<.06 and nn>.05,(tier,label,e,de,nn)
  rows.append({'tier':tier,'socket_face':label,'stations':len(h),'max_uv_phase_error':e,'max_depth_datum_mm':de,'R1_wrong_phase_max_normalized':nn})
res={'asset':'A-CORNER-003 R2','source':'Actual imported Mesh index/UV arrays from six native resources; both original socket coordinates measured and all source height sample curves registered. Negative control uses R1 actual source.','sample_count':sum(r['stations']for r in rows),'rows':rows}
O.write_text(json.dumps(res,indent=2)+'\n');print(res)
