"""Editable Godot static furniture. Native player proxies stay out of the underseat and between the real arms. No AI or gameplay system changes."""
from pathlib import Path
import numpy as np,math
R=Path(__file__).resolve().parents[1];P=R/'production';a=P/'Map001/Props/C-CHAIR-003';URI='res://Map001/Props/C-CHAIR-003/'
def ext(t,path,id):return '[ext_resource type="'+t+'" path="'+path+'" id="'+id+'"]\n'
def save(p,s):p.write_text(s.strip()+'\n')
save(a/'MAT_IdraUpholstery.gdshader','''
shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
uniform sampler2D weave_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D weave_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D weave_rough : filter_linear_mipmap_anisotropic, repeat_enable;
void fragment(){
 bool sole = abs(UV.y) > 74.0;
 bool binding = !sole && abs(UV.y)>25.0;
 vec2 uv = UV;
 ALBEDO = sole ? vec3(.035,.039,.036) : texture(weave_color,uv).rgb * (binding?0.74:1.0);
 ROUGHNESS = sole ? .88 : clamp(texture(weave_rough,uv).r+(binding?.022:0.),0.,1.);
 NORMAL_MAP=sole?vec3(.5,.5,1.):texture(weave_normal,uv).rgb;
 NORMAL_MAP_DEPTH=binding?.43:.70;
 METALLIC=0.0;
}
''')
s='[gd_resource type="ShaderMaterial" load_steps=5 format=3]\n\n'+ext('Shader',URI+'MAT_IdraUpholstery.gdshader','s')
for k,n in[('c','BaseColor'),('n','NormalGL'),('r','Roughness')]:s+=ext('Texture2D',URI+'textures/Idra_Hopsack_'+n+'.png',k)
s+='\n[resource]\nresource_name = "Idra original slate 2-over-2 hopsack and welt"\nshader = ExtResource("s")\nshader_parameter/weave_color = ExtResource("c")\nshader_parameter/weave_normal = ExtResource("n")\nshader_parameter/weave_rough = ExtResource("r")\n';save(a/'MAT_IdraUpholstery.tres',s)
defs={'seat':(.453,.063,.402),'arm':(.042,.031,.414),'leg_front':(.028,.560,.030),'leg_rear':(.028,.564,.031),'back_main':(.390,.095,.020),'back_end':(.081,.091,.020),'back_stile':(.025,.300,.024)}
s='[gd_scene load_steps='+str(7+len(defs))+' format=3]\n\n'
for tier in ['Near','Far']:
 for role in ['wood','cloth']:s+=ext('ArrayMesh',URI+'meshes/SM_Idra_'+role+'_'+tier+'.obj',tier+role)
s+=ext('Material','res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres','w')+ext('Material',URI+'MAT_IdraUpholstery.tres','c')
def vec(v):return 'Vector3('+', '.join(f'{float(i):.8f}'for i in v)+')'
for n,d in defs.items():s+=f'\n[sub_resource type="BoxShape3D" id="{n}"]\nsize = '+vec(d)+'\n'
s+='\n[node name="IdraOccasionalChair" type="Node3D"]\nmetadata/asset_id = "C-CHAIR-003"\nmetadata/scope = "Intact static occasional chair; no seating interaction, pickups, destruction or real load rating."\n'
for tier in ['Near','Far']:
 for role,mat in [('wood','w'),('cloth','c')]:
  n=tier+role;s+=f'\n[node name="{n}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{n}")\nmaterial_override = ExtResource("{mat}")\nvisibility_range_{"end"if tier=="Near"else"begin"} = 9.0\nvisibility_range_{"end"if tier=="Near"else"begin"}_margin = 0.27\n'
  if tier=='Far':s+='visibility_range_end = 60.0\nvisibility_range_end_margin = 1.0\n'
s+='\n[node name="StaticMovement" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
def solid(n,k,x,angles=(0.,0.,0.)):
 return f'\n[node name="{n}" type="CollisionShape3D" parent="StaticMovement"]\nposition = '+vec(x)+'\nrotation = '+vec(angles)+f'\nshape = SubResource("{k}")\n'
s+=solid('SeatCushion','seat',[0,.392,.002],[-math.atan(.035),0,0])+solid('BackCrown','back_main',[0,.668,-.242],[-.12,0,0])
for sign,label in[(-1,'L'),(1,'R')]:
 s+=solid('BentArm'+label,'arm',[sign*.265,.568,-.003])+solid('SeatBackStile'+label,'back_stile',[sign*.245,.502,-.197],[-.085,0,0])+solid('BackReturn'+label,'back_end',[sign*.226,.661,-.217],[-.125,-.29*sign,0])
 for name,k,front in [('Front','leg_front',True),('Rear','leg_rear',False)]:
  z=(.205 if front else -.2095);dz=(-.072 if front else .089);s+=solid(name+'Stile'+label,k,[sign*.268,.278,z],[math.atan2(dz,.557),0,0.025*sign])
save(a/'PF_IdraOccasionalChair.tscn',s)
save(P/'project.godot','''config_version=5
[application]
config/name="Map001 Idra occasional chair - detached"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
[threading]
worker_pool/max_threads=2''')
