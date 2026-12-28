shader_type sky;
// Relative CIE overcast angular luminance. Real sampled sky lobes, no fictional sunlight or weather texture.
// Shader values are linear radiance; zenith:raw horizon luminance approximately 3:1.
uniform vec3 zenith_rgb=vec3(0.393,0.409,0.455);
uniform vec3 horizon_rgb=vec3(0.411,0.410,0.421);
uniform vec3 ground_exitant_rgb=vec3(0.059,0.054,0.048);
uniform float ground_transition:hint_range(0.01,0.3)=0.08;
void sky(){
 float elevation=clamp(EYEDIR.y,0.0,1.0);
 vec3 linear_horizon=mix(horizon_rgb,zenith_rgb,elevation)*(1.0+2.0*elevation)/3.0;
 vec3 l=linear_horizon;
 if(EYEDIR.y<0.0){
  l=mix(ground_exitant_rgb,horizon_rgb/3.0,smoothstep(-ground_transition,0.,EYEDIR.y));
 }
 COLOR=l;
}
