// Godot 4.8 GL Compatibility opaque vertical substrate material. Reuses proven Hartward receiver-domain approach for actual pale runoff, not dependent on held Hartward resources. Downward runoff retains registered source gravity direction. Thin residue changes albedo/roughness only. No wet surface physics or receiver normal/depth.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D base_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_roughness : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_ao : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D runoff_color : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D runoff_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 base_roughness_weights = vec4(0.0,1.0,0.0,0.0);
uniform vec4 base_ao_weights = vec4(1.0,0.0,0.0,0.0);
uniform vec2 receiver_period_m = vec2(2.1023159,2.1023159);
uniform vec2 stamp_center_uv = vec2(0.38,0.30);
uniform vec2 stamp_extent_m = vec2(0.381865974,0.244312102);
uniform float stamp_strength : hint_range(0.0,1.0) = 1.0;
uniform float receiver_specular : hint_range(0.0,1.0) = 0.45;
void fragment() {
    vec2 metric = (UV - stamp_center_uv) * receiver_period_m;
    vec2 decal_uv=metric/stamp_extent_m + vec2(0.5);
    vec4 d=texture(runoff_color,decal_uv);
    float domain=step(0.0,decal_uv.x)*step(decal_uv.x,1.0)*step(0.0,decal_uv.y)*step(decal_uv.y,1.0);
    float a=d.a*domain*stamp_strength;
    ALBEDO=mix(texture(base_color,UV).rgb,d.rgb,a);
    ROUGHNESS=mix(dot(texture(base_roughness,UV),base_roughness_weights),texture(runoff_orm,decal_uv).g,a);
    AO=dot(texture(base_ao,UV),base_ao_weights);
    AO_LIGHT_AFFECT=0.0;
    NORMAL_MAP=texture(base_normal,UV).rgb;
    NORMAL_MAP_DEPTH=1.0;
    METALLIC=0.0;
    SPECULAR=receiver_specular;
}
