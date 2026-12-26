"""Inert Godot 4.8 Silvo courtyard bench. Separate native receiving collision for the two real cast openings; no gameplay or structure simulation."""
from pathlib import Path
import numpy as np,math,json,sys
from mesh import loops_for,constrained,seatplane,back_position,back_sweep
p=Path(__file__).resolve().parents[1];P=p/'production';a=P/'Map001/Props/B-BENCH-003';URI='res://Map001/Props/B-BENCH-003/';SH='res://Map001/Props/C-TABLE-003/'
def ext(t,u,id):return f'[ext_resource type="{t}" path="{u}" id="{id}"]\n'
def save(f,s):f.write_text(s.strip()+'\n')
def vec(v):return 'Vector3('+', '.join(f'{z:.8f}'for z in v)+')'
def flat(o):return ', '.join(f'{v:.7f}'for v in np.asarray(o).ravel())
save(a/'MAT_SilvoProtectedTimber.gdshader','''
shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
uniform sampler2D face_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D end_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
void fragment(){
 bool end_cut=abs(UV.y)>90.0;
 vec3 c=end_cut?texture(end_color,vec2(UV.x-64.,UV.y+99.)).rgb:texture(face_color,UV).rgb;
 float lum=dot(c,vec3(.2126,.7152,.0722));
 // Protective, modestly pigmented oil, not radial grime or fake sky reflection.
 ALBEDO = mix(vec3(lum),c,.815)*vec3(.58,.61,.60);
 ROUGHNESS=end_cut?.62:clamp(texture(face_rough,UV).r*.76+.215,.35,.86);
 NORMAL_MAP=end_cut?vec3(.5,.5,1.):texture(face_normal,UV).rgb;NORMAL_MAP_DEPTH=.64;METALLIC=0.;
}
''')
s='[gd_resource type="ShaderMaterial" load_steps=6 format=3]\n\n'+ext('Shader',URI+'MAT_SilvoProtectedTimber.gdshader','sh')
for id,n in[('c','Wood092_Color'),('r','Wood092_Roughness'),('n','Wood092_NormalGL'),('e','Sella_original_endcut')]:s+=ext('Texture2D',SH+'textures/'+n+'.png',id)
s+='\n[resource]\nresource_name = "Silvo outdoor oil, registered project Wood092; original end grain"\nshader = ExtResource("sh")\n'
for k,id in[('face_color','c'),('face_rough','r'),('face_normal','n'),('end_color','e')]:s+=f'shader_parameter/{k} = ExtResource("{id}")\n'
save(a/'MAT_SilvoExteriorTimber.tres',s)
save(a/'MAT_SilvoCastSkin.gdshader','''
shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
uniform sampler2D metal_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D metal_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D metal_rough : filter_linear_mipmap_anisotropic, repeat_enable;
void fragment(){
 bool zinc=abs(UV.y)>24.0;
 vec2 tile=fract(UV);
 vec2 uv=vec2(tile.x,(tile.y+(zinc?1.:0.))*.5);
 vec2 slopex=dFdx(UV)*vec2(1.,.5);vec2 slopey=dFdy(UV)*vec2(1.,.5);
 // Separate semantically meaningful metal state: opaque powder is dielectric over the cast substrate.
 ALBEDO=textureGrad(metal_color,uv,slopex,slopey).rgb;
 ROUGHNESS=textureGrad(metal_rough,uv,slopex,slopey).r;
 NORMAL_MAP=textureGrad(metal_normal,uv,slopex,slopey).rgb;
 NORMAL_MAP_DEPTH=zinc?.50:.76;METALLIC=zinc?.82:0.;
}
''')
s='[gd_resource type="ShaderMaterial" load_steps=5 format=3]\n\n'+ext('Shader',URI+'MAT_SilvoCastSkin.gdshader','s')
for id,t in[('c','BaseColor'),('n','NormalGL'),('r','Roughness')]:s+=ext('Texture2D',URI+'textures/Silvo_CastAndZinc_'+t+'.png',id)
s+='\n[resource]\nresource_name = "Silvo cast enamel and underside zinc retainers"\nshader = ExtResource("s")\n'
for k,id in[('metal_color','c'),('metal_normal','n'),('metal_rough','r')]:s+=f'shader_parameter/{k} = ExtResource("{id}")\n'
save(a/'MAT_SilvoCastSkin.tres',s)
loops=loops_for(True);points,tri,missing,extra=constrained(loops);assert not missing and not extra;coords=[]
# Metric native collision shares one economical, two-hole shape between independent side nodes.
for x in[-.0125,.0125]:
 A=np.c_[np.repeat(x,len(points)),points[:,1]*.001,points[:,0]*.001]
 for t in tri:coords.extend(A[t].tolist())
