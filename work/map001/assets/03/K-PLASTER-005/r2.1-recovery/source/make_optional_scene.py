"""Share the full R2 wall, replacing only the close representation in a *new* native prefab. No script installed into the host, no modifications of original R2. All three center assets use same authored culling AABB, so distance switches cannot separate."""
from pathlib import Path
import sys
r=Path(__file__).resolve().parents[1];base=Path(sys.argv[1]);s=(base/'production/PF_Heathwyn_UpperFinish.tscn').read_text();s=s.replace('path="','path="../../r2-recovery/production/');s=s.replace('[node name="HeathwynBoundedUpperFinish"','[ext_resource type="Mesh" path="SM_Heathwyn_1_1_CloseCombs.obj" id="contact"]\n[node name="HeathwynBoundedUpperFinish"');box='custom_aabb = AABB(0.6666667,1.834,0.1338,0.6666667,0.583,0.015)\n'
s=s.replace('Heathwyn R2 explicitly new recovery, photometric matched physical combs','Heathwyn R2.1 optional centered physical contact inspection only, shared original R2 outside')
for tier in ['Near','Far']:
 sig='[node name="Panel11'+tier+'" type="MeshInstance3D" parent="."]\n';assert sig in s;s=s.replace(sig,sig+box+('visibility_range_begin = 0.85\n'if tier=='Near'else ''))
s+='[node name="Panel11CombsContact" type="MeshInstance3D" parent="."]\nmesh = ExtResource("contact")\nmaterial_override = ExtResource("m")\n'+box+'visibility_range_end = 0.85\n';(r/'production/PF_Heathwyn_CentreContactCombs.tscn').write_text(s)
