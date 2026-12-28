"""Native isolated Godot R2 suite. Visual surfaces share one original source atlas; near and lower tiers preserve all four finish roles."""
from pathlib import Path
import json,math
import numpy as np
from geometry import ctrline,loc,ROLES
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/C-TABLE-004';A.mkdir(exist_ok=True,parents=True);URI='res://Map001/Props/C-TABLE-004/'
def save(p,s):p.write_text(s.strip()+'\n')
def ext(typ,path,key):return f'[ext_resource type="{typ}" path="{URI}{path}" id="{key}"]\n'
save(A/'MAT_Tressa_R2_Finishes.gdshader','''shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
uniform sampler2D base : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rgh : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nrm : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform int role_row : hint_range(0,3);
uniform float metal_fraction : hint_range(0.0,1.0);
uniform float micro_strength : hint_range(0.0,1.0);
void fragment(){
 vec2 p=fract(UV);
 // Respect the actual role-local physical repeat. Keep the atlas footprint bounded to the assigned band.
 float guard=clamp(0.6*max(abs(dFdx(UV.y)),abs(dFdy(UV.y))),1.0/512.0,.249);
 float y=mix(guard,1.0-guard,p.y);
 vec2 q=vec2(p.x,(float(role_row)+y)*.25);
 vec2 du=dFdx(UV), dv=dFdy(UV);
 // Cap footprint at level 7 in the 512-pixel role tile: a 512x2048 atlas has 11 native mips; its final levels combine different material roles.
 float cap=min(1.0,.25/max(max(length(du),length(dv)),.0000001));
 vec2 dx=du*vec2(1.0,.25)*cap,dy=dv*vec2(1.0,.25)*cap;
 ALBEDO=textureGrad(base,q,dx,dy).rgb;
 ROUGHNESS=textureGrad(rgh,q,dx,dy).r;
 NORMAL_MAP=textureGrad(nrm,q,dx,dy).rgb; NORMAL_MAP_DEPTH=micro_strength; METALLIC=metal_fraction;
}''')
for i,nm in enumerate(ROLES):
 t='[gd_resource type="ShaderMaterial" load_steps=5 format=3]\n\n'+ext('Shader','MAT_Tressa_R2_Finishes.gdshader','sh')
 for k,v in zip(['base','rgh','nrm'],['BaseColor','Roughness','NormalGL']):t+=ext('Texture2D','textures/Tressa_FinishRoles_'+v+'.png',k)
 t+=f'\n[resource]\nresource_name = "Tressa R2 · {nm}"\nshader = ExtResource("sh")\n'
 for k in ['base','rgh','nrm']:t+=f'shader_parameter/{k} = ExtResource("{k}")\n'
 t+=f'shader_parameter/role_row = {i}\nshader_parameter/metal_fraction = {[0,0,.83,0][i]}\nshader_parameter/micro_strength = {[.72,.82,.65,.78][i]}\n';save(A/f'MAT_Tressa_R2_{nm}.tres',t)
txt='[gd_scene format=3]\n\n'
for tier in ['Near','Far']:
 for n in ROLES:txt+=ext('ArrayMesh',f'meshes/SM_Tressa_R2_{n}_{tier}.obj',tier+n)
for n in ROLES:txt+=ext('Material',f'MAT_Tressa_R2_{n}.tres',n)
coords=[];ds='';nodes='';local=ctrline(False)
# One shared slender capsule per section and repeated feet use the same shape resources. Open volume stays under the top.
idx=[0,8,12,16,21,24,32]
for j,(a,b) in enumerate(zip(idx[:-1],idx[1:])):
 p0=local[a].copy();p1=local[b].copy()
 if j==0:p0+=(p1-p0)*((8.80-p0[1])/(p1[1]-p0[1])) # Keep first round cap above the actual grade; visible rubber sole provides the base.
 lng=float(np.linalg.norm(p1-p0))*.001;ds+=f'\n[sub_resource type="CapsuleShape3D" id="leg_{j}"]\nradius = 0.0084\nheight = {lng+.0168:.9f}\n'
 for i in range(3):
  f=loc(i,*p0)*.001;t=loc(i,*p1)*.001;d=t-f;v=d/np.linalg.norm(d);axis=np.array([0.,0.,1.]) if abs(v[2])<.87 else np.array([1.,0.,0.]);u=np.cross(v,axis);u/=np.linalg.norm(u);w=np.cross(u,v);basis=np.stack([u,v,w],1);data=np.r_[basis.ravel(),(f+t)*.5]
  nodes+=f'\n[node name="Tube{i+1}_{j+1}" type="CollisionShape3D" parent="StaticMovement"]\ntransform = Transform3D('+', '.join(f'{x:.9f}' for x in data)+f')\nshape = SubResource("leg_{j}")\n'
for i in range(3):
 p=loc(i,217,3.5,13)*.001
 nodes+=f'\n[node name="Sole{i+1}" type="CollisionShape3D" parent="StaticMovement"]\nposition = Vector3('+', '.join(f'{x:.9f}'for x in p)+')\nshape = SubResource("sole")\n'
txt+='\n[sub_resource type="CylinderShape3D" id="top"]\nradius = 0.26035\nheight = 0.0108\n\n[sub_resource type="CylinderShape3D" id="sole"]\nradius = 0.01015\nheight = 0.007\n'+ds
txt+='\n[node name="TressaRecoveryR2" type="Node3D"]\nmetadata/asset_id = "C-TABLE-004"\nmetadata/revision = "R2.3-pressed-recovery-new-source"\nmetadata/scope = "Inert static urban side table, no moving or real equipment function."\n'
for tier in ['Near','Far']:
 for n in ROLES:
  txt+=f'\n[node name="{tier}_{n}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{tier+n}")\nmaterial_override = ExtResource("{n}")\n'
  if tier=='Near':txt+='visibility_range_end = 5.5\nvisibility_range_end_margin = 0.25\n'
  else:txt+='visibility_range_begin = 5.5\nvisibility_range_begin_margin = 0.25\nvisibility_range_end = 35.0\nvisibility_range_end_margin = 1.0\n'
txt+='\n[node name="StaticMovement" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n\n[node name="FormedTop" type="CollisionShape3D" parent="StaticMovement"]\nposition = Vector3(0,0.4998,0)\nshape = SubResource("top")\n'+nodes
save(A/'PF_TressaCompactTable_R2.tscn',txt);save(P/'project.godot','''config_version=5
[application]
config/name="Map001 Tressa R2 source recovery"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
[threading]
worker_pool/max_threads=2''')
