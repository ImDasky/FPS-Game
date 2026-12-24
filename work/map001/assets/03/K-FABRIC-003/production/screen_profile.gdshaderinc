// Original plain-weave architectural screen. Distances for a 1.4 × 1.6 mm mesh;
// independently calibrated wire gauges 0.260 and 0.290 mm. u runs across warp.
const vec2 SCREEN_PITCH = vec2(0.0014,0.0016);
const vec2 SCREEN_GAUGE = vec2(0.00026,0.00029);
const float SCREEN_LIFT = 0.0001375;
const float SCREEN_PI = 3.14159265359;
// Exact periodic square-line coverage integral (box reconstruction, not a binary distant mask).
float ink_integral(float t,float width) {
    return floor(t)*width+clamp(fract(t)-(0.5-width*0.5),0.0,width);
}
float strand_coverage(float cell,float width,float footprint) {
    float d=max(0.0001,footprint);
    float exact=(ink_integral(cell+0.5*d,width)-ink_integral(cell-0.5*d,width))/d;
    // Begin fading at four pixels per pitch. No explicit stripe survives past the Nyquist cutoff.
    float c=clamp(mix(exact,width,smoothstep(0.24,0.48,d)),0.0,1.0);
    return c<0.00004?0.0:(c>0.99996?1.0:c);
}
// Result: warp-top contribution, signed warp cross-radius, signed weft cross-radius, combined coverage.
vec4 screen_profile(vec2 metres,vec2 footprint_cells,vec2 view_slope) {
    vec2 p=mod(metres/SCREEN_PITCH,vec2(2.0));
    // A round strand covers more of the mean-plane aperture when viewed obliquely.
    vec2 slope=clamp(view_slope,vec2(-12.0),vec2(12.0));
    vec2 widths=min(vec2(1.0),(SCREEN_GAUGE/SCREEN_PITCH)*sqrt(vec2(1.0)+slope*slope));
    // First-order mean-plane intersection with each interlaced centerline.
    float hw=SCREEN_LIFT*cos(SCREEN_PI*floor(p.x))*cos(SCREEN_PI*(p.y-0.5));
    float hf=-SCREEN_LIFT*cos(SCREEN_PI*floor(p.y))*cos(SCREEN_PI*(p.x-0.5));
    vec2 parallax=clamp(vec2(hw,hf)*slope/SCREEN_PITCH,vec2(-0.38),vec2(0.38));
    p=mod(p+parallax,vec2(2.0));
    vec2 cov=vec2(strand_coverage(p.x,widths.x,footprint_cells.x),strand_coverage(p.y,widths.y,footprint_cells.y));
    vec2 crossv=clamp((fract(p)-0.5)*2.0/widths,vec2(-1.0),vec2(1.0));
    float front_warp=step(hf,hw);
    float opacity=cov.x+cov.y-cov.x*cov.y;
    float warp=cov.x*(1.0-cov.y+cov.y*front_warp);
    return vec4(warp/max(0.00001,opacity),crossv,opacity);
}
vec3 screen_normal(vec2 metres,vec4 p,vec2 footprint_cells) {
    if(p.w<0.00004) { return vec3(0.0,0.0,1.0); }
    vec2 cell=mod(metres/SCREEN_PITCH,vec2(2.0));
    vec2 theta=SCREEN_PI*(cell-vec2(0.5));
    // Tilt of over-under strand centerlines follows the perpendicular wires, with opposite phase.
    float warp_phase=cos(SCREEN_PI*mod(floor(cell.x),2.0));
    float weft_phase=cos(SCREEN_PI*mod(floor(cell.y),2.0));
    float tilt_y=-warp_phase*SCREEN_LIFT*SCREEN_PI/SCREEN_PITCH.y*sin(theta.y);
    float tilt_x= weft_phase*SCREEN_LIFT*SCREEN_PI/SCREEN_PITCH.x*sin(theta.x);
    float z_w=sqrt(max(0.001,1.0-p.y*p.y));float z_f=sqrt(max(0.001,1.0-p.z*p.z));
    vec3 warp_n=normalize(vec3(p.y,-tilt_y*z_w,z_w));
    vec3 weft_n=normalize(vec3(-tilt_x*z_f,p.z,z_f));
    vec3 n=normalize(mix(weft_n,warp_n,p.x));
    float detail=1.0-smoothstep(0.16,0.48,max(footprint_cells.x,footprint_cells.y));
    return normalize(mix(vec3(0.0,0.0,1.0),n,detail));
}
