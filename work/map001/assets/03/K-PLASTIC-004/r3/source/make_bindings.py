"""Re-create native fit profile and the two actual-material bindings from their editable profile, not a new prop."""
from pathlib import Path
import json,sys
import numpy as np
src=Path(__file__).parent; dst=Path(sys.argv[1]);dst.mkdir(parents=True,exist_ok=True);j=json.loads((src/'profile.json').read_text());knots=j['spline_x_height_derivative_mm']
gd='const K: Array[Vector3] = ['+',\n'.join('Vector3('+','.join(str(v) for v in row)+')' for row in knots)+']'
xs=[]
for a,b in zip(knots,knots[1:]):
 d=b[0]-a[0];A=2*a[1]-2*b[1]+d*(a[2]+b[2]);B=-3*a[1]+3*b[1]-d*(2*a[2]+b[2]);C=d*a[2];D=a[1]
 fn=lambda t:((A*t+B)*t+C)*t+D
 def visit(l,r):
  lin=(fn(r)-fn(l))/(r-l);roots=np.roots([3*A,2*B,C-lin]) if abs(A)+abs(B)>1e-10 else [];ts=[float(t.real) for t in roots if abs(t.imag)<1e-9 and l<t.real<r]
  err=max([abs(fn(v)-(fn(l)+(v-l)*lin)) for v in ts] or [0])
  if err>.0020:visit(l,(l+r)*.5);visit((l+r)*.5,r)
  else:xs.append(a[0]+l*d)
 visit(0.,1.)
g2='const X_SAMPLE: Array[float] = ['+','.join(f'{v:.7f}' for v in xs)+']'
tpl=(src/'RibbedInsert.template.gd').read_text();(dst/'RibbedInsert.gd').write_text(tpl.replace('%%KNOTS%%',gd+"\n"+g2))
print('native profile stations per pitch',len(xs))
for far in (False,True):
 n='Far' if far else 'Physical';normal='NormalGL_Far' if far else 'NormalGL_Micro';label='Full profile in resolved tangent map; use only on flat distant carrier' if far else 'Physical molded profile, skin normal only; no double-counted macro slopes'
 txt='''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]
[ext_resource type="Texture2D" path="TEX_URB_RibbedGraphite_004_BaseColor.png" id="pigment"]
[ext_resource type="Texture2D" path="TEX_URB_RibbedGraphite_004_Surface.png" id="finish"]
[ext_resource type="Texture2D" path="TEX_URB_RibbedGraphite_004_@NORMAL@.png" id="lay"]
[resource]
resource_name = "Graphite elastomer / @LABEL@"
albedo_texture = ExtResource("pigment")
metallic = 0.0
metallic_specular = 0.40
roughness = 1.0
roughness_texture = ExtResource("finish")
roughness_texture_channel = 1
ao_enabled = true
ao_texture = ExtResource("finish")
ao_texture_channel = 0
ao_light_affect = 0.0
normal_enabled = true
normal_texture = ExtResource("lay")
normal_scale = @SCALE@
texture_filter = 5
''';(dst/('MAT_URB_RibbedGraphite_004_'+n+'.tres')).write_text(txt.replace('@LABEL@',label).replace('@NORMAL@',normal).replace('@SCALE@','1.0' if far else '0.4'))
