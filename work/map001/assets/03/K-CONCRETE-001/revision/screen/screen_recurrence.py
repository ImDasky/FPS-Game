from pathlib import Path
import zipfile,io,hashlib,json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
root=Path(__file__).parent
paths=[root.parent.parent/'K-CONCRETE-001'/'Concrete045_2K-PNG.zip',root/'Concrete040_2K-PNG.zip',root/'Concrete039_2K-PNG.zip']
results=[]
def residual(a):
 # Suppress global illumination, low-frequency stain and a stationary horizontal/vertical stripe.
 a=a.astype(np.float32)
 a=a-gaussian_filter(a,18,mode='wrap')
 a=a-a.mean(axis=0)[None,:]-a.mean(axis=1)[:,None]+a.mean()
 return a
for p in paths:
 d={'archive':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source':'unmodified official ZIP','method':'2D high-pass Gaussian sigma18 px, remove stationary per-axis mean; circular axis-normalized autocorrelation lags 128..1792, excludes near-zero and full-period; this diagnoses, not a visual acceptance score','channels':{}}
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  for role,suffix in [('height','_Displacement.png'),('color','_Color.png'),('rough','_Roughness.png')]:
   image=Image.open(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith(suffix)))))
   a=np.asarray(image).astype(np.float32)
   if a.ndim==3: a=(a[...,:3]*[.2126,.7152,.0722]).sum(axis=-1).astype(np.float32)
   h=residual(a)
   ac=np.fft.irfft2(np.abs(np.fft.rfft2(h))**2,s=h.shape)
   ac/=ac[0,0]
   def peak(row):
    low,high=128,1792
    arr=row[low:high+1]
    i=low+int(np.argmax(arr))
    return {'lag':i,'corr':float(row[i]),'corr_683':float(row[683]),'corr_1024':float(row[1024]),'corr_1365':float(row[1365])}
   d['channels'][role]={'png_mode':image.mode,'shape':list(a.shape),'x':peak(ac[0,:]),'y':peak(ac[:,0])}
 results.append(d)
(root/'recurrence-gate.json').write_text(json.dumps(results,indent=2))
for r in results:
 print(r['archive'], {k:{d:(v[d]['lag'],round(v[d]['corr'],4)) for d in ['x','y']} for k,v in r['channels'].items()})
