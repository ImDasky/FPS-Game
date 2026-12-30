"""Summarize actual locked CPU camera comparisons at final JPEG presentation level. Pixel differences are evidence that renders differ, not evidence that either is better. Geometric and source-optics measurements are recorded separately."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
r=Path(__file__).resolve().parents[1];p=r/'previews';spec=[('matched Far at eye height','registered-source/08-actual-far-player-eye.jpg','tier-normal-ab/09-far-original-player-matched.jpg'),('matched deliberately forced Far inspection','tier-normal-ab/10-far-residual-inspection.jpg','tier-normal-ab/11-far-original-inspection.jpg'),('near gray versus real plane negative','registered-source/04-matched-actual-joint-clay.jpg','registered-source/05-exact-flat-no-map-control.jpg'),('same near no-map gray rotated light only','registered-source/04-matched-actual-joint-clay.jpg','crosslight/12-same-gray-crosslight.jpg')]
out=[]
for name,a,b in spec:
 x,y=[np.asarray(Image.open(p/q).convert('RGB'),float)for q in [a,b]];assert x.shape==y.shape;d=abs(x-y).mean(2);out.append({'scope':name,'a':a,'b':b,'a_sha256':hashlib.sha256((p/a).read_bytes()).hexdigest(),'b_sha256':hashlib.sha256((p/b).read_bytes()).hexdigest(),'dimensions':[x.shape[1],x.shape[0]],'mean_abs_code_difference_rgb_avg':float(d.mean()),'q50_q95_q99_q100':np.percentile(d,[50,95,99,100]).tolist(),'fraction_of_pixels_mean_abs_rgb_codes_ge4':float((d>=4).mean())})
(r/'evidence/actual-matched-presentation-comparisons.json').write_text(json.dumps({'note':'Actual JPEG presentation, not raw linear EXR; matched seed/scene. These numbers include sample noise and JPEG encode, do not establish perceptual superiority or game GPU capability.','comparisons':out},indent=2)+'\n')
