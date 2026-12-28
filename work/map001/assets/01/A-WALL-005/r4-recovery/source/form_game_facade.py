"""Godot 4 assembly for a completely new, disclosed R4. No imported R3b asset or claims of identical optical finish.
An explicit continuous simplified outside collision surface stays at an actual representative facade/foot envelope.
Full empty service-side return is not bridged with a hull. Exterior glaze is an enamel applied to registered authentic scan fields."""
from pathlib import Path
import hashlib,sys,json,math
w=Path(sys.argv[1]);nat=w/'native';mat=w/'material';src=w/'source';base='res://assets/map001/architecture/A-WALL-005';dest=base+'/material'
shader='''shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
uniform sampler2D captured_ceramic : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D captured_roles : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D captured_relief : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
// Values are deliberately specified in scene-linear reflectance. The registered source was brown/gray, not green enamel.
uniform vec3 linear_enamel=vec3(0.14,0.265,0.207);
uniform float wear_under_enamel : hint_range(0.,1.,.01)=0.36;
uniform float base_roughness : hint_range(0.,1.,.01)=0.162;
uniform float capture_roughness_amount : hint_range(0.,1.,.01)=0.17;
uniform float relief_read : hint_range(0.,1.,.01)=0.19;
uniform float amount_of_glaze : hint_range(0.,1.,.01)=0.58;
uniform bool same_finish_matte_control=false;
float lin(float x){return x<=0.04045?x/12.92:pow((x+0.055)/1.055,2.4);}
float srgb(float x){return x<=0.0031308?12.92*x:1.055*pow(x,1./2.4)-0.055;}
void fragment(){
 vec3 s=texture(captured_ceramic,UV).rgb;
 vec3 c=OUTPUT_IS_SRGB?vec3(lin(s.r),lin(s.g),lin(s.b)):s;
 vec3 p=texture(captured_roles,UV).rgb;
 float luminance=dot(c,vec3(0.2126,0.7152,0.0722));
 float density=clamp(1.+wear_under_enamel*(sqrt(max(0.0001,luminance)/0.06613)-1.),0.73,1.30);
 vec3 actual=linear_enamel*density;ALBEDO=OUTPUT_IS_SRGB?vec3(srgb(actual.r),srgb(actual.g),srgb(actual.b)):actual;
 METALLIC=0.;ROUGHNESS=same_finish_matte_control?0.83:clamp(base_roughness+capture_roughness_amount*p.g,0.12,0.60);
 SPECULAR=0.47;CLEARCOAT=same_finish_matte_control?0.:amount_of_glaze;CLEARCOAT_ROUGHNESS=clamp(0.145+0.13*p.g,0.16,0.33);AO=mix(1.,p.r,0.55);
 vec2 xy=texture(captured_relief,UV).rg*2.-1.;vec3 nz=normalize(vec3(xy,sqrt(max(0.0001,1.-min(0.99999,dot(xy,xy))))));NORMAL_MAP=nz*.5+.5;NORMAL_MAP_DEPTH=relief_read;
}
'''
(mat/'SablewickOriginalEnamel.gdshader').write_text(shader)
for name,col,wear,gl,rough,rel in [('Sage',(0.140,0.265,0.207),.36,.58,.162,.19),('Ivory',(0.54,0.59,0.475),.22,.64,.14,.125)]:
 ss='[gd_resource type="ShaderMaterial" format=3]\n[ext_resource type="Shader" path="'+dest+'/SablewickOriginalEnamel.gdshader" id="sh"]\n'
 for key,p in [('color','FiredBody_005.jpg'),('op','OpticalRoles_005.png'),('normal','ReliefNormalGL_005.png')]:ss+=f'[ext_resource type="Texture2D" path="{dest}/TEX_URB_Sablewick_{p}" id="{key}"]\n'
 ss+='[resource]\nshader = ExtResource("sh")\n'+ ''.join(f'shader_parameter/{key} = ExtResource("{ref}")\n' for key,ref in [('captured_ceramic','color'),('captured_roles','op'),('captured_relief','normal')])
 ss+=f'shader_parameter/linear_enamel = Vector3{col}\nshader_parameter/wear_under_enamel = {wear}\nshader_parameter/base_roughness = {rough}\nshader_parameter/capture_roughness_amount = 0.17\nshader_parameter/relief_read = {rel}\nshader_parameter/amount_of_glaze = {gl}\n'
 (mat/('MAT_URB_Sablewick'+name+'_005.tres')).write_text(ss)
