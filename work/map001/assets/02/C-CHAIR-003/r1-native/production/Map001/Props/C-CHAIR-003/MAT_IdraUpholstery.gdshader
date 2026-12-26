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
