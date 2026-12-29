shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, cull_front, depth_draw_never, depth_test_disabled, blend_mix;

// Local daylight scatter; one transparent proxy with an opaque-depth cutoff. Normalized local XYZ,
// but integration bounds are true world metres even for non-uniform scaling. Perspective only.
uniform sampler2D scene_depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec3 knot_00;
uniform vec3 knot_01;
uniform vec3 knot_02;
uniform vec3 knot_10;
uniform vec3 knot_11;
uniform vec3 knot_12;
uniform vec3 knot_20;
uniform vec3 knot_21;
uniform vec3 knot_22;
uniform float extinction_per_m : hint_range(0.0, 0.12, 0.001) = 0.052;
uniform float maximum_opacity : hint_range(0.0, 0.32, 0.001) = 0.22;
uniform vec2 cull_distances_m = vec2(20.0, 32.0);
varying flat mat4 world_to_unit;
varying flat vec3 field_world_origin;

void vertex() {
    world_to_unit = inverse(MODEL_MATRIX);
    field_world_origin = MODEL_MATRIX[3].xyz;
}
float rho(vec3 q) {
    // Awake at the bed, then plain settled air, falling to zero before the top. Asymmetric lift
    // on the drainage side of the court; horizontal footprint tapers with zero derivative.
    vec2 h = q.xz*q.xz;
    vec2 taper = max(vec2(0.0), 1.0-h*h);
    float upper = q.y + 0.16*q.x - 0.12*q.z + 0.085 * (q.x+0.3*q.z)*(q.x+0.3*q.z);
    return taper.x*taper.x*taper.y*taper.y*smoothstep(-1.0,-0.73,q.y)
        * (1.0-smoothstep(-0.61,0.82,upper));
}
vec2 clip_slab(float p,float d) {
    if (abs(d) < 0.0000001) {
        if (abs(p)>1.0) { return vec2(1.0,-1.0); }
        return vec2(-100000.0,100000.0);
    }
    vec2 t=(vec2(-1.0,1.0)-p)/d;
    return vec2(min(t.x,t.y),max(t.x,t.y));
}
// Nine measured relative linear radiance samples, not nine opacity controls.
vec3 court_light(vec2 q) {
    vec2 u=clamp(q/0.85+vec2(1.0),vec2(0.0),vec2(2.0));
    vec3 a=u.x<1.0?mix(knot_00,knot_01,u.x):mix(knot_01,knot_02,u.x-1.0);
    vec3 b=u.x<1.0?mix(knot_10,knot_11,u.x):mix(knot_11,knot_12,u.x-1.0);
    vec3 c=u.x<1.0?mix(knot_20,knot_21,u.x):mix(knot_21,knot_22,u.x-1.0);
    return u.y<1.0?mix(a,b,u.y):mix(b,c,u.y-1.0);
}
vec3 linear_to_compat_srgb(vec3 v) {
    return mix(12.92*v,1.055*pow(max(v,vec3(0.0)),vec3(1.0/2.4))-0.055,step(vec3(0.0031308),v));
}

void fragment() {
    vec2 xy = SCREEN_UV*2.0-1.0;
    vec4 near_h = INV_PROJECTION_MATRIX*vec4(xy,1.0,1.0);
    vec3 ray = normalize((INV_VIEW_MATRIX*vec4(near_h.xyz/near_h.w,0.0)).xyz);
    vec3 eye = INV_VIEW_MATRIX[3].xyz;
    vec3 o = (world_to_unit*vec4(eye,1.0)).xyz;
    vec3 v = (world_to_unit*vec4(ray,0.0)).xyz;
    vec2 xi=clip_slab(o.x,v.x), yi=clip_slab(o.y,v.y), zi=clip_slab(o.z,v.z);
    float lo=max(0.0,max(xi.x,max(yi.x,zi.x)));
    float hi=min(xi.y,min(yi.y,zi.y));
    float d=textureLod(scene_depth,SCREEN_UV,0.0).r;
    if (d>0.0000001) {
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
        float depth_ndc=2.0*d-1.0;
#else
        float depth_ndc=d;
#endif
        vec4 hit=INV_PROJECTION_MATRIX*vec4(xy,depth_ndc,1.0);
        hi=min(hi,length(hit.xyz/hit.w));
    }
    if(hi<=lo) { discard; }
    // Same eight density samples as R1. Transport their measured, spatially varying
    // incident radiance front-to-back before converting the resulting source colour.
    float step_width=(hi-lo)*0.25;
    float tr=1.0;
    vec3 inscatter=vec3(0.0);
    for(int i=0;i<4;i++){
        float mid=lo+(float(i)+0.5)*step_width;
        for(int side=0;side<2;side++){
            float t=mid+(side==0?-0.288675134595:0.288675134595)*step_width;
            vec3 q=o+t*v;
            float atten=exp(-extinction_per_m*rho(q)*0.5*step_width);
            inscatter+=tr*(1.0-atten)*court_light(q.xz);
            tr*=atten;
        }
    }
    float full=1.0-tr;
    float fade=1.0-smoothstep(cull_distances_m.x,cull_distances_m.y,distance(eye,field_world_origin));
    float alpha=min(maximum_opacity,full)*fade;
    if(alpha<0.00001){discard;}
    vec3 source_linear=inscatter/max(full,0.0000001);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
    ALBEDO=linear_to_compat_srgb(source_linear);
#else
    ALBEDO=source_linear;
#endif
    ALPHA=alpha;
}
