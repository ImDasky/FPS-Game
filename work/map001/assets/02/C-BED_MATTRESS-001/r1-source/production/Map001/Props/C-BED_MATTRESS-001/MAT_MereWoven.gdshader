shader_type spatial;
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
}
