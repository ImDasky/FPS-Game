shader_type spatial;
render_mode cull_disabled, depth_prepass_alpha, diffuse_burley, specular_schlick_ggx;
#include "screen_profile.gdshaderinc"
// The ordinary unit UV of a 0.14 × 0.16 m panel corresponds to 100×100 pitches.
uniform vec2 metres_per_uv=vec2(0.14,0.16);
uniform vec4 coating : source_color=vec4(0.18,0.20,0.19,1.0);
uniform float finish_roughness : hint_range(0.39,0.59,0.01)=0.48;
void fragment() {
    vec2 m=UV*metres_per_uv;
    vec2 footprint=fwidth(m)/SCREEN_PITCH;
    vec2 slope=vec2(dot(VIEW,TANGENT),dot(VIEW,BINORMAL))/max(0.04,abs(dot(VIEW,NORMAL)));
    vec4 profile=screen_profile(m,footprint,slope);
    vec3 n=screen_normal(m,profile,footprint);
    ALBEDO=coating.rgb;
    ROUGHNESS=finish_roughness;
    METALLIC=0.0;
    SPECULAR=0.47;
    NORMAL_MAP=n*0.5+0.5;
    ALPHA=profile.w;
}
