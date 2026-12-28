"""Original quiet contact-wear atlas and four native working materials. No photo, commercial extraction or random noise."""
from pathlib import Path
import sys, json
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
P=Path(__file__).resolve().parents[1];D=P/'production';S=512;SS=3;M=Image.new('L',(S*SS,S*SS));g=ImageDraw.Draw(M)
def stroke(coords,width,value):
 p=[(int(x*S*SS),int((1-y)*S*SS))for x,y in coords]
 g.line(p,fill=value,width=max(1,int(width*SS)),joint='curve')
def bez(a,b,c,d):
 t=np.linspace(0,1,51)[:,None];return(1-t)**3*np.array(a)+3*(1-t)**2*t*np.array(b)+3*(1-t)*t*t*np.array(c)+t**3*np.array(d)
# Several distinct wiped contact arcs intentionally limited to the curved lower-third surface; opposing faces stay clear.
for ox,oy,a,b,c,d,w,val in [
 (0,0,(.11,.23),(.18,.218),(.25,.214),(.33,.222),.8,100),(.004,.004,(.11,.23),(.18,.218),(.25,.214),(.306,.220),.55,65),
 (0,0,(.45,.18),(.50,.17),(.57,.177),(.63,.194),1.25,107),(.008,.009,(.49,.18),(.51,.175),(.57,.180),(.60,.19),.7,77),
 (0,0,(.74,.32),(.758,.31),(.778,.31),(.795,.316),.65,81),(0,0,(.17,.55),(.18,.547),(.21,.541),(.245,.542),.65,70),
 (0,0,(.83,.17),(.86,.18),(.864,.183),(.877,.197),.78,83),(0,0,(.54,.64),(.55,.649),(.575,.654),(.58,.669),.55,67),
 ]:
 stroke(bez(a,b,c,d)+[ox,oy],w,val)
# Edge evidence is its own UV strip (.795-.970). This is a rolled, rubbed perimeter, not painted damage on the nominal broad face.
for a,b,c,d,w in [((.06,.86),(.09,.85),(.18,.844),(.23,.860),3.4),((.27,.9),(.34,.906),(.38,.892),(.40,.879),1.8),((.51,.883),(.535,.87),(.59,.863),(.64,.869),4),((.72,.91),(.79,.90),(.82,.89),(.86,.886),2.7),((.90,.85),(.92,.847),(.93,.854),(.945,.862),1.6)]:
 stroke(bez(a,b,c,d),w,164)
