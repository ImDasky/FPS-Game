// Godot GL Compatibility-friendly opaque existing receiver material. A local deposited dirt film changes ALBEDO and ROUGHNESS only, never mesh/normal/AO. Assign to an intended static receiver; do not apply both this shader and the native Decal node.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D base_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_roughness : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_ao : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D dirt_color : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D dirt_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 base_roughness_weights = vec4(0.0,1.0,0.0,0.0);
uniform vec4 base_ao_weights = vec4(1.0,0.0,0.0,0.0);
uniform vec2 receiver_period_m = vec2(2.26,2.26);
uniform vec2 stamp_center_uv = vec2(0.342,0.342);
uniform vec2 stamp_extent_m = vec2(0.1765625,0.1898046875);
uniform float stamp_angle_rad = 0.0;
uniform float stamp_strength : hint_range(0.0, 1.0) = 0.8;
uniform float receiver_specular : hint_range(0.0,1.0) = 0.4;
void fragment() {
    vec2 metric = (UV - stamp_center_uv) * receiver_period_m;
    float sn=sin(stamp_angle_rad); float cs=cos(stamp_angle_rad);
    vec2 rotated=vec2(cs*metric.x+sn*metric.y,-sn*metric.x+cs*metric.y);
    vec2 decal_uv=rotated/stamp_extent_m + vec2(0.5);
    vec4 d=texture(dirt_color,decal_uv);
    float domain=step(0.0,decal_uv.x)*step(decal_uv.x,1.0)*step(0.0,decal_uv.y)*step(decal_uv.y,1.0);
    float a=d.a*domain*stamp_strength;
    ALBEDO=mix(texture(base_color,UV).rgb,d.rgb,a);
    ROUGHNESS=mix(dot(texture(base_roughness,UV),base_roughness_weights),texture(dirt_orm,decal_uv).g,a);
    AO=dot(texture(base_ao,UV),base_ao_weights);
    AO_LIGHT_AFFECT=0.0;
    NORMAL_MAP=texture(base_normal,UV).rgb;
    NORMAL_MAP_DEPTH=1.0;
    METALLIC=0.0;
    SPECULAR=receiver_specular;
}
