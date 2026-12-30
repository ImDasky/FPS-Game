"""A-CEILING-004 R1.1 native collision correction only. R1 parent preserved verbatim; copy the resulting .tscn over the isolated engine fixture's R1 basename to test. The two convex profiles meet at -20mm; existing continuous slab supplies all y>=0. No visual surface, donor, pivot, neighbor or mesh is replaced. Not a structural engineering specification."""
from pathlib import Path
import hashlib,re,sys
here=Path(__file__).resolve().parents[1];orig=here.parent/'r1-cairnwell/native/PF_URB_CairnwellExposedBeamSoffit_004.tscn';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
t=orig.read_text();assert sha(orig)=='66899e7f446a5c0a646e4b153f9d412bad949b0106286277dec53d7d632d17b5'
upper=[(1.76,0),(1.78,-.02),(2.22,-.02),(2.24,0)]
lower=[(1.78,-.02),(1.78,-.169),(1.792,-.181),(2.208,-.181),(2.22,-.169),(2.22,-.02)]
def shape(label,section):
 pts=','.join(str(float(q))for z in (0,4)for x,y in section for q in (x,y,z))
 return f'[sub_resource type="ConvexPolygonShape3D" id="{label}"]\nmargin = 0.0\npoints = PackedVector3Array({pts})\n'
old='[node name="ExactBeamEnvelope" type="CollisionShape3D" parent="StaticCeiling"]\nshape = SubResource("ActualBeamClosed")'
assert t.count(old)==1
a,n=re.subn(r'\[sub_resource type="ConvexPolygonShape3D" id="ActualBeamClosed"\]\npoints = PackedVector3Array\([^\n]+\)\n',shape('BeamSlopedShoulder',upper)+shape('BeamWebAndArris',lower),t);assert n==1
for name in ['BeamSlopedShoulder','BeamWebAndArris']:assert name in a
b=a.replace(old,'[node name="SlopedShoulder" type="CollisionShape3D" parent="StaticCeiling"]\nshape = SubResource("BeamSlopedShoulder")\n[node name="WebAndLowerArris" type="CollisionShape3D" parent="StaticCeiling"]\nshape = SubResource("BeamWebAndArris")')
dst=here/'native'/orig.name
if dst.exists():assert dst.read_text()==b,'unexpected existing revision'
else:dst.write_text(b)
print('CAIRNWELL_R11_COLLISION',sha(orig),sha(dst))
