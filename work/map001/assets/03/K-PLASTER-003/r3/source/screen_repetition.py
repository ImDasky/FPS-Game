#!/usr/bin/env python3
"""Look for conspicuous repeated *interior* stone events, not the file's intentional tile repeat.
Matched high-contrast point search over eight rotations/reflections, many-to-many; local patch correlation
on all five separate acquired maps. A negative is bounded by scale, transform set and sampling."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter,gaussian_laplace,maximum_filter
from scipy.spatial import cKDTree
d=Path(sys.argv[1]);res=sys.argv[2];t=json.loads((d/'evidence'/('input-pins-'+res+'.json')).read_text());roles=['Diffuse','Displacement','Rough','AO','nor_gl']
imgs={}
for r in roles:
 p=d/'provider'/t['files'][r]['filename'];assert hashlib.sha256(p.read_bytes()).hexdigest()==t['files'][r]['sha256']
 i=Image.open(p); # native 16-bit integer data exact pins retained; reduced visual scale for this geometric-repeat search only
 if r=='Diffuse':
  col=i.convert('RGB');q=np.array(col,dtype='f');arr=np.sum(q*np.array([.21,.72,.07],dtype='f'),axis=2)
 elif r=='nor_gl':
  q=np.array(i.convert('RGB'),dtype='f');arr=.58*q[:,:,0]+.42*q[:,:,1]
 else:
  arr=np.array(i.convert('L'),dtype='f')
 imgs[r]=arr
def simg(a,k):
 q=np.rot90(a,k%4);return np.flip(q,axis=1) if k//4 else q
def ncc(a,b):
 a=a-a.mean();b=b-b.mean();return float(np.sum(a*b)/(np.linalg.norm(a)*np.linalg.norm(b)+1e-8))
def points(ims):
 # original point coordinates, no grid alignment requirement
 vals=abs(gaussian_laplace(ims['Diffuse'],1.4))+.6*abs(gaussian_laplace(ims['Displacement'],2.3))
 mat=(vals==maximum_filter(vals,9,mode='nearest'));mat[:27,:]=False;mat[-27:,:]=False;mat[:,:27]=False;mat[:,-27:]=False
 y,x=np.where(mat);order=np.argsort(vals[y,x])[::-1][:2400];return np.stack([y[order],x[order]],axis=1)
def choose(ims):
 ps=points(ims);sm=gaussian_filter(ims['Diffuse'],1.65);zz=np.arange(-18,19,6)
 arr=sm[ps[:,0,None,None]+zz[None,:,None],ps[:,1,None,None]+zz[None,None,:]];arr-=arr.mean(axis=(1,2),keepdims=True);arr/=np.maximum(1e-7,np.linalg.norm(arr,axis=(1,2),keepdims=True));tree=cKDTree(arr.reshape(len(ps),-1))
 combinations=[]
 for k in range(8):
  am=np.stack([simg(a,k) for a in arr]).reshape(len(ps),-1);dist,ind=tree.query(am,k=5,workers=1)
  for i in range(len(ps)):
   for j in range(5):
    idx=ind[i,j];L=np.linalg.norm(ps[i]-ps[idx])
    if L<55:continue
    combinations.append((dist[i,j],i,idx,k))
 # If a source has no strong descriptors still inspect the most similar bounded group.
 combinations.sort();seen=set();results=[]
 for _,i,j,k in combinations:
  a=ps[i];b=ps[j]; key=(tuple(sorted((i,int(j)))),k)
  if key in seen:continue
  seen.add(key)
  scores={}
  for role,pixel in ims.items():
   ya,xa=a;yb,xb=b;pa=pixel[ya-18:ya+19,xa-18:xa+19];pb=pixel[yb-18:yb+19,xb-18:xb+19]
   scores[role]=ncc(simg(pa,k),pb)
  joint=min(scores[z] for z in ('Diffuse','Displacement','Rough','AO'))
  if joint>.73:results.append((joint,a.tolist(),b.tolist(),k,scores))
  if len(seen)>11000:break
 results.sort(key=lambda x:-x[0]);return ps,results,len(seen)
ps,found,tested=choose(imgs)
# Inject a known 103px translated patch into a temporary array. It must be detected; reject a silent broken screen.
control={k:v.copy() for k,v in imgs.items()}
y0,x0,x1,y1=187,293,691,744
for im in control.values():im[y1:y1+103,x1:x1+103]=im[y0:y0+103,x0:x0+103]
_,ic,ct=choose(control)
sens=[v for v in ic if v[0]>.993 and np.max(np.abs(np.abs(np.subtract(v[1],v[2]))-np.abs([y1-y0,x1-x0])))<2]
assert sens,'deliberately transplanted matching feature not detected'
out={'asset':'K-PLASTER-003 R3, bounded original source screen','resolution':res,'screen_sample':list(imgs['Diffuse'].shape),'tested_feature_points':len(ps),'attempted_noncoincident_candidates':tested,'transforms':'all 8 D4 integer orientations, 37px patches. Not all possible copied/warped/scaled/smaller patches.','considered_roles':roles,'roughness_or_AO_photometric_relation':float(np.corrcoef(imgs['Rough'].ravel(),imgs['AO'].ravel())[0,1]),'max_joint_match':found[0] if found else None,'matches_above_0p94':sum(f[0]>.94 for f in found),'highest_six':found[:6],'injected_control_exact_matches':len(sens),'first_injected_match':sens[0],'visual_review_required':True}
(d/'evidence'/('repeat-screen-'+res+'.json')).write_text(json.dumps(out,indent=2)+'\n');print(out['tested_feature_points'],tested,len(sens),found[:3])
a=col.copy();a.thumbnail((640,640));a.save(d/'preview'/('actual-source-albedo-'+res+'.jpg'),quality=89)
