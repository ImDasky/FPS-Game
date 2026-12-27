shader_type spatial;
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
 float y=mix(1.0/1024.0,1.0-1.0/1024.0,p.y);
 vec2 q=vec2(p.x,(float(role_row)+y)*.25);
 vec2 dx=dFdx(UV)*vec2(1.0,.25), dy=dFdy(UV)*vec2(1.0,.25);
 ALBEDO=textureGrad(base,q,dx,dy).rgb;
 ROUGHNESS=textureGrad(rgh,q,dx,dy).r;
 NORMAL_MAP=textureGrad(nrm,q,dx,dy).rgb; NORMAL_MAP_DEPTH=micro_strength; METALLIC=metal_fraction;
}
