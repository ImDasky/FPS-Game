"""Add close-only, bounded sampled-background refraction to the legacy portable tinted Far material. Original R3 near color transmission is an authored visual approximation, not spectrally measured optics."""
from pathlib import Path
import re
P=Path(__file__).resolve().parents[1];D=P/'production';M=D/'materials'
sh=(M/'Comber_TumbledGlass.gdshader').read_text().replace('render_mode blend_mix, depth_prepass_alpha, cull_back','render_mode blend_mix, depth_draw_never, cull_back').replace('void fragment(){','''uniform sampler2D opaque_background : hint_screen_texture, repeat_disable, filter_linear;
uniform vec3 absorption_per_m;
uniform float shell_mm : hint_range(1.0,6.0);
void fragment(){''')
old='ALPHA=clamp(extinction+edge*(0.11+extinction*0.35)+fr*0.61+response.g*0.11,0.065,0.88);'
new='''float far_alpha=clamp(extinction+edge*(0.11+extinction*0.35)+fr*0.61+response.g*0.11,0.065,0.88);
 // The 1.85m tier boundary returns exactly to the existing far coverage, avoiding a hard optical color swap.
 float near_weight=1.0-smoothstep(1.10,1.85,length(VERTEX));
 vec3 view_ray=-normalize(VIEW);
 vec3 rt=refract(view_ray,normalize(NORMAL),1.0/1.51);
 float travel=0.001*shell_mm*(1.0+0.76*edge)/max(0.48,abs(dot(normalize(NORMAL),rt)));
 vec4 from_clip=PROJECTION_MATRIX*vec4(VERTEX,1.0);
 vec4 into_clip=PROJECTION_MATRIX*vec4(VERTEX+rt*travel,1.0);
 vec2 coord_delta=(into_clip.xy/max(0.001,into_clip.w)-from_clip.xy/max(0.001,from_clip.w))*vec2(0.5,-0.5);
 vec2 limited=clamp(coord_delta,-vec2(0.012),vec2(0.012))*(1.0-0.54*response.g);
 vec3 backdrop=textureLod(opaque_background,clamp(SCREEN_UV+limited,vec2(0.002),vec2(0.998)),0.0).rgb;
 vec3 attenuation=exp(-absorption_per_m*travel);
 vec3 broad=mix(tint_face.rgb,tint_edge.rgb,edge*0.81+0.13*(1.0-nv));
 ALBEDO=mix(broad,broad*(0.014+0.20*response.g),near_weight);
 EMISSION=backdrop*attenuation*(1.0-fr*0.82)*near_weight;
 ALPHA=mix(far_alpha,0.985,near_weight);'''
assert old in sh;sh=sh.replace(old,new);(M/'Comber_CloseOptical.gdshader').write_text(sh)
opt={'Amber':(3.25,[43,170,430]),'Seafoam':(2.85,[162,32,79]),'Olive':(2.2,[124,65,265]),'Flint':(1.92,[24,8,16])}
p=D/'F-GLASS_PILE-002.tscn';q=p.read_text().replace('load_steps=15','load_steps=19').replace('Original portable tinted-alpha BRDF approximation: no SSR/refraction samples and no simulated volumetric transmission in game.','Near: one bounded opaque-screen refraction sample + path tint, blended to the far non-screen material before the 1.85 m LOD. Transparent objects and off-screen scenes are not sampled; target pixels not verified.')
for k,(th,a) in opt.items():
 src=(M/(k+'.tres')).read_text().replace('path="Comber_TumbledGlass.gdshader"','path="Comber_CloseOptical.gdshader"').replace('_realtime_tinted_glass','_near_opaque_screen_optical');src+=f'shader_parameter/shell_mm = {th}\nshader_parameter/absorption_per_m = Vector3({a[0]}, {a[1]}, {a[2]})\n';(M/(k+'_Close.tres')).write_text(src)
 old=f'[ext_resource type="Material" path="materials/{k}.tres" id="m{k}"]';q=q.replace(old,old+f'\n[ext_resource type="Material" path="materials/{k}_Close.tres" id="m{k}_Close"]')
for part in q.split('[node')[1:]:
 if part.startswith(' name="Near_'):
  dest=re.sub(r'material_override = ExtResource\("m([A-Za-z]+)"\)',r'material_override = ExtResource("m\1_Close")',part);q=q.replace(part,dest)
p.write_text(q)
