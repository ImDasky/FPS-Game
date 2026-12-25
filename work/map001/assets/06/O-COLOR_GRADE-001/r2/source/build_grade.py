"""Original restrained 1D SDR appearance transform; monotone Hermite anchors, no third-party film stock LUT and no game exposure/tonemapper changes."""
from pathlib import Path
import numpy as np,json,hashlib
from scipy.interpolate import PchipInterpolator
r=Path(__file__).resolve().parents[1]
x=np.array([0.,.025,.06,.11,.17,.23,.34,.50,.66,.75,.83,.92,.977,1.])
# Deliberately small in code space except darkest readable surfaces. No uniform exposure/multiplier.
v=np.array([0.,.032,.077,.135,.194,.242,.343,.50,.667,.744,.809,.896,.964,1.]);t=np.linspace(0,1,65);base=PchipInterpolator(x,v)(t)
def bell(t,a,b):
 k=np.clip((t-a)/(b-a),0,1);return np.sin(np.pi*k)**2
shadow=bell(t,.018,.33);highlight=bell(t,.61,.98)
rgb=base[:,None]+np.stack([-.0023*shadow+.0017*highlight,.0001*shadow+.0002*highlight,.0026*shadow-.0018*highlight],axis=1)
assert np.all(np.diff(rgb,axis=0)>0) and np.all(rgb[0]==0) and np.all(rgb[-1]==1)
p=r/'production/LUT_URB_NeutralCourtyard_SDR_001.tres'
flat=lambda z:', '.join(f'{float(k):.8f}'for k in z)
rows='\n'.join(['[gd_resource type="GradientTexture1D" load_steps=2 format=3]','','[sub_resource type="Gradient" id="tone"]','resource_name = "Original 65-anchor restrained urban SDR tone and color separation"','interpolation_mode = 0','interpolate_color_space = 0','offsets = PackedFloat32Array('+flat(t)+')','colors = PackedColorArray('+flat(np.column_stack([rgb,np.ones(len(t))]).flatten())+')','','[resource]','resource_name = "URB neutral courtyard encoded-SDR grade 001"','gradient = SubResource("tone")','width = 512','use_hdr = true','']);p.write_text(rows)
(r/'evidence/authored-anchors.json').write_text(json.dumps({'asset':'O-COLOR_GRADE-001','domain':'display-referred SDR RGB [0,1], original piecewise monotonic fit, not HDR display, exposure, physics or color-managed film emulation','tone_anchor_x':x.tolist(),'tone_anchor_y':v.tolist(),'gradient_points':len(t),'native_target_width':512,'lut_source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'scoped_tints':'sub-code/low-code cool shadows, subtle warm high-mid neutral, exact equal black and white endpoints'},indent=2)+'\n');print(hashlib.sha256(p.read_bytes()).hexdigest())
