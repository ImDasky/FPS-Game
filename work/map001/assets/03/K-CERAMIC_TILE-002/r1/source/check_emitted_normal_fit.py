"""Bounded independent audit: compare the original vendor normal under a planar reference to the final approximate world normal after applying the texel normal to the actual smooth imported-native-source surface. This is a CPU analytic bound, not GPU shading capture. Near and Far are measured independently. Exactly the same 8192 point set is used for both. Do not treat the spot render as proof that optical transfer is correct."""
from pathlib import Path
import numpy as np,json
from scipy.spatial import cKDTree
from scipy.stats import qmc
from scipy.ndimage import map_coordinates
from PIL import Image
r=Path(__file__).resolve().parents[1];P=r/'production'
im=[np.asarray(Image.open(P/n),float)/127.5-1 for n in ['dirty_tiles_nor_gl_2k.jpg','TEX_Bramridge_TrueGeometryResidualNormalGL.png']]
def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def sample(a,coords):return unit(np.array([map_coordinates(a[...,i],(coords.T*2048/2.26-.5)[::-1],order=1,mode='grid-wrap')for i in range(3)]).T)
def mesh(f):
 V=[];N=[];T=[];tn=[]
 for ln in f.open():
  if ln.startswith('v '):V.append(ln.split()[1:])
  elif ln.startswith('vn '):N.append(ln.split()[1:])
  elif ln.startswith('f '):
   ti=[s.split('/')for s in ln.split()[1:]];T.append([int(s[0])-1 for s in ti]);tn.append([int(s[2])-1 for s in ti])
 return np.asarray(V,float)[np.asarray(T)],np.asarray(N,float)[np.asarray(tn)]
def angles(f,xy):
 raw,n=mesh(f);q=raw[...,::2]; A=q[:,0]-q[:,2];B=q[:,1]-q[:,2];det=A[:,0]*B[:,1]-A[:,1]*B[:,0];tree=cKDTree(q.mean(1)); cn=[]
 for pt,fast in zip(xy,tree.query(xy,k=36)[1]):
  use=fast
  for attempt in range(2):
   C=pt-q[use,2];x=(C[:,0]*B[use,1]-C[:,1]*B[use,0])/det[use];y=(A[use,0]*C[:,1]-A[use,1]*C[:,0])/det[use];w=1-x-y;good=np.flatnonzero((x>=-1e-7)&(y>=-1e-7)&(w>=-1e-7))
   if len(good):break
   use=np.flatnonzero(np.all(q.min(1)<=pt+1e-7,axis=1)&np.all(q.max(1)>=pt-1e-7,axis=1))
  assert len(good)>0,(f,pt)
  h=good[0];j=use[h];cn.append(x[h]*n[j,0]+y[h]*n[j,1]+w[h]*n[j,2])
 N=unit(np.array(cn));T=unit(np.c_[np.ones(len(N)),-N[:,0]/N[:,1],np.zeros(len(N))]);B_=np.cross(N,T);o=sample(im[0],xy);target=o[:,[0,2,1]].copy();target[:,2]*=-1
 def calc(m):
  v=unit(m[:,0:1]*T+m[:,1:2]*B_+m[:,2:3]*N);return np.degrees(np.arccos((v*target).sum(1).clip(-1,1)))
 return calc(o),calc(sample(im[1],xy))
out={"scope":"CPU optical transfer estimate, interpolated actual emitted analytic normals, true UV orientation, normalized source RGB bilinear samples. This is not a native GPU frame. Metrics are angular distance to the registered vendor normal on the flat source reference, in degrees. No mesh or textures changed by this audit.","samples_per_tier":8192,"sample_design":"16 patches x 512 Owen-scrambled Sobol exact matched locations; source period 2.26 m; true native production OBJ facing +Y, +U along +X, +V opposite +Z.","quantiles":[50,95,99],"tiers":{}}
for tier in ['Near','Far']:
 rows=[]
 for x in range(4):
  for z in range(4):
   p=(qmc.Sobol(2,scramble=True,seed=2547+x+4*z).random_base2(9)+[x,z])*.565; rows.append(angles(P/f'SM_Bramridge_QuarryFloor_{x}_{z}_{tier}.obj',p))
 a=np.concatenate([q[0]for q in rows]);b=np.concatenate([q[1]for q in rows]);out['tiers'][tier]={'whole_original_normal_deg':np.percentile(a,out['quantiles']).tolist(),'baseline_residual_normal_deg':np.percentile(b,out['quantiles']).tolist(),'fraction_residual_lower_error_than_original':float(np.mean(b<a)),'points':len(a)}
print(json.dumps(out['tiers'])); (r/'evidence/actual-emitted-approximate-normal-fit.json').write_text(json.dumps(out,indent=2)+'\n')
