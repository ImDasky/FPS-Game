shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "powder_profile.gdshaderinc"
// Low-cost UV0 path for published unwrapped atlas geometry with correct authored Mikk basis.
uniform sampler2D field_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D field_roughness : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D field_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 metres_per_uv=vec2(0.064,0.064);
uniform vec2 origin_offset_m=vec2(0.0);
uniform float relief_scale : hint_range(0.0,1.5,0.01)=1.0;
uniform float roughness_offset : hint_range(-0.03,0.03,0.001)=0.0;
void fragment(){
    vec2 uv=(UV*metres_per_uv+origin_offset_m)/POWDER_TILE_M;
    ALBEDO=texture(field_color,uv).rgb;
    ROUGHNESS=clamp(texture(field_roughness,uv).r+roughness_offset,0.0,1.0);
    NORMAL_MAP=texture(field_normal,uv).rgb; NORMAL_MAP_DEPTH=0.125*relief_scale;
    METALLIC=0.0;SPECULAR=0.48;
}
