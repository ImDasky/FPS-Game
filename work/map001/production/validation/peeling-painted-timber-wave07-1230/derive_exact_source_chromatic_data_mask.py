# Exact source-authored derivative and negative transfer-domain comparison, not rendered evidence.
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
r=Path(__file__).resolve().parents[5]
# Reconstruct root via known existing isolated project path.
if not (r/'project.godot').exists(): r=Path(__file__).resolve().parents[5-0]
# This script sits host/work/map001/production/validation/<proofdir>, so parents[5] is host.
src=r/'work/map001/assets/03/shared-source/polyhaven/distressed_painted_planks/runtime-2k/distressed_painted_planks_basecolor_sRGB_2k.png'
p=Path(__file__).resolve().parent
dst=r/'work/map001/assets/03/L-PEELING_PAINT-001/draft02-explicit-data-mask/native/TEX_URB_PhotographicPaintLossMask_001.png'
a=np.array(Image.open(src))[895:993,1757:1796].astype(float)
def srgb(v):return np.where(v<=.0031308,v*12.92,1.055*np.power(v,1/2.4)-.055)
def linear(v):return np.where(v<=.04045,v/12.92,np.power((v+.055)/1.055,2.4))
def smooth(lo,hi,v):
 t=np.clip((v-lo)/(hi-lo),0,1);return t*t*(3-2*t)
y,x=np.mgrid[0:98,0:39]
border=smooth(0,3,np.minimum(np.minimum(x+.5,38.5-x),np.minimum(y+.5,97.5-y)))
def alpha(code):
 r,g,b=code.transpose(2,0,1)
 return smooth(26,34,r-b)*smooth(3,7,r-g)*(1-smooth(159,168,b))*border
reference=alpha(a)
correct_old=alpha(srgb(linear(a/255))*255)
wrong_old=alpha(srgb(a/255)*255)
q=np.floor(reference*255+0.5).astype(np.uint8)
Image.fromarray(q,mode='L').save(dst,optimize=True)
loaded=np.array(Image.open(dst)).astype(float)/255
err=float(np.max(abs(reference-loaded)))
gates={
 'old correct-linear numeric source reference equivalent':float(np.max(abs(correct_old-reference)))<1e-12,
 'wrong encoded-input manual transfer counterexample materially collapses source mask':float(wrong_old.sum())<.001 and int((reference>.5).sum())==1082,
 'actual encoded grayscale data mask nearest quantization max <= half code':err<=.5/255+1e-12,
 'new actual data mask raw decoded codes exact':np.array_equal(np.array(Image.open(dst)),q),
 'source photo mask 39x98 no resize or new pattern':q.shape==(98,39),
}
result={'scope':'Actual raw official-source-derived existing runtime photo crop; 8-bit grayscale data-mask quantization. Original draft01 simulated already-encoded sample negative; not actual GPU proof. Godot official docs source_color hint optional in Compatibility https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/shading_language.html','source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'mask_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'mask_size_bytes':dst.stat().st_size,'reference_alpha_sum':float(reference.sum()),'old_if_linear_sample_correct_sum':float(correct_old.sum()),'old_if_encoded_sample_wrong_sum':float(wrong_old.sum()),'old_wrong_different_pixels':int((abs(reference-wrong_old)>1e-6).sum()),'reference_half_pixels':int((reference>.5).sum()),'encoded_mask_half_pixels':int((loaded>.5).sum()),'max_abs_quantization':err,'mask_alpha_sum':float(loaded.sum()),'all_source_mask_gates':gates}
(p/'actual-source-mask-transfer-counterexample.json').write_text(json.dumps(result,indent=2)+'\n')
print('ACTUAL SOURCE DATA MASK',sum(gates.values()),'/',len(gates),result['mask_size_bytes'],result['max_abs_quantization'])
raise SystemExit(0 if all(gates.values()) else 1)
