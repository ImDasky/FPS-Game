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
d=Path(sys.argv[1]); dest=Path(sys.argv[2]);res='1k';t=json.loads((d/'evidence'/('input-pins-'+res+'.json')).read_text());roles=['Diffuse','Displacement','Rough','AO','nor_gl']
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
  if joint>.59:results.append((joint,a.tolist(),b.tolist(),k,scores))
  if len(seen)>11000:break
 results.sort(key=lambda x:-x[0]);return ps,results,len(seen)


candidates=[(45,302),(562,144),(566,528),(515,48),(108,530),(265,523),(310,144),(21,40),(367,382)]
results=[]
for x0,y0 in candidates:
 # survey a wider 430 chart with an AND of position-inside for patch centers; 10px margin not a guarantee near chart boundary.
 wc=410;pad=12;xa=max(0,x0-pad);ya=max(0,y0-pad);xb=min(1024,x0+wc+pad);yb=min(1024,y0+wc+pad)
 selected={k:i[ya:yb,xa:xb].copy() for k,i in imgs.items()};ps,found,count=choose(selected)
 ok=[u for u in found if all(y0+5<=v[0]+ya<=y0+wc-5 and x0+5<=v[1]+xa<=x0+wc-5 for v in [u[1],u[2]])]
 sig=[u for u in ok if u[0]>.67 and u[4]['Displacement']>.78 and u[4]['nor_gl']>.47]
 rec={'xywh':[x0,y0,wc,wc],'n':len(ps),'evaluated':count,'strong_pairs':len(sig),'max_joint':ok[0][0] if ok else None,'top':ok[:4], 'original_R3_suspect_y128_verified':any(abs(abs(int(v[1][0])-int(v[2][0]))-128)<=2 and abs(int(v[1][1])-int(v[2][1]))<=1 for v in sig)};results.append(rec)
 print(rec['xywh'][:2],rec['strong_pairs'],rec['max_joint'],rec['original_R3_suspect_y128_verified'],flush=True)
 (dest/'evidence/feature-area-trials.json').write_text(json.dumps({'candidate_tests':results,'method':'Actual 1K whole-role local feature patch screening at 8 transforms; risk flags now use lower but co-correlated thresholds. An area is not author-approved without native output frames. The earlier pure whole-chart shift detector failed its R3 control and was not used for selection.'},indent=2)+'\n')
assert results[0]['original_R3_suspect_y128_verified'] and results[0]['strong_pairs']>0
