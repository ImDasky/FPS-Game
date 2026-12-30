// Shared original photo strip atlas with measured aligned pixel gutters.
// Stock Godot 4.8 actual importer retains all 9 lower mip levels despite mipmaps/limit=4.
// Explicit fragment sample LOD bounded to 0..4 protects non-anisotropic bilinear/trilinear
// source band footprint on this exact atlas. Actual rendered GPU guard behavior unverified.
// Do not use as distant LOD until a proper far material/atlas strategy has visual validation.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D atlas_color : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D atlas_normal : hint_normal, filter_linear_mipmap, repeat_disable;
uniform sampler2D atlas_orm : hint_default_white, filter_linear_mipmap, repeat_disable;
uniform float guarded_max_lod : hint_range(0.0,4.0) = 4.0;
void fragment(){
    vec2 actual_texel_dx=dFdx(UV)*512.0;
    vec2 actual_texel_dy=dFdy(UV)*512.0;
    float footprint=max(length(actual_texel_dx),length(actual_texel_dy));
    float lod=clamp(log2(max(footprint,0.000001)),0.0,clamp(guarded_max_lod,0.0,4.0));
    vec3 orm=textureLod(atlas_orm,UV,lod).rgb;
    ALBEDO=textureLod(atlas_color,UV,lod).rgb;
    NORMAL_MAP=textureLod(atlas_normal,UV,lod).rgb;
    NORMAL_MAP_DEPTH=1.0;
    ROUGHNESS=orm.g;
    AO=orm.r;
    AO_LIGHT_AFFECT=0.0;
    METALLIC=0.0;
    SPECULAR=0.45;
}
