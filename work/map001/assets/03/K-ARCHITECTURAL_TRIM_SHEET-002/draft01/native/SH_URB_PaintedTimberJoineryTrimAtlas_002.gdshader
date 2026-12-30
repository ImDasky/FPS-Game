// Actual source-registered short joinery atlas, four grain-aligned board crops.
// Exact actual physical R3 coating subset mesh only; source raw micro normal, not source height displacement.
// Stock native mipmaps/limit ignored by Godot 4.8 in prior atlas, so use explicit nonanisotropic LOD guard.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D atlas_color : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D atlas_normal : hint_normal, filter_linear_mipmap, repeat_disable;
uniform sampler2D atlas_orm : hint_default_white, filter_linear_mipmap, repeat_disable;
uniform float max_guarded_lod : hint_range(0.0,4.0) = 4.0;
void fragment(){
    vec2 px=dFdx(UV)*512.0;
    vec2 py=dFdy(UV)*512.0;
    float lod=clamp(log2(max(max(length(px),length(py)),0.000001)),0.0,clamp(max_guarded_lod,0.0,4.0));
    vec3 orm=textureLod(atlas_orm,UV,lod).rgb;
    ALBEDO=textureLod(atlas_color,UV,lod).rgb;
    NORMAL_MAP=textureLod(atlas_normal,UV,lod).rgb;
    NORMAL_MAP_DEPTH=1.0;
    ROUGHNESS=orm.g;
    AO=orm.r;
    AO_LIGHT_AFFECT=0.0;
    METALLIC=0.0;
    SPECULAR=0.5;
}
