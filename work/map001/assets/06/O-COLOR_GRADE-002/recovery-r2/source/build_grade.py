"""Kestrel House recovery R2, original editable SDR grade. This is NOT restoration of missing R1 bytes."""
from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parents[1]
out=r/"production/LUT_URB_KestrelHouse_PlasterDusk_002.tres"
stops=[(0.,(0.,0.,0.)),(.065,(0.,0.,0.)),(.13,(.001,-.0002,-.001)),(.25,(.009,-.0015,-.007)),(.38,(.016,-.002,-.0135)),(.50,(.019,-.0025,-.016)),(.64,(.016,-.002,-.013)),(.78,(.0064,-.0012,-.0052)),(.88,(0.,0.,0.)),(1.,(0.,0.,0.))]
def sample(t):
    for (a,c),(b,d) in zip(stops,stops[1:]):
        if t<=b:
            z=(t-a)/(b-a);w=z*z*z*(z*(6*z-15)+10)
            return tuple(t+c[i]*(1-w)+d[i]*w for i in range(3))
    return (1.,1.,1.)
T=[k/128.0 for k in range(129)];rgb=[sample(t) for t in T]
assert all(0<=v<=1 for c in rgb for v in c)
assert all(a[i]<b[i] for a,b in zip(rgb,rgb[1:]) for i in range(3))
fmt=lambda rows:", ".join(f"{v:.8f}" for v in rows)
rows=['[gd_resource type="GradientTexture1D" load_steps=2 format=3]','',
'[sub_resource type="Gradient" id="kestrel"]',
'resource_name = "Kestrel House: clean toe and highlight; plaster dusk in theatre midtones"',
'interpolation_mode = 0','interpolate_color_space = 0','offsets = PackedFloat32Array('+fmt(T)+')',
'colors = PackedColorArray('+fmt(v for c in rgb for v in (*c,1.0))+')','',
'[resource]','resource_name = "Urban Kestrel House plaster dusk / recovery R2"','gradient = SubResource("kestrel")','width = 512','use_hdr = true','']
out.parent.mkdir(parents=True,exist_ok=True);out.write_text("\n".join(rows))
print(out.name,hashlib.sha256(out.read_bytes()).hexdigest())
