"""A matched physical clay view is a geometry-only witness. Quantify actual fixed-camera image deltas, without turning that difference into an art/depth score."""
from pathlib import Path
from PIL import Image
import json,sys,hashlib
import numpy as np
r=Path(__file__).resolve().parents[1];p=r/'previews';ev=r/'evidence';qs=json.loads((p/'actual-two-panel-renders.json').read_text())['frames'];f={q['name'][:2]:q for q in qs}
def load(k):
 z=f[k];q=p/z['name'];assert hashlib.sha256(q.read_bytes()).hexdigest()==z['sha256'];im=np.asarray(Image.open(q).convert('RGB')).astype('f');assert im.shape==(570,800,3);return (im[54:510,65:730,:]@np.array([.2126,.7152,.0722],dtype='f')).astype('d')
spec=[('surface_skin_before_and_after','04','03'),('constant_gray_no_normal_map_before_and_after','06','05')];out={}
for label,ka,kb in spec:
 a,b=load(ka),load(kb);d=b-a
 assert f[ka]['camera_m']==f[kb]['camera_m'] and f[ka]['aim_m']==f[kb]['aim_m'] and f[ka]['textureless']==f[kb]['textureless'];assert np.mean(abs(d))>.3
 out[label]={'sha256_A':f[ka]['sha256'],'sha256_B':f[kb]['sha256'],'sample_count':a.size,'mean_absolute_difference_8bit':float(np.abs(d).mean()),'rms_difference_8bit':float(np.sqrt(np.mean(d**2))),'fraction_absolute_luma_difference_at_least_two_codes':float(np.mean(np.abs(d)>=2)),'own_visible_luma_std_8bit':[float(a.std()),float(b.std())]}
j={'method':'Actual two native-engine mesh captures evaluated in identical Blender Cycles CPU cameras. Matched interior sample region avoids the small studio background visible at the far edge. Clay uses one common solid neutral material, no diffuse textures, no normal maps. Differences in luma are not estimates of geometric depth and include camera-space sampling. Physically measured depth is in measured-native-geometry-across-panels.json.','areas':{'bounds_xyxy':[65,54,730,510],'image_wh':[800,570]},'same_camera_setback_m':.238,'values':out};(ev/'actual-close-clay-and-skin-measure.json').write_text(json.dumps(j,indent=2)+'\n');print(json.dumps(out))
