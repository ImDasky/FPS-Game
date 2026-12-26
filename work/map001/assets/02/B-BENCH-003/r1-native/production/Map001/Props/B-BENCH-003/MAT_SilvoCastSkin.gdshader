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
