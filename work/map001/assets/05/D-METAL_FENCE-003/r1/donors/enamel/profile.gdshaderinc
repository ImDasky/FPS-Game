// Original Map001 architectural enamel: rolling pressure, discrete nap transfers, collapsed bubbles.
// Coordinates: a single 384 mm repeat; height in micrometres, derivatives in micrometres per UV.
// A hash places discrete deposits; it does not stand in for a scanned texture or full-surface noise.
uint roll_seed(uvec2 p, uint seed) {
    uint n=p.x*374761393u+p.y*668265263u+seed;
    n=(n^(n>>13u))*1274126177u;
    return n^(n>>16u);
}
vec4 roll_nap(vec2 uv, vec2 count, vec2 offset, uint seed, float amp, float active_fraction) {
    vec2 p=uv*count+offset;
    vec2 anchor=floor(p-vec2(0.5));
    vec4 outv=vec4(0.0);
    for(int j=0;j<2;j++) {
        for(int i=0;i<2;i++) {
            vec2 cell=anchor+vec2(float(i),float(j));
            uvec2 repeated=uvec2(mod(cell,count));
            uint h=roll_seed(repeated,seed);
            vec3 rnd=vec3(float(h&1023u),float((h>>10u)&1023u),float((h>>20u)&1023u))/1023.0;
            if(rnd.z>active_fraction) { continue; }
            uint h2=roll_seed(repeated,seed+1917u);
            float s=float(h2&1023u)/1023.0;
            float slant=(float((h2>>10u)&1023u)/1023.0-0.5)*0.42;
            vec2 c=cell+vec2(0.16)+0.68*rnd.xy;
            vec2 q=p-c;
            vec2 radii=vec2(0.22+0.21*s,0.29+0.17*(1.0-s));
            float a=(q.x+slant*q.y)/radii.x;
            float b=q.y/radii.y;
            float w=max(0.0,1.0-a*a-b*b);
            float depth=amp*(0.50+0.68*s);
            float dh=-6.0*depth*w*w;
            outv += vec4(depth*w*w*w,dh*a*count.x/radii.x,dh*(b/radii.y+slant*a/radii.x)*count.y,w*w*w);
        }
    }
    return outv;
}
vec3 lap(vec2 uv,float center,float width,float phase,float level) {
    float tau=6.28318530718;
    float y=uv.y*tau+phase;
    float c=center+0.012*sin(y)+0.003*sin(3.0*y+0.7);
    float dc=tau*(0.012*cos(y)+0.009*cos(3.0*y+0.7));
    float x=fract(uv.x-c+0.5)-0.5;
    float a=x/width;
    float w=max(0.0,1.0-a*a);
    float g=w*w*w;
    float dx=-6.0*a*w*w/width;
    float pres=0.71+0.22*cos(y-0.6)+0.07*sin(2.0*y);
    float dp=tau*(-0.22*sin(y-0.6)+0.14*cos(2.0*y));
    return level*vec3(pres*g,pres*dx,dp*g-pres*dx*dc);
}
vec4 film_profile(vec2 uv_unwrapped) {
    vec2 uv=fract(uv_unwrapped);
    vec3 overlap=lap(uv,0.16,0.063,-0.4,1.0)+lap(uv,0.56,0.086,0.8,0.70)+lap(uv,0.91,0.052,2.4,0.42);
    vec4 coarse=roll_nap(uv,vec2(107.0,79.0),vec2(0.13,0.61),21703u,28.0,0.91);
    vec4 fine=roll_nap(uv,vec2(177.0,193.0),vec2(0.65,0.24),81079u,12.0,0.83);
    vec4 vents=roll_nap(uv,vec2(193.0,157.0),vec2(0.83,0.48),29989u,-23.0,0.065);
    vec4 f=coarse+fine+vents; 
    // Raised low film is rougher; the thin broad area re-wet by a successive pass levels more.
    float rough=clamp(0.377+0.072*coarse.w+0.046*fine.w+0.015*vents.w-0.054*overlap.x,0.285,0.52);
    return vec4(f.xyz+6.4*overlap,rough);
}
