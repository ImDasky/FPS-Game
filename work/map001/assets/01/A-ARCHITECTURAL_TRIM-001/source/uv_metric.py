"""Computes native textured triangle anisotropy, with no renderer or material substitution."""
import numpy as np,json,sys
from pathlib import Path
P=Path(sys.argv[1]);d=json.load(open(P)); v=np.array(d['verts']);u=np.array(d['uv'])*1.4; ids=np.array(d['indices']).reshape(-1,3);pp=v[ids];t=u[ids];e=pp[:,1]-pp[:,0];f=pp[:,2]-pp[:,0];en=np.linalg.norm(e,axis=1);f0=(e*f).sum(1)/en;hn=np.linalg.norm(f-(f0/en)[:,None]*e,axis=1)
m=np.zeros((len(pp),2,2));m[:,0,:]=(t[:,1]-t[:,0])/en[:,None];m[:,1,:]=((t[:,2]-t[:,0])-f0[:,None]*m[:,0,:])/hn[:,None];sing=np.linalg.svd(m,compute_uv=False);rat=sing[:,0]/sing[:,1];n=np.cross(f,e);n/=np.linalg.norm(n,axis=1)[:,None];pos=pp.mean(1);front=(pos[:,2]>.161)&(np.abs(pos[:,0])<.18)
out={}
for name,mask in [('all',np.ones(len(pp),bool)),('front',front),('street_plus_return',n[:,2]>.18),('sides',np.abs(n[:,0])>.7),('shoulder',front&(pos[:,1]>.102)&(pos[:,1]<.19))]:
    out[name]={str(percent):round(float(np.percentile(rat[mask],percent)),4) for percent in (50,90,95,99,100)}
print(json.dumps(out,indent=2))
