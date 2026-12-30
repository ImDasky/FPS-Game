"""Quantify actual final-JPEG matched receiver comparisons. These are not raw linear renders, no GPU/performance or art-certification claims. Actual source mask remains unmodified."""
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
r=Path(__file__).resolve().parents[1];p=r/'previews/actual';out=[]
for key in ['ceramic','concrete']:
 a=p/(key+'-clean-negative.jpg');b=p/(key+'-actual-dirt.jpg');x=np.asarray(Image.open(a),float);y=np.asarray(Image.open(b),float);assert x.shape==y.shape;d=abs(x-y).mean(2);k=d>=5;assert k.any();outside=np.ones_like(k);outside[x.shape[0]//4:3*x.shape[0]//4,x.shape[1]//4:3*x.shape[1]//4]=False
 out.append({'receiver':key,'source_sha256':hashlib.sha256(a.read_bytes()).hexdigest(),'decal_sha256':hashlib.sha256(b.read_bytes()).hexdigest(),'actual_matched_frame_size':list(x.shape[:2][::-1]),'mean_abs_rgb_code_change':float(d.mean()),'max_rgb_code_change':float(d.max()),'pixels_abs_rgb_ge5_fraction':float(k.mean()),'rgb_in_changed_area_before':x[k].mean(0).tolist(),'rgb_in_changed_area_after':y[k].mean(0).tolist(),'outer_region_mean_change':float(d[outside].mean()),'outer_region_ge5_fraction':float((d[outside]>=5).mean())})
(r/'evidence/actual-locked-receiver-pixel-review.json').write_text(json.dumps({'scope':'Actual matched CPU Cycles source renders, JPEG presentation-level differences only. Receiver mesh/UV/camera and direct light fixed; stamp optical treatment changed. Minor edge/outer-region shading changes can arise from indirect lighting and JPEG. No native GPU screenshot, timing or perceptual certification.','pairs':out},indent=2)+'\n');print(out)
