from pathlib import Path
from PIL import Image
from scipy import signal,ndimage
import numpy as np,json
r=Path(__file__).resolve().parents[1];p=r/'source/maps';base=np.asarray(Image.open(p/'soil_color.png').convert('RGB'))@np.array([.2126,.7152,.0722]);norm=np.array(Image.open(p/'soil_normal_gl.png'))[:,:,1];height=np.array(Image.open(p/'soil_height8.png'));orr=np.asarray(Image.open(p/'soil_orm.png'))
# Independently noticed similar twigs on the unmodified scan; screen them rather than trust a generic lattice.
arr=[ndimage.gaussian_filter(a.astype('float32'),.95)[::2,::2]for a in (base,height,orr[:,:,0],orr[:,:,1],norm)]
ys,xs=np.indices(arr[0].shape);cases=[]
for box in [(21,98,65,137),(28,102,69,135),(36,112,64,136),(17,91,81,149),(91,326,147,365),(102,330,141,361)]:
 factors=np.array([arr[0].shape[1]/250,arr[0].shape[0]/425]*2);a,b,c,d=np.rint(np.array(box)*factors).astype(int);hh=d-b;ww=c-a;k=np.ones((hh,ww));cc=[]
 for m in arr:
  v=m[b:d,a:c];v=v-v.mean();ss=(v*v).sum()**.5;tot=signal.fftconvolve(m.astype('float64'),k,'valid');sq=signal.fftconvolve((m.astype('float64'))**2,k,'valid');den=np.sqrt(np.maximum(1e-10,sq-tot*tot/(hh*ww)));cc.append(signal.fftconvolve(m,v[::-1,::-1],'valid')/(den*ss))
 score=np.median(cc,axis=0);y,x=np.ogrid[:score.shape[0],:score.shape[1]];score[(x-a)**2+(y-b)**2<(max(hh,ww)+5)**2]=-1;ly,lx=np.unravel_index(np.argmax(score),score.shape);vals=[float(t[ly,lx])for t in cc];cases.append({'guarded_preview_xyxy':box,'best_projected_to_250x425':[lx/factors[0],ly/factors[1]],'median':float(np.median(vals)),'per_channel':vals,'flags':min(vals[:3])>.935})
print([(round(v['median'],4),v['flags'],v['best_projected_to_250x425'])for v in cases]);(r/'evidence/distinctive-twig-review.json').write_text(json.dumps(cases,indent=2)+'\n')
