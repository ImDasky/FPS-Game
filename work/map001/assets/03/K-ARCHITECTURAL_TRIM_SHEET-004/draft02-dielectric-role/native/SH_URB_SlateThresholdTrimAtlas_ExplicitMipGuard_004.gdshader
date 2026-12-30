// Exact photographic slate top finish shared atlas. Native mip guard numerically proven only.
// B zero from existing canonical stone-dielectric runtime ORM; do not bind raw licensed JPEG ARM B.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D atlas_color : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D atlas_normal : hint_normal, filter_linear_mipmap, repeat_disable;
uniform sampler2D atlas_orm : hint_default_white, filter_linear_mipmap, repeat_disable;
uniform float guarded_max_lod : hint_range(0.0,4.0)=4.0;
void fragment(){
    vec2 texel_dx=dFdx(UV)*512.0;
    vec2 texel_dy=dFdy(UV)*512.0;
    float footprint=max(length(texel_dx),length(texel_dy));
    float lod=clamp(log2(max(footprint,0.000001)),0.0,clamp(guarded_max_lod,0.0,4.0));
    vec3 orm=textureLod(atlas_orm,UV,lod).rgb;
    ALBEDO=textureLod(atlas_color,UV,lod).rgb;
    NORMAL_MAP=textureLod(atlas_normal,UV,lod).rgb;
    NORMAL_MAP_DEPTH=1.0;
    AO=orm.r;
    AO_LIGHT_AFFECT=0.0;
    ROUGHNESS=orm.g;
    METALLIC=orm.b;
    SPECULAR=0.45;
}
