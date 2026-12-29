shader_type spatial;
render_mode unshaded, blend_mul, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform bool pavement=false;
uniform float strength : hint_range(0.0,1.0)=0.65;
uniform vec3 diffuse_transmittance=vec3(0.58,0.65,0.68);
uniform vec2 fade_m=vec2(10.0,24.0);
varying vec3 original_local_m;
varying flat vec3 pivot_world;
void vertex(){original_local_m=VERTEX;pivot_world=MODEL_MATRIX[3].xyz;}
float ribbon(float d,float w){return 1.0-smoothstep(.30,1.0,abs(d)/w);}
float base_damp(float z){
 float left=ribbon(z+.035,.142*(1.0+.07*sin(48.0*z)));
 float right=.63*ribbon(z-.095,.08);
 return max(left,right);
}
float wet_mask(vec3 q){
 float t=pavement?clamp(-q.x,0.0,0.75):max(0.0,q.y);
 if(pavement){
  float water_side=.036*sin(6.6*t)*smoothstep(0.0,.15,t);
  float spread=1.0+.23*sin(4.0*t)*smoothstep(0.0,.18,t);
  float main=base_damp((q.z-water_side)/spread)*(1.0-smoothstep(.27,.72,t));
  float fork=.37*ribbon(q.z-(.115+.052*sin(5.0*t)),.065)*(smoothstep(.07,.22,t))*(1.0-smoothstep(.30,.61,t));
  return max(main,fork);
 }
 float toe=base_damp(q.z)*(1.0-smoothstep(.032,.23,t));
 float a=.93*ribbon(q.z-(-.043+.014*sin(11.0*t)+.007*cos(30.0*t)),.021+.01*sin(12.0*t)*sin(12.0*t));
 a*=smoothstep(.04,.16,t)*(1.0-smoothstep(1.22,1.28,t))*(.75+.25*sin(7.0*t+.2)*sin(7.0*t+.2));
 float b=.58*ribbon(q.z-(.058+.010*sin(18.0*t)),.024+.009*sin(17.0*t+.6)*sin(17.0*t+.6));
 b*=smoothstep(.15,.33,t)*(1.0-smoothstep(1.19,1.28,t))*(.68+.32*sin(12.0*t)*sin(12.0*t));
 float c=.38*ribbon(q.z-(-.103+.024*sin(8.0*t)),.032);
 c*=smoothstep(.07,.29,t)*(1.0-smoothstep(.54,.88,t));
 return max(toe,max(a,max(b,c)));
}
void fragment(){
 float fade=1.0-smoothstep(fade_m.x,fade_m.y,distance(INV_VIEW_MATRIX[3].xyz,pivot_world));
 float a=wet_mask(original_local_m)*strength*fade;
 if(a<0.001){discard;}
 ALBEDO=mix(vec3(1.0),diffuse_transmittance,a);
 ALPHA=1.0;
}
