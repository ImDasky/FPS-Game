"""Mere native game asset: shared existing Sella CC0 Wood092 resource; 5 material instances on 4 original textile roles. Inert and static."""
from pathlib import Path
import json,math
import numpy as np
from meshkit import ROOT,ASSET,rr
A=ASSET;P=ROOT/'production';URI='res://Map001/Props/C-BED_MATTRESS-001/';Q=ROOT/'proof';defs=['wood','ticking','welt','linen','blanket','felt']
def txt(p,s):p.write_text(s.strip()+'\n')
def ext(t,n,k):return f'[ext_resource type="{t}" path="{URI}{n}" id="{k}"]\n'
txt(A/'MAT_MereWoven.gdshader','''shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
uniform sampler2D pigment : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D arh : filter_linear_mipmap_anisotropic, repeat_enable;
uniform int role_row : hint_range(0,3);
uniform vec3 finish_multiplier = vec3(1.0);
uniform float normal_strength : hint_range(0,1);
void fragment(){
 vec2 f=fract(UV);
 vec2 x=dFdx(UV),y=dFdy(UV);
 float guard=clamp(max(abs(x.y),abs(y.y))*.62,1./768.,.249);
 vec2 q=vec2(f.x,(float(role_row)+mix(guard,1.-guard,f.y))*.25);
 float c=min(1.,.25/max(max(length(x),length(y)),.00000001));vec2 dx=x*vec2(1.,.25)*c;vec2 dy=y*vec2(1.,.25)*c;
 ALBEDO=textureGrad(pigment,q,dx,dy).rgb*finish_multiplier;
 vec3 packed=textureGrad(arh,q,dx,dy).rgb;ROUGHNESS=packed.g;AO=packed.r;METALLIC=0.;
 NORMAL_MAP=textureGrad(relief,q,dx,dy).rgb;NORMAL_MAP_DEPTH=normal_strength;
}''')
for nm,row,strength,mult in [('ticking',0,.56,(1,1,1)),('welt',1,.63,(1,1,1)),('linen',2,.61,(1,1,1)),('blanket',3,.76,(1,1,1)),('felt',1,.45,(.085,.09,.085))]:
 s='[gd_resource type="ShaderMaterial" load_steps=5 format=3]\n\n'+ext('Shader','MAT_MereWoven.gdshader','s')
 for k,suf in [('pigment','BaseColor'),('arh','ARH'),('relief','NormalGL')]:s+=ext('Texture2D','textures/Mere_WovenRoles_'+suf+'.png',k)
 s+='\n[resource]\nresource_name = "Mere '+nm+'"\nshader = ExtResource("s")\n'
 for k in ['pigment','arh','relief']:s+='shader_parameter/'+k+' = ExtResource("'+k+'")\n'
 s+=f'shader_parameter/role_row = {row}\nshader_parameter/normal_strength = {strength}\nshader_parameter/finish_multiplier = Vector3({mult[0]}, {mult[1]}, {mult[2]})';txt(A/('MAT_Mere_'+nm+'.tres'),s)
s='[gd_scene format=3]\n\n'
for lv in ['Near','Far']:
 for nm in defs:s+=ext('ArrayMesh','meshes/SM_Mere_'+nm+'_'+lv+'.obj',lv+nm)
for nm in defs:
 s+=('[ext_resource type="Material" path="res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres" id="wood"]\n'if nm=='wood'else ext('Material','MAT_Mere_'+nm+'.tres',nm))
def xyz(q):return ', '.join(f'{float(v)*.001:.7f}' for v in q)
shapes='';snodes='\n[node name="StaticMovement" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
def box(name,cen,dimensions):
 global shapes,snodes
 shapes+=f'\n[sub_resource type="BoxShape3D" id="{name}"]\nsize = Vector3('+xyz(dimensions)+')\n'
 snodes+=f'\n[node name="{name}" type="CollisionShape3D" parent="StaticMovement"]\nshape = SubResource("{name}")\nposition = Vector3('+xyz(cen)+')\n'
def hull(name,points):
 global shapes,snodes
 shapes+=f'\n[sub_resource type="ConvexPolygonShape3D" id="{name}"]\npoints = PackedVector3Array('+', '.join(xyz(p) for p in points)+')\n'
 snodes+=f'\n[node name="{name}" type="CollisionShape3D" parent="StaticMovement"]\nshape = SubResource("{name}")\n'
rim=rr(450.,945.,39.,4);hull('RoundedMattressSupport',[(x,h,z)for h in [277,450.]for x,z in rim])
for i,x in enumerate([-472,472]):box('SideRail'+str(i),(x,237,0),(32,111,1912))
for i,z in enumerate([-970.,970.]):box('EndRail'+str(i),(0,237,z),(922.,111,31.))
for i,(x,z)in enumerate([(x,z)for z in [-970,970]for x in [-472,472]]):
 h=754 if z<0 else 294;box('GroundedFrameStile'+str(i),(x,h*.5,z),(34.,h,34))
for layer in [0,1]:
 for j,(left,right)in enumerate(zip(np.linspace(-460,460,9)[:-1],np.linspace(-460,460,9)[1:])):
  pts=[]
  for x in [left,right]:
   q=(x/465)**2;top=671.5-37.*q if layer==0 else 807.-61.*q;hh=70. if layer==0 else 107.
   for y in [top-hh+.8,top-.8]:
    where=-981.-20.*(1-q)-(y-620)*.047
    for z in [where-8.8,where+8.8]:pts.append((x,y,z))
  hull('Crest'+str(layer)+'_'+str(j),pts)
s+=shapes+'\n[node name="MereResidentialSingle" type="Node3D"]\nmetadata/asset_id = "C-BED_MATTRESS-001"\nmetadata/revision = "R1.3-doubled-cloth-return"\nmetadata/scope = "Inert domestic furniture. Flexible blanket/pillow excluded from gameplay collision."\n'
for lv in ['Near','Far']:
 for nm in defs:
  s+=f'\n[node name="{lv}_{nm}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{lv+nm}")\nmaterial_override = ExtResource("{nm}")\n'
  s+=('visibility_range_end = 6.5\nvisibility_range_end_margin = 0.3\n'if lv=='Near' else 'visibility_range_begin = 6.5\nvisibility_range_begin_margin = 0.3\nvisibility_range_end = 40.0\nvisibility_range_end_margin = 0.8\n')
s+=snodes;txt(A/'PF_MereResidentialSingle.tscn',s)
txt(P/'project.godot','''config_version=5
[application]
config/name="Map001 Mere isolated native verification"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
[threading]
worker_pool/max_threads=2''')
