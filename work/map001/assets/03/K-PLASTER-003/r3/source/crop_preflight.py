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

y0,x0=302,45; side=410; selected={k:i[y0:y0+side,x0:x0+side].copy() for k,i in imgs.items()}; ps,found,count=choose(selected)
cc={k:i.copy() for k,i in selected.items()};ya,xa,yb,xb=48,110,236,295
for a in cc.values():a[yb:yb+73,xb:xb+73]=a[ya:ya+73,xa:xa+73]
_,ic,_=choose(cc); matches=[v for v in ic if v[0]>.99 and np.max(np.abs(np.abs(np.subtract(v[1],v[2]))-np.abs([yb-ya,xb-xa])))<2]; assert matches
out={'original_crop_1k_source_bounds_xy_wh': [x0,y0,side,side],'qualifier':'Only this surveyed subset as a grain donor for a new native material; the complete source has verified interior repeats and cannot be promoted wholesale as our material.','point_features':len(ps),'noncoincident_tests':count,'max_joint':found[0] if found else None,'matches_over_0p93':sum(x[0]>.93 for x in found),'injected_found':len(matches),'all_highest':found[:5]};(d/'evidence/crop-preflight.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
