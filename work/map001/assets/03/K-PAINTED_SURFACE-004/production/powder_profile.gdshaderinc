// Original material transfer / metric projection for the registered, factory-like A-DOOR_FRAME-002 field.
// All coordinates in meters. The actual fused-domain data are original existing textures, not a scan.
const float POWDER_TILE_M = 0.064;
vec3 powder_mix_weights(vec3 n,float exponent_value) {
    vec3 q=pow(abs(normalize(n)),vec3(clamp(exponent_value,2.0,8.0)));
    return q/max(dot(q,vec3(1.0)),1.0e-7);
}
vec3 powder_axis_sign(vec3 n) {
    return mix(vec3(-1.0),vec3(1.0),step(vec3(0.0),n));
}
// On each orientation T×B points out of the face. Signed chart rotates with the receiver.
vec2 powder_chart_x(vec3 p,vec3 s) {return vec2(-s.x*p.z,p.y)/POWDER_TILE_M;}
vec2 powder_chart_y(vec3 p,vec3 s) {return vec2(p.x,-s.y*p.z)/POWDER_TILE_M;}
vec2 powder_chart_z(vec3 p,vec3 s) {return vec2(s.z*p.x,p.y)/POWDER_TILE_M;}
vec2 powder_decoded_slope(vec3 sampled,float relief_scale) {
    vec2 xy=sampled.xy*2.0-1.0;
    float z=sqrt(max(0.0001,1.0-dot(xy,xy)));
    return xy/z*(0.125*clamp(relief_scale,0.0,1.5));
}
vec3 powder_relay_normal(vec3 n,vec3 s,vec3 w,vec2 sx,vec2 sy,vec2 sz) {
    n=normalize(n);
    vec3 g=w.x*vec3(0.0,sx.y,-s.x*sx.x)+w.y*vec3(sy.x,0.0,-s.y*sy.y)+w.z*vec3(s.z*sz.x,sz.y,0.0);
    return normalize(n+g-n*dot(g,n));
}

void powder_metric_fields(sampler2D fc,sampler2D fr,sampler2D fn,vec3 p,vec3 source_normal,float exponent_value,float relief_factor,float rs_bias,out vec3 out_color,out float out_roughness,out vec3 out_normal) {
    vec3 n=normalize(source_normal);vec3 s=powder_axis_sign(n);vec3 w=powder_mix_weights(n,exponent_value);
    vec2 ax=powder_chart_x(p,s);vec2 ay=powder_chart_y(p,s);vec2 az=powder_chart_z(p,s);
    out_color=w.x*texture(fc,ax).rgb+w.y*texture(fc,ay).rgb+w.z*texture(fc,az).rgb;
    out_roughness=clamp(dot(w,vec3(texture(fr,ax).r,texture(fr,ay).r,texture(fr,az).r))+rs_bias,0.0,1.0);
    out_normal=powder_relay_normal(n,s,w,powder_decoded_slope(texture(fn,ax).rgb,relief_factor),powder_decoded_slope(texture(fn,ay).rgb,relief_factor),powder_decoded_slope(texture(fn,az).rgb,relief_factor));
}
