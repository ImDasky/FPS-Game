shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
#include "profile.gdshaderinc"

// Dry, fully covering civic service-panel enamel, not a bare metal surface.
// Apply a nonmirrored metric UV chart or ordinary modeled tangent-space UVs:
// UV 0..1 = 0.384 m horizontally and vertically at default.
uniform vec4 binder_colour : source_color = vec4(0.335,0.390,0.355,1.0);
uniform float tiles_per_uv : hint_range(0.25,16.0,0.25) = 1.0;
uniform float relief_strength : hint_range(0.0,1.0,0.05)=1.0;
uniform float roughness_bias : hint_range(-0.05,0.05,0.005)=0.0;

void fragment() {
    vec2 p=UV*tiles_per_uv;
    // Filter to the measured-area finish before subpixel nap becomes screen-door shimmer.
    float metres_per_pixel=0.384*max(length(dFdx(p)),length(dFdy(p)));
    float close_read=1.0-smoothstep(0.00065,0.0025,metres_per_pixel);
    vec4 field=vec4(0.0,0.0,0.0,0.380);
    if (metres_per_pixel<0.0025) { field=film_profile(p); }
    const float SLOPE=0.000001/0.384;
    vec2 slope=field.yz*SLOPE*close_read*relief_strength;
    NORMAL_MAP=normalize(vec3(-slope,1.0))*0.5+0.5;
    // No baked ambient shadows in the colour; variation is limited to leveling at the laps.
    ALBEDO=binder_colour.rgb*(1.0+close_read*0.12*(0.38-field.w));
    ROUGHNESS=clamp(mix(0.380,field.w,close_read)+roughness_bias,0.05,0.95);
    METALLIC=0.0;
    SPECULAR=0.5;
}
