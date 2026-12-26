#!/usr/bin/env python3
"""Black-box independent mesh checks on actual Godot exported triangle surfaces and exact original scalar image.
All grid-corner rays and four finite relieved face samples in each cell. No simplification proxy or GPU pixels."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image
P,N,O=map(Path,sys.argv[1:]);G=256
def H(f):return hashlib.sha256(f.read_bytes()).hexdigest()
n=json.loads((N/'native.json').read_text());assert n['pass'];assert H(N/'near.json')==n['meshes'][0]['sha256']
a=json.loads((N/'near.json').read_text())[0];p=np.array(a['p']);ids=np.array(a['indices']);uv=np.array(a['uv'])
v=uv*G;assert np.max(abs(v-np.rint(v)))<.0002;v=np.rint(v).astype(int)
q=np.array(Image.open(P/'Farrow_MeshHeight.png'),dtype=float);h=-.32+1.08/255*q;z=p[:,2]*1000
shapes={};vals={}
# Four probes at native grid nodes and shifted samples; classify common edge hits independently, no custom graph assumptions.
for u,vv in [(0.,0.),(.24,.13),(.73,.26),(.58,.87)]:
 height=np.zeros((G+1,G+1),float);coverage=np.zeros_like(height,int);max_seam_jump=0.
 for f in ids:
  tri=v[f].astype(float);mn=tri.min(0);mx=tri.max(0)
  X=np.arange(max(0,int(np.ceil(mn[0]-u))),min(int(np.floor(mx[0]-u)),G)+1)
  Y=np.arange(max(0,int(np.ceil(mn[1]-vv))),min(int(np.floor(mx[1]-vv)),G)+1)
  if len(X)==0 or len(Y)==0:continue
  XX,YY=np.meshgrid(X+u,Y+vv)
  du=XX-tri[0,0];dv=YY-tri[0,1];a1=tri[1]-tri[0];a2=tri[2]-tri[0];det=a1[0]*a2[1]-a1[1]*a2[0]
  assert det>0
  wa=(du*a2[1]-dv*a2[0])/det;wb=(dv*a1[0]-du*a1[1])/det;mask=(wa>=-1e-9)&(wb>=-1e-9)&(wa+wb<1+1e-9)
  j,i=np.where(mask);iy=Y[j];ix=X[i]
  hhit=z[f[0]]+wa[j,i]*(z[f[1]]-z[f[0]])+wb[j,i]*(z[f[2]]-z[f[0]])
  overlap=coverage[iy,ix]>0
  if np.any(overlap):max_seam_jump=max(max_seam_jump,float(np.max(abs(height[iy[overlap],ix[overlap]]-hhit[overlap]))))
  height[iy,ix]=hhit;coverage[iy,ix]+=1
 limit=G+1 if u==0 else G; cov=coverage[:limit,:limit]
 assert np.all(cov>0) and max_seam_jump<.0005
 y,x=np.indices((limit,limit));a=h[y%G,x%G];b=h[y%G,(x+1)%G];c=h[(y+1)%G,x%G];d=h[(y+1)%G,(x+1)%G]
 pred=((1-u)*a+u*b)*(1-vv)+vv*((1-u)*c+u*d)
 delta=abs(height[:limit,:limit]-pred)
 key=f'{u}/{vv}';shapes[key]={'sample_count':int(cov.size),'holes':int(np.sum(cov==0)),'max_shared_triangle_disagreement_mm':max_seam_jump,'full_dense_ref_p50_p95_max_mm':np.percentile(delta,[50,95,100]).tolist(),'flat_control_over_0p05mm':int(np.sum(abs(pred)>.05))}
 vals[key]=float(delta.max())
assert max(vals.values())<.037
boundary=[]
for axis in [0,1]:
 l=v[:,axis]==0;r=v[:,axis]==G
 aa=np.lexsort((v[l,1-axis],));bb=np.lexsort((v[r,1-axis],)); assert np.array_equal(v[l,1-axis][aa],v[r,1-axis][bb])
 dif=abs(z[l][aa]-z[r][bb]);assert dif.max()<.0001
 boundary.append({'axis':axis,'shared_edge_vertices':int(np.sum(l)),'max_periodic_z_diff_mm':float(dif.max())})
out={'id':'K-PLASTER-003','what':'Actual exported front triangles vs original imported macro chart; 262,657 rays at four offset patterns; end-to-end repeat geometry; no game hardware claim.','native_source':n['meshes'][0]['sha256'],'grid8':H(P/'Farrow_MeshHeight.png'),'patterns':shapes,'adjacent_tile_edge_checks':boundary,'overall':{'max_geometry_error_mm':max(vals.values()),'triangles':len(ids),'regular_full_grid_triangles':2*256**2,'reduction_fraction':1-len(ids)/(2*256**2)}}
O.write_text(json.dumps(out,indent=2)+'\n')
