"""Use only exact pre-existing shared optics shaders/maps pinned from authenticated original Git. 
New per-shard actual geometric caliper maps encode saved native source mesh gauge; no donor duplicates.
"""
from pathlib import Path
import numpy as np,json
from PIL import Image
p=Path(__file__).resolve().parents[1];D=p/'production';data=json.loads((p/'proof/source-geometry.json').read_text())
shared='../../../../F-GLASS_PILE-002/r4/production'
# Inert fictional visual parameter instances; use actual project flint and commercial glass source as the family cues.
inst={'clear':{'face':[.90,.945,.928],'edge':[.70,.84,.805],'ext':.052,'abs':[14,5,10]},
      'green':{'face':[.80,.905,.858],'edge':[.49,.71,.60],'ext':.075,'abs':[35,9,23]}}
def color(a):return ', '.join(map(str,a+[1]))
def actual_obj(path):
 return np.array([list(map(float,l.split()[1:]))for l in path.read_text().splitlines()if l.startswith('v ')])*1000
def mtext(n,fam,close):
 q=inst[fam]
 shader='Comber_CloseOptical.gdshader' if close else 'Comber_TumbledGlass.gdshader'
 t=f'''[gd_resource type="ShaderMaterial" load_steps={5 if close else 4} format=3]

[ext_resource type="Shader" path="{shared}/materials/{shader}" id="s"]
[ext_resource type="Texture2D" path="{shared}/maps/Comber_Control.png" id="mask"]
[ext_resource type="Texture2D" path="{shared}/maps/Comber_MicroNormalGL.png" id="n"]
'''
 if close:t+=f'[ext_resource type="Texture2D" path="../maps/{n}_actual_caliper.png" id="h"]\n'
 t+=f'''
[resource]
resource_name = "Harthfen_{n}_{'Near'if close else 'Far'}_shared_project_glazing"
shader = ExtResource("s")
shader_parameter/tint_face = Color({color(q['face'])})
shader_parameter/tint_edge = Color({color(q['edge'])})
shader_parameter/extinction = {q['ext']}
shader_parameter/surface_data = ExtResource("mask")
shader_parameter/micro_normal = ExtResource("n")
'''
 if close:
  t+=f'''shader_parameter/shell_mm = {data[n]['tiers']['Near']['original_nominal_face_thickness_mm']}
shader_parameter/absorption_per_m = Vector3({', '.join(map(str,q['abs']))})
shader_parameter/mesh_caliper = ExtResource("h")
'''
 return t
proof=[];S=128
for n,q in data.items():
 tier=q['tiers']['Near'];c=tier['caliper'];vv=actual_obj(D/'meshes'/f'Near_{n}.obj')
 # Correlate actual exterior wall paired positions in persisted source mesh, not invented texture values.
 v=[]
 for pos,target in zip(tier['outline_world_mm'],c['edge_midwall_caliper_mm'][:-1]):
  ids=np.where(np.linalg.norm(vv[:,[0,2]]-pos,axis=1)<.000015)[0];assert len(ids)==2,(n,pos,len(ids));real=float(vv[ids,1].max()-vv[ids,1].min());assert abs(real-target)<.00002
  v.append(real)
 v.append(v[0])
 broad=float(vv[:,1].max()-vv[:,1].min());assert abs(broad-c['constant_broad_caliper_mm'])<.00002
 py,px=np.mgrid[0:S,0:S];U=(px+.5)/S;V=1-(py+.5)/S;u=np.clip((U-.035)/.93,0,1);edge=np.interp(u,c['edge_u'],v);height=np.where(V>.775,edge,broad)
 enc=np.uint8(np.round(np.clip(height/8,0,1)*255));path=D/'maps'/f'{n}_actual_caliper.png';Image.fromarray(enc,'L').save(path,optimize=True)
 decoded=enc.astype(float)*8/255
 proof.append({'part':n,'actual_near_geometry_obj':f'production/meshes/Near_{n}.obj','actual_broad_mm':broad,'actual_edge_midwall_minmax_mm':[float(min(v)),float(max(v))],'real_outer_paired_vertices':len(v)-1,'max_quantization_mm':float(np.max(abs(decoded-height))),'map_path':str(path.relative_to(p)),'caliper_encode_mm_per_fullscale':8.,'map_size_px':[S,S]})
 (D/'materials'/f'{n}_Near.tres').write_text(mtext(n,q['family'],True))
for k in inst:(D/'materials'/f'{k}_Far.tres').write_text(mtext(k,k,False))
names=list(data);N=1+2*len(names)+len(names)+2
t=f'[gd_scene load_steps={N} format=3]\n\n'
for n in names:
 for tier in ['Near','Far']:t+=f'[ext_resource type="ArrayMesh" path="meshes/{tier}_{n}.obj" id="g{tier}{n}"]\n'
 t+=f'[ext_resource type="Material" path="materials/{n}_Near.tres" id="mNear{n}"]\n'
for k in inst:t+=f'[ext_resource type="Material" path="materials/{k}_Far.tres" id="mFar{k}"]\n'
t+='\n[node name="Harthfen_WindowGlassScatter" type="Node3D"]\nmetadata/asset_id = "F-GLASS_PILE-003"\nmetadata/use = "Inert original window glazing scatter: no collider, no events, no gameplay apparatus. Clear and muted iron-green flat pane pieces, real geometric thickness and edge bevels."\nmetadata/optics = "Authentic original shared project shader/maps, per-shard actual caliper. Near bounded opaque-only screen approximation, far tinted coverage. No native GPU/caustics claim."\n'
for tier in ['Near','Far']:
 for n,q in data.items():
  mt=f'mNear{n}'if tier=='Near'else f'mFar{q["family"]}'
  t+=f'\n[node name="{tier}_{n}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("g{tier}{n}")\nmaterial_override = ExtResource("{mt}")\ncast_shadow = 0\nsorting_use_aabb_center = true\nvisibility_range_begin = {0.0 if tier=="Near"else 1.85}\nvisibility_range_end = {1.85 if tier=="Near"else 9.0}\n'
(D/'F-GLASS_PILE-003.tscn').write_text(t)
(p/'proof/caliper-from-real-mesh.json').write_text(json.dumps({'actual_corners':proof,'materials':inst,'shared_note':'Shader/maps exact authenticated prior bodies; new asset references original canonical sibling path. No shared donor duplication. This is authored glass opacity/screen response, not measured optical constants or true GPU proof.'},indent=2)+'\n')
