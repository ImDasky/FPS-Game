"""Audit exact native physical boundary and positive orientation per closed part. No smoothing/welding geometry repairs."""
from pathlib import Path
from collections import Counter
import numpy as np,json
r=Path(__file__).resolve().parents[1];E=r/'evidence'
def stat(d,role,eps):
 p=np.asarray(d['p'],dtype=np.float32);f=np.array(d['i'],int).reshape(-1,3);n=np.asarray(d['n']);a=np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1)/2
 if eps: q=np.rint(p.astype(float)/eps).astype('int64')
 else:q=p
 pts,ix=np.unique(q,axis=0,return_inverse=True);ii=ix[f]
 es=np.vstack([ii[:,[0,1]],ii[:,[1,2]],ii[:,[2,0]]]);s=np.sort(es,axis=1);keys,iv,counts=np.unique(s,axis=0,return_inverse=True,return_counts=True);dirsum=np.bincount(iv,weights=np.where(es[:,0]<es[:,1],1.,-1.))
 # Closed touching solids (e.g. bedding pieces meeting at ends) may share edges with four triangles. Report rather than conceal.
 normals=n[f].sum(axis=1);nr=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
 return dict(role=role,triangles=len(f),zero_area=int(np.sum(a<=1e-11)),single=int((counts==1).sum()),four_or_more=int((counts>=4).sum()),edge_reversals_unbalanced=int((dirsum!=0).sum()),native_normal_facing_bad=int((np.sum(normals*nr,axis=1)>1e-9).sum()),extent=[p.min(axis=0).tolist(),p.max(axis=0).tolist()],minimum_area_m2=float(a.min()),signed_physical_volume_m3=float(-np.sum(np.sum(p[f[:,0]]*np.cross(p[f[:,1]],p[f[:,2]]),axis=1))/6))
o={}
for l in ['Near','Far']:
 d=json.loads((E/(l+'-native.json')).read_text());o[l]={}
 for eps in [0.,1e-7,1e-6,1e-5]:o[l][str(eps)]=[stat(z,r,eps)for r,z in zip(['cast panels','limestone rails','bed','soil'],d)]
print([(l,[(v['single'],v['four_or_more'],v['edge_reversals_unbalanced'],v['native_normal_facing_bad']) for v in a['0.0']])for l,a in o.items()]);(E/'physical-mesh-inspection.json').write_text(json.dumps(o,indent=2)+'\n')
