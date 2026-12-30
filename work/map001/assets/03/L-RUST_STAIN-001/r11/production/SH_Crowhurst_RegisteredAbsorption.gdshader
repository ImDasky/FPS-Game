// Actual source-authentic ochre narrow streak, reuses proven gravity-aligned bound receiver math for GL Compatibility. Thin optical rust-like discoloration, not a verified chemical process. Original physical geometry and receiver normal/AO remain intact. No wet dynamics or procedural surface noise.
// R1.1 thin chromatic absorption; all R1 actual source shape and channels retained.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D base_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_roughness : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_ao : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D stain_color : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D stain_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 base_roughness_weights = vec4(0.0,1.0,0.0,0.0);
uniform vec4 base_ao_weights = vec4(1.0,0.0,0.0,0.0);
uniform vec2 receiver_period_m = vec2(2.1023159,2.1023159);
uniform vec2 stamp_center_uv = vec2(0.32,0.278);
uniform vec2 stamp_extent_m = vec2(0.100599101,0.113943879);
uniform float stamp_strength : hint_range(0.0,1.0) = 1.0;
uniform vec3 measured_clean_reference_linear = vec3(0.257367802,0.225939808,0.185801365);
uniform float receiver_specular : hint_range(0.0,1.0) = 0.45;
void fragment() {
    vec2 metric = (UV - stamp_center_uv) * receiver_period_m;
    vec2 decal_uv=metric/stamp_extent_m + vec2(0.5);
    vec4 d=texture(stain_color,decal_uv);
    float domain=step(0.0,decal_uv.x)*step(decal_uv.x,1.0)*step(0.0,decal_uv.y)*step(decal_uv.y,1.0);
    float a=d.a*domain*stamp_strength;
    vec3 stock=texture(base_color,UV).rgb;
    vec3 measured_ratio=d.rgb/max(measured_clean_reference_linear,vec3(0.001));
    ALBEDO = stock * mix(vec3(1.0), measured_ratio, a);
    ROUGHNESS=mix(dot(texture(base_roughness,UV),base_roughness_weights),texture(stain_orm,decal_uv).g,a);
    AO=dot(texture(base_ao,UV),base_ao_weights);
    AO_LIGHT_AFFECT=0.0;
    NORMAL_MAP=texture(base_normal,UV).rgb;
    NORMAL_MAP_DEPTH=1.0;
    METALLIC=0.0;
    SPECULAR=receiver_specular;
}
