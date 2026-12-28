"""Create an optional independent Godot bake-eligibility profile from the released base art. No mesh rewriting, no global user/project graphics changes, no LFS substitution. Only surface candidates that preserved original triangles in the direct native-import study are selected; Far has no duplicate bake surface."""
from pathlib import Path
import sys,shutil,json,re
base=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve()
if out.exists():raise SystemExit('use a new trial directory; no overwrite')
shutil.copytree(base,out,ignore=shutil.ignore_patterns('.godot','*.uid'))
pfx=out/'Map001/Props/C-BED_MATTRESS-001';src=(pfx/'PF_MereResidentialSingle.tscn').read_text()
selected={'Near_wood','Near_ticking','Near_linen'}
for m in pfx.joinpath('meshes').glob('*.obj.import'):
 role,tier=m.name.replace('SM_Mere_','').split('.obj.import')[0].split('_')
 if tier+'_'+role not in selected:continue
 s=m.read_text();assert 'generate_lightmap_uv2=false' in s
 m.write_text(s.replace('generate_lightmap_uv2=false','generate_lightmap_uv2=true').replace('generate_lightmap_uv2_texel_size=0.2','generate_lightmap_uv2_texel_size=0.035'))
childs=re.findall(r'^\[node name="((?:Near|Far)_[^"]+)" type="MeshInstance3D" parent="\."\]',src,re.M);assert len(childs)==12
scene=['[gd_scene load_steps=2 format=3]','','[ext_resource type="PackedScene" path="res://Map001/Props/C-BED_MATTRESS-001/PF_MereResidentialSingle.tscn" id="base"]','','[node name="MereArchitecturalBakeCandidate" instance=ExtResource("base")]','metadata/lighting_scope = "Optional render-level eligibility only. Three physical Near surfaces may participate in static baking. Other fine geometry and all Far tiers keep their native meshes as dynamic-GI receivers where the containing map supplies probes. No baked result is bundled or implied."']
for ix,n in enumerate(childs):
 scene.extend(['',f'[node name="{n}" parent="." index="{ix}"]',f'gi_mode = {1 if n in selected else 2}'])
(out/'PF_Mere_Selective_Static_Lighting.tscn').write_text('\n'.join(scene)+'\n')
print('Selective native candidate with original asset and three actual primary receivers:',sorted(selected))
