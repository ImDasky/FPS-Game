"""Specific above-threshold repeated motifs across albedo, geometry, AO, roughness, and normal. Does not prove complete non-repetition."""
from pathlib import Path
from PIL import Image
import json,numpy as np
from scipy import signal,ndimage
r=Path(__file__).resolve().parents[1];d=r/'source/maps'
def arr(n):
 a=np.array(Image.open(d/n))
 return a
def down(a):return ndimage.gaussian_filter(a.astype('float32'),1.4)[::4,::4]
base=arr('soil_color.png')@np.array([.2126,.7152,.0722]);height=arr('soil_height8.png');orm=arr('soil_orm.png');norm=arr('soil_normal_gl.png');mats=[down(a) for a in [base,height,orm[:,:,0],orm[:,:,1],norm[:,:,1]]]
cases=[]
for siz in [18,28]:
 kernel=np.ones((siz,siz));pre=[]
 for a in mats:
  totals=signal.fftconvolve(a.astype('float64'),kernel,'valid');sum2=signal.fftconvolve(np.square(a.astype('float64')),kernel,'valid');pre.append(np.sqrt(np.maximum(1e-10,sum2-totals**2/siz**2)))
 h,w=mats[0].shape
 for j in np.linspace(5,h-siz-6,7).astype(int):
  for i in np.linspace(7,w-siz-7,6).astype(int):
   cs=[]
   for a,den in zip(mats,pre):
    p=a[j:j+siz,i:i+siz].copy();p-=p.mean();ss=np.sqrt((p*p).sum());cs.append(signal.fftconvolve(a,p[::-1,::-1],'valid')/np.maximum(1e-15,ss*den))
   score=np.median(np.stack(cs),axis=0);yy,xx=np.ogrid[:score.shape[0],:score.shape[1]];score[(xx-i)**2+(yy-j)**2<(siz+5)**2]=-1
   ij=np.unravel_index(np.argmax(score),score.shape);vals=[float(c[ij])for c in cs]
   cases.append({'window_original_px':int(4*siz),'origin':[int(i),int(j)],'best':[int(ij[1]),int(ij[0])],'median':float(np.median(vals)),'channels':vals,'flag':min(vals[:3])>.935})
o={'method':'84 finite 72/112px raw crops; 5-channel normalized cross-correlation across actual single inlay. Only candidate pixel/depth/AO triplets >.935 flagged; negative does not prove total non-repeat.','count':len(cases),'flags':sum(row['flag']for row in cases),'worst':sorted(cases,key=lambda x:-x['median'])[:5],'cases':cases}
(r/'evidence/bounded-soil-scan.json').write_text(json.dumps(o,indent=2)+'\n');v=Image.open(d/'soil_color.png').convert('RGB');v.thumbnail((355,525));v.save(r/'evidence/real-bounded-soil.jpg',quality=87);print(o['count'],o['flags'],o['worst'][0]['median'])