start=0
for lp in loops:
 for i in range(len(lp)):
  A,B=lp[i],lp[(i+1)%len(lp)];vs=[(-.0125,A[1]*.001,A[0]*.001),(-.0125,B[1]*.001,B[0]*.001),(.0125,B[1]*.001,B[0]*.001),(.0125,A[1]*.001,A[0]*.001)]
  coords.extend([vs[j]for j in[0,1,2,0,2,3]])
save(a/'COL_SilvoCastApertures.tres','[gd_resource type="ConcavePolygonShape3D" format=3]\n\n[resource]\nresource_name = "Silvo two physically open cast apertures per end"\nbackface_collision = true\ndata = PackedVector3Array('+flat(coords)+')')
defs={'castfoot':(.057,.009,.081),'seat':(1.522,.0182,.0605),'back':(1.52,.064,.017)}
s='[gd_scene load_steps=11 format=3]\n\n'
for tier in ['Near','Far']:
 for role in['wood','steel']:s+=ext('ArrayMesh',URI+'meshes/SM_Silvo_'+role+'_'+tier+'.obj',tier+role)
s+=ext('Material',URI+'MAT_SilvoExteriorTimber.tres','w')+ext('Material',URI+'MAT_SilvoCastSkin.tres','f')+ext('Shape3D',URI+'COL_SilvoCastApertures.tres','cast')
for n,z in defs.items():s+=f'\n[sub_resource type="BoxShape3D" id="{n}"]\nsize = '+vec(z)+'\n'
s+='\n[node name="SilvoCourtyardBench" type="Node3D"]\nmetadata/asset_id = "B-BENCH-003"\nmetadata/scope = "Static courtyard bench with real arm/brace apertures, five seat and three back slats. No sitting interaction or real-world specification."\n'
for tier in ['Near','Far']:
 for role,mt in [('wood','w'),('steel','f')]:
  n=tier+role;s+=f'\n[node name="{n}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{n}")\nmaterial_override = ExtResource("{mt}")\nvisibility_range_{"end"if tier=="Near"else"begin"} = 13.0\nvisibility_range_{"end"if tier=="Near"else"begin"}_margin = 0.42\n'
  if tier=='Far':s+='visibility_range_end = 62.0\nvisibility_range_end_margin = 1.2\n'
s+='\n[node name="StaticMovement" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
def body(n,k,at,rot=(0,0,0),ext0=False):
 return f'\n[node name="{n}" type="CollisionShape3D" parent="StaticMovement"]\nposition = '+vec(at)+'\nrotation = '+vec(rot)+f'\nshape = {"ExtResource"if ext0 else"SubResource"}("{k}")\n'
for t,label in[(-1,'L'),(1,'R')]:
 s+=body('CastOpenSide'+label,'cast',(t*.788,0,0),ext0=True)
 for z,foot in[(-.2677,'Rear'),(.253,'Front')]:s+=body(foot+'Foot'+label,'castfoot',(t*.788,.0045,z))
for i,z in enumerate([-144.,-72.,0.,72.,144.]):
 s+=body('IndividualSeat'+str(i+1),'seat',(0,(seatplane(z)-.36)*.001,z*.001),(-math.atan(.043+2*5.2*z/155**2),0,0))
for i,y in enumerate([506.,613.,719.]):
 s+=body('ContinuousBack'+str(i+1),'back',(0,y*.001,(back_position(y)-7)*.001),(-math.atan(.247),0,0))
save(a/'PF_SilvoCourtyardBench.tscn',s)
save(P/'project.godot','''config_version=5
[application]
config/name="Map001 Silvo courtyard bench detached verification"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
[threading]
worker_pool/max_threads=2''')
(p/'proof/physical-collider-extraction.json').write_text(json.dumps({'source':'same native-mm 3D opening outlines as Far casting, deliberately simplified constant 25mm thick x for walking','cast_triangles_each':len(coords)//3,'shared_shapes':2,'other_primitive_shapes':12,'bbox_not_substituted_for_cast_openings':True,'holes_per_cast':2},indent=2)+'\n')
