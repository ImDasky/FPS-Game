// Only the measured original stain in one tile interior is changed; all physical geometry and UVs are inherited.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D color_scan : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_scan : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D arm_scan : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D corrected_color_crop : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D corrected_roughness_crop : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
const vec2 CROP_MIN = vec2(1664.0, 988.0) / 2048.0;
const vec2 CROP_SIZE = vec2(160.0,172.0) / 2048.0;
void fragment() {
    vec2 patch_uv = (UV - CROP_MIN) / CROP_SIZE;
    vec4 patch = texture(corrected_color_crop, patch_uv);
    // Actual zero-alpha border prevents seam interpolation; a strict crop domain prevents clamp leakage.
    float domain = step(0.0,patch_uv.x) * step(patch_uv.x,1.0) * step(0.0,patch_uv.y) * step(patch_uv.y,1.0);
    float author_mask = patch.a * domain;
    vec3 old_arm = texture(arm_scan, UV).rgb;
    ALBEDO = mix(texture(color_scan, UV).rgb, patch.rgb, author_mask);
    ROUGHNESS = mix(old_arm.g, texture(corrected_roughness_crop, patch_uv).r, author_mask);
    AO = old_arm.r;
    AO_LIGHT_AFFECT = 0.0;
    NORMAL_MAP = texture(normal_scan, UV).rgb;
    NORMAL_MAP_DEPTH = 1.0;
    METALLIC = 0.0;
    SPECULAR = 0.4;
}
