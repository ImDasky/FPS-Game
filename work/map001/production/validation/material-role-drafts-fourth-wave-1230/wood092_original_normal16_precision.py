"""Original PNG16 source decode and numerical candidate 8-bit representation hashes, no texture outputs."""
import bpy,numpy as np,hashlib,json,sys
from pathlib import Path
source=Path(sys.argv[-2]);out=Path(sys.argv[-1]);b=source.read_bytes()
assert b[24]==16 and b[25]==2
im=bpy.data.images.load(str(source),check_existing=False);im.colorspace_settings.name='Non-Color'
assert tuple(im.size)==(1024,1024)
a=np.empty(1024*1024*4,np.float32);im.pixels.foreach_get(a)
x=a.reshape(1024,1024,4)[::-1,:,:3].astype(np.float64)
q=np.rint(x*65535).astype(np.uint16)
source_err=float(np.max(abs(q/65535-x)))
n=np.rint(q.astype(np.float64)*255/65535).astype(np.uint8);high=(q>>8).astype(np.uint8)
def summary(c):
 return {'sha256':hashlib.sha256(c.tobytes()).hexdigest(),'max_error_vs_source16':float(np.max(abs(c/255-q/65535))),'mean_error_vs_source16':float(np.mean(abs(c/255-q/65535)))}
report={'scope':'Original Wood092 licensed 16-bit normal map decoded by Blender as data; numerical candidate Godot PNG downconversion expected hashes, native actual readback compared separately. No original precision loss claim before native.', 'source_sha256':hashlib.sha256(b).hexdigest(),'source_png_depth':16,'source_reconstituted_q16_max_error':source_err,'source_range_rgb_min':x.min((0,1)).tolist(),'source_range_rgb_max':x.max((0,1)).tolist(),'nearest8':summary(n),'highbyte8':summary(high),'distinct_candidate_channel_count':int(np.count_nonzero(n!=high))}
out.write_text(json.dumps(report,indent=2)+'\n');print(report)