small=M.resize((S,S),Image.Resampling.LANCZOS);rub=np.asarray(small).astype(np.float32)/255;v,u=np.mgrid[0:S,0:S];v=1-(v+.5)/S;u=(u+.5)/S;rim=np.clip((v-.757)/.023,0,1);zone=(np.exp(-((v-.19)/.054)**2)*(.55+.45*np.cos((u-.21)*np.pi*2))*.25);rough=.082+rim*.154+rub*.205+zone*.040
packed=np.stack([rough,np.clip(rub+zone*.2,0,1),rim],axis=2)
def img(a):return Image.fromarray(np.uint8(np.clip(np.rint(a*255),0,255)))
img(packed).save(D/'maps/Comber_Control.png',optimize=True)
g0,g1=np.gradient(np.asarray(small.filter(ImageFilter.GaussianBlur(.62)),dtype=float)/255);nx=.23*g1;ny=-.23*g0;nz=np.ones_like(nx);n=np.stack([nx,ny,nz],2);n/=np.linalg.norm(n,axis=2)[:,:,None];img(.5+.5*n).save(D/'maps/Comber_MicroNormalGL.png',optimize=True)
# These are authored display colours for realtime tinted coverage, not calibrated measured glass absorption.
materials={'Amber':([.50,.27,.090],[.255,.115,.030],.26),'Olive':([.384,.488,.222],[.16,.224,.079],.23),'Seafoam':([.67,.827,.745],[.32,.555,.442],.162),'Flint':([.869,.909,.877],[.64,.755,.665],.095)}
shader='''shader_type spatial;
render_mode blend_mix, depth_prepass_alpha, cull_back, diffuse_burley, specular_schlick_ggx;
uniform vec4 tint_face : source_color;
uniform vec4 tint_edge : source_color;
uniform float extinction : hint_range(0.03,0.40);
uniform sampler2D surface_data : hint_default_white, repeat_disable, filter_linear_mipmap_anisotropic;
uniform sampler2D micro_normal : hint_normal, repeat_disable, filter_linear_mipmap_anisotropic;
void fragment(){
 vec3 response=texture(surface_data,UV).rgb;
 float nv=clamp(dot(normalize(NORMAL),normalize(VIEW)),0.0,1.0);
 float fr=0.042+0.958*pow(1.0-nv,5.0);
 float edge=response.b;
 ALBEDO=mix(tint_face.rgb,tint_edge.rgb,edge*0.81+0.13*(1.0-nv));
 ROUGHNESS=clamp(response.r,0.055,0.49); METALLIC=0.0; SPECULAR=0.55;
 NORMAL_MAP=texture(micro_normal,UV).rgb; NORMAL_MAP_DEPTH=0.7;
 ALPHA=clamp(extinction+edge*(0.11+extinction*0.35)+fr*0.61+response.g*0.11,0.065,0.88);
}
'''
(D/'materials/Comber_TumbledGlass.gdshader').write_text(shader)
for name,(face,edge,ex)in materials.items():
 c=lambda q:', '.join([*(str(x)for x in q),'1'])
 (D/f'materials/{name}.tres').write_text(f'''[gd_resource type="ShaderMaterial" load_steps=4 format=3]

[ext_resource type="Shader" path="Comber_TumbledGlass.gdshader" id="s"]
[ext_resource type="Texture2D" path="../maps/Comber_Control.png" id="mask"]
[ext_resource type="Texture2D" path="../maps/Comber_MicroNormalGL.png" id="n"]

[resource]
resource_name = "Comber_{name}_realtime_tinted_glass"
shader = ExtResource("s")
shader_parameter/tint_face = Color({c(face)})
shader_parameter/tint_edge = Color({c(edge)})
shader_parameter/extinction = {ex}
shader_parameter/surface_data = ExtResource("mask")
shader_parameter/micro_normal = ExtResource("n")
''')
from form import parts
scene='[gd_scene load_steps=15 format=3]\n\n'
for k in materials:scene+=f'[ext_resource type="Material" path="materials/{k}.tres" id="m{k}"]\n'
for tier in ['Near','Far']:
 for k in parts:scene+=f'[ext_resource type="ArrayMesh" path="meshes/{tier}_{k["n"]}.obj" id="g{tier}{k["n"]}"]\n'
scene+='\n[node name="Comber_TumbledBottleGlass" type="Node3D"]\nmetadata/asset_id = "F-GLASS_PILE-002"\nmetadata/use = "Inert floor dressing, no object collision, no particles or break logic"\nmetadata/optics = "Original portable tinted-alpha BRDF approximation: no SSR/refraction samples and no simulated volumetric transmission in game."\n'
for tier in ['Near','Far']:
 for k in parts:
  n=k['n'];scene+=f'\n[node name="{tier}_{n}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("g{tier}{n}")\nmaterial_override = ExtResource("m{k["finish"]}")\ncast_shadow = 0\nsorting_use_aabb_center = true\nvisibility_range_begin = {0. if tier=="Near"else 1.85}\nvisibility_range_end = {1.85 if tier=="Near"else 9.0}\n'
(D/'F-GLASS_PILE-002.tscn').write_text(scene);(P/'proof/material-spec.json').write_text(json.dumps({'source':'Original vessel profiles, curved body/edge surface UV and hand-authored contact rubs. No photographs or real-brand scans used.','.authored_display_tints':materials,'scope':'Transparent game coverage with physical geometry and dielectric BRDF, NOT volumetric real-time glass or physically exact caustics. Four reusable materials share only two input maps. No opaque alpha-card geometry.','shared_map_channels':{'Comber_Control':'R linear surface roughness; G wear; B true mesh-rim UV-band; alpha not needed','Comber_MicroNormalGL':'OpenGL tangent-space (+Y), generated only from authored contact abrasions.'},'roughness_range':[float(rough.min()),float(rough.max())],'native_visibility_m':[0,1.85,9.0],'draws_at_distance':5},indent=2)+'\n')
