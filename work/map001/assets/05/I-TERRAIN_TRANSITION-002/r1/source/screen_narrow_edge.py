"""Check a prospective non-repeating compacted-gravel donor region for reused distinctive internal motifs."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image
from scipy import signal,ndimage
r=Path(__file__).resolve().parents[1];D=r/'inputs'
# Single normalized 1x2m maximum visible verge footprint from one original registered 3x3m sheet. No tiling.
# Use 512px downscaled registered images for a multi-channel initial deep-clone diagnostic; not proof of an absence of any duplicated pixels.
ROI=(.16,.15,.16+1/3,.15+2/3)
def read(role,band):
 p=D/f'gravel_ground_01_{role}_2k.png';im=Image.open(p);print(role,im.mode,im.size)
 a=np.asarray(im).astype('f');
 if a.ndim==3:a=a[...,:3]@np.array([.2126,.7152,.0722],dtype='f') if band<0 else a[...,band]
 a=ndimage.gaussian_filter(a,1.4)[::4,::4].copy();pa=[round(v*512) for v in ROI];return a[pa[1]:pa[3],pa[0]:pa[2]]
y=read('diff',-1);h=read('disp',0);rough=read('rough',0);ao=read('ao',0);norm=read('nor_gl',1)
arr=[y,h,rough,ao,norm]
def match(im,sy,sx,n):
 blob=im[sy:sy+n,sx:sx+n];blob=blob-blob.mean();ss=np.sqrt((blob*blob).sum())
 ker=np.ones((n,n),np.float32);cou=n*n
 im=im.astype('float64');tot=signal.fftconvolve(im,ker,'valid');var=signal.fftconvolve(im*im,ker,'valid')-tot*tot/cou
 c=signal.fftconvolve(im,blob[::-1,::-1],'valid')/np.maximum(1e-13,ss*np.sqrt(np.maximum(1e-12,var)));return np.clip(c,-1,1)
cases=[]
for n in [18,28]:
 ys=np.linspace(8,y.shape[0]-n-8,8).astype(int);xs=np.linspace(7,y.shape[1]-n-7,7).astype(int)
 for sy in ys:
  for sx in xs:
   cs=[match(a,sy,sx,n) for a in arr]
   yy,xx=np.ogrid[:cs[0].shape[0],:cs[0].shape[1]]
   score=np.median(np.stack(cs),axis=0);score[((yy-sy)**2+(xx-sx)**2)<(n+5)**2]=-99
   ij=np.unravel_index(np.argmax(score),score.shape);v=[float(c[ij]) for c in cs];cases.append({'size_source_px':4*n,'source_xy':[int(sx),int(sy)],'candidate_xy':[int(ij[1]),int(ij[0])],'correlations':v,'median':float(np.median(v)),'flag_for_review':min(v[0],v[1],v[3])>.935})
actual=Image.open(D/'gravel_ground_01_diff_2k.png').convert('RGB');box=tuple(round(v*2048) for v in ROI);im=actual.crop(box);im.thumbnail((480,480));im.save(r/'evidence/narrow-edge-source-crop.jpg',quality=86)
doc={'source':'Rob Tuytel, Poly Haven Gravel Ground 01 (CC0); real image-data inspection; not original unprocessed field photographs.', 'roi_uv':ROI,'source_extent_m':[3,3],'single_crop_m':[1,2],'per_axis_px_per_m':2048/3,'diagnostic':'112 nonoverlapping-search windows (72px/112px original); ranks five-channel median and flags Y, height, AO jointly >.935. This is a targeted repeated-motif screen, not exhaustive non-repeat or photometric proof.','flagged':sum(c['flag_for_review'] for c in cases),'worst_three':sorted(cases,key=lambda c:c['median'],reverse=True)[:3],'count':len(cases),'checks':cases}
(r/'evidence/narrow-edge-screen.json').write_text(json.dumps(doc,indent=2)+'\n');print('screen',doc['count'],doc['flagged'],doc['worst_three'][0]['median'])