roles={'WallGround':'cast','UpperPlaster':'plaster','SettingBed':'bed','CastToe':'cast','GlazedField':'green','FormedListel':'ivory'}
s='[gd_scene format=3]\n'
for nm,path in [('cast','res://MAT_URB_Concrete_Cast_001.tres'),('plaster','res://MAT_URB_Plaster_Painted_001.tres'),('green',dest+'/MAT_URB_SablewickSage_005.tres'),('ivory',dest+'/MAT_URB_SablewickIvory_005.tres')]:s+=f'[ext_resource type="Material" path="{path}" id="{nm}"]\n'
for tier in ['Near','Far']:
 for n in roles:
  path=f'SM_URB_Sablewick{n}'+('_LOD1' if tier=='Far' else '')+'_005.obj';s+=f'[ext_resource type="Mesh" path="{base}/{path}" id="{tier}{n}"]\n'
s+='''[sub_resource type="StandardMaterial3D" id="bed"]
albedo_color = Color(0.345,0.342,0.305,1)
roughness = 0.89
'''
# convex named section: two main straight spans and one fan on both sides, topologically correct reentrant corner
S=3.84;R=.16;arc=[(S+R*math.sin(j*math.pi/40),.09+R*math.cos(j*math.pi/40)) for j in range(21)]
def arc_ext(q):
 return [(S+(R+q)*math.sin(j*math.pi/40),.09+(R+q)*math.cos(j*math.pi/40)) for j in range(21)]
def add_formed(vol,lo,hi,q):
 global s
 outside=arc_ext(q);sectors=[[(0.,0.),(3.75,0.),(3.75,.25+q),(0.,.25+q)],[(3.75,0.),(3.75,.25+q)]+outside+[(4.+q,0.)],[(3.75,-.5),(4.+q,-.5),(4.+q,0.),(3.75,0.)]]
 for i,p in enumerate(sectors):
  key=f'{vol}{i}';pts=[(x,y,z) for y in (lo,hi) for x,z in p];s+=f'[sub_resource type="ConvexPolygonShape3D" id="{key}"]\nmargin = 0.0\npoints = PackedVector3Array('+','.join(f'{v:.8f}' for pt in pts for v in pt)+')\n'
for p in [('Base',0.,.143,.043),('Body',.143,1.145,.021),('Upper',1.145,3.,.0205)]:add_formed(*p)
s+='[node name="SablewickShopfront" type="Node3D"]\n'
for tier in ('Near','Far'):
 s+=f'[node name="{tier}" type="Node3D" parent="."]\n'
 for n,matkey in roles.items():
  ref=f'SubResource("{matkey}")' if matkey=='bed' else f'ExtResource("{matkey}")'
  s+=f'[node name="{n}" type="MeshInstance3D" parent="{tier}"]\nmesh = ExtResource("{tier}{n}")\nmaterial_override = {ref}\nvisibility_range_'+('end' if tier=='Near' else 'begin')+' = 12.0\n'
s+='[node name="MasonryContact" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
for volume in ['Base','Body','Upper']:
 for i in range(3):s+=f'[node name="{volume}{i}" type="CollisionShape3D" parent="MasonryContact"]\nshape = SubResource("{volume}{i}")\n'
(nat/'PF_URB_Sablewick_Formed_Corner_Facade_005.tscn').write_text(s)
(w/'fixtures/project.fixture').write_text('config_version=5\n[application]\nconfig/name="Map001 Sablewick faience R4 independent fixture"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[physics]\n3d/physics_engine="GodotPhysics3D"\n[threading]\nworker_pool/max_threads=3\n')
for p in nat.glob('*.obj'):
 path=base+'/'+p.name;md=hashlib.md5(path.encode(),usedforsecurity=False).hexdigest();imp=f'res://.godot/imported/{p.name}-{md}.mesh';p.with_suffix('.obj.import').write_text(f'[remap]\nimporter="wavefront_obj"\nimporter_version=1\ntype="Mesh"\npath="{imp}"\n[deps]\nfiles=["{imp}"]\nsource_file="{path}"\ndest_files=["{imp}"]\n[params]\ngenerate_tangents=true\ngenerate_lods=false\ngenerate_shadow_mesh=true\ngenerate_lightmap_uv2=true\ngenerate_lightmap_uv2_texel_size=0.00024\nscale_mesh=Vector3(1,1,1)\noffset_mesh=Vector3(0,0,0)\nforce_disable_mesh_compression=true\n')
