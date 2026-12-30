// Actual source-authentic ochre narrow streak, reuses proven gravity-aligned bound receiver math for GL Compatibility. Thin optical rust-like discoloration, not a verified chemical process. Original physical geometry and receiver normal/AO remain intact. No wet dynamics or procedural surface noise.
// R1.2 use exact source measured constant linear attenuation, independent of source_color sample code for stain RGB.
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
uniform vec3 measured_absorption_ratio_linear = vec3(0.9875054016362337,0.8766463992533673,0.7151094999379238);
uniform float receiver_specular : hint_range(0.0,1.0) = 0.45;
vec3 decode_srgb(vec3 v){
    return mix(v/12.92,pow((v+0.055)/1.055,vec3(2.4)),step(vec3(0.04045),v));
}
vec3 encode_srgb(vec3 v){
    vec3 c=max(v,vec3(0.0));
    return mix(12.92*c,1.055*pow(c,vec3(1.0/2.4))-0.055,step(vec3(0.0031308),c));
}
void fragment() {
    vec2 metric = (UV - stamp_center_uv) * receiver_period_m;
    vec2 decal_uv=metric/stamp_extent_m + vec2(0.5);
    vec4 d=texture(stain_color,decal_uv);
    float domain=step(0.0,decal_uv.x)*step(decal_uv.x,1.0)*step(0.0,decal_uv.y)*step(decal_uv.y,1.0);
    float a=d.a*domain*stamp_strength;
    vec3 stock=texture(base_color,UV).rgb;
    // Exact actual donor RGB endpoint is constant; d.a is the original measured spatial mask.
    // Explicitly apply physically measured linear attenuation in the renderer's documented output domain.
    vec3 amount=mix(vec3(1.0),measured_absorption_ratio_linear,a);
    if (a<=0.0) {
        ALBEDO=stock;
    } else if (OUTPUT_IS_SRGB) {
        ALBEDO=encode_srgb(decode_srgb(stock)*amount);
    } else {
        ALBEDO=stock*amount;
    }
    ROUGHNESS=mix(dot(texture(base_roughness,UV),base_roughness_weights),texture(stain_orm,decal_uv).g,a);
    AO=dot(texture(base_ao,UV),base_ao_weights);
    AO_LIGHT_AFFECT=0.0;
    NORMAL_MAP=texture(base_normal,UV).rgb;
    NORMAL_MAP_DEPTH=1.0;
    METALLIC=0.0;
    SPECULAR=receiver_specular;
}
