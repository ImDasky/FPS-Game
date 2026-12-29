"""Check registered raw CPU source samples; no processing is ever written back to either renderer output.
High-pass is used only for a numerical description, not presented as literal path-noise power or an asset improvement."""
import sys,json,hashlib
import numpy as np
from pathlib import Path
from PIL import Image
lo,hi,out=map(Path,sys.argv[1:]);b=json.loads(lo.with_suffix('.json').read_text());c=json.loads(hi.with_suffix('.json').read_text());stable=['native_geometry_lock_sha256','camera','renderer' if 'renderer' in b else 'blender','world_space_visible_triangles_at_street_lod','source_material_count','raster','lighting'];assert all(b[k]==c[k] for k in stable)
def obs(p):
 ar=np.asarray(Image.open(p).convert('RGB'),np.float64);g=ar@np.array([.2126,.7152,.0722]);H=g[1:-1,1:-1]-(g[2:,1:-1]+g[:-2,1:-1]+g[1:-1,2:]+g[1:-1,:-2])*.25;return ar,g,H
og,gg,gl=obs(lo);nw,ng,hl=obs(hi);reg={'interior_plaster':(284,87,326,127),'left_glazing':(114,49,163,115),'right_glazing':(443,153,467,211),'exterior_plaster':(542,63,586,122),'textured_header_untouched':(286,6,342,21)};ev={}
for nm,(x,y,xx,yy) in reg.items():
 a=gl[y-1:yy-1,x-1:xx-1];z=hl[y-1:yy-1,x-1:xx-1]
 mad=lambda q:1.4826*float(np.median(np.abs(q-np.median(q))))
 before=mad(a);after=mad(z);ev[nm]={'ROI_xyxy':[x,y,xx,yy],'measurement_pixels':a.size,'median_SDR_luminance_52':round(float(np.median(gg[y:yy,x:xx])),3),'median_SDR_luminance_208':round(float(np.median(ng[y:yy,x:xx])),3),'robust_highpass_52':round(before,3),'robust_highpass_208':round(after,3),'ratio_208_to_52':round(after/before,3) if before else None}
d={'scope':'Same source scene/camera/lighting/materials and tone mapping, different genuine CPU path samples. No image smoothing, compositor denoise or texture replacement. Robust residual includes real material detail and image quantization. These regional comparisons are not a GPU frame or map quality rating.','original_sha256':hashlib.sha256(lo.read_bytes()).hexdigest(),'higher_samples_sha256':hashlib.sha256(hi.read_bytes()).hexdigest(),'original_max_spp':b['samples_max'],'new_max_spp':c['samples_max'],'verified_invariant_registers':stable,'regional_observations':ev};out.write_text(json.dumps(d,indent=2)+'\n');print({k:v['ratio_208_to_52'] for k,v in ev.items()})
