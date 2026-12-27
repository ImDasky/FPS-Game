shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
uniform sampler2D captured_pigment : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D captured_dry_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D captured_roughness : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D captured_occlusion : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rain_retention : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D scanned_and_liquid_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float after_rain : hint_range(0.,1.,.01) = 1.0;
uniform bool horizontal_displaced_witness = false;
// UV requires the 2.5m registered asphalt chart. Canonical witness +X is U; +Z is down the source image.
// Optional physical witness projection replaces, rather than double-applies, the measured full optical normal.
varying vec3 axis_x_view; varying vec3 axis_y_view; varying vec3 axis_z_view;
void vertex(){
 axis_x_view=normalize(MODELVIEW_NORMAL_MATRIX*vec3(1.,0.,0.));
 axis_y_view=normalize(MODELVIEW_NORMAL_MATRIX*vec3(0.,1.,0.));
 axis_z_view=normalize(MODELVIEW_NORMAL_MATRIX*vec3(0.,0.,1.));
}
float to_linear(float q) {return q<=.04045?q/12.92:pow((q+.055)/1.055,2.4);}
float to_display(float q){return q<=.0031308?q*12.92:1.055*pow(q,1./2.4)-.055;}
void fragment(){
 vec3 a=texture(captured_pigment,UV).rgb; vec3 rr=texture(rain_retention,UV).rgb;
 float wet=rr.g*after_rain;float pool=rr.r*after_rain;float dryr=texture(captured_roughness,UV).r;
 vec3 al=OUTPUT_IS_SRGB?vec3(to_linear(a.r),to_linear(a.g),to_linear(a.b)):a;
 vec3 wetal=al*max(.40,1.-.29*wet-.15*pool);
 ALBEDO=OUTPUT_IS_SRGB?vec3(to_display(wetal.r),to_display(wetal.g),to_display(wetal.b)):wetal;
 ROUGHNESS=mix(dryr*(1.-.20*wet),.085+.045*dryr,pool);
 METALLIC=0.; SPECULAR=mix(.50,.3565,pool); // dielectric water F0 ~ .020, not metallic puddles
 AO=mix(texture(captured_occlusion,UV).r,1.,.65*pool);
 vec3 q=mix(texture(captured_dry_normal,UV).rgb,texture(scanned_and_liquid_normal,UV).rgb,after_rain)*2.-1.;
 // BC5 or RG-only hint_normal may omit Z; reconstruct a nonnegative tangent Z explicitly.
 q.xy=mix(q.xy,vec2(0.),smoothstep(.92,1.,pool));
 q.z=sqrt(max(.00001,1.-min(.99999,dot(q.xy,q.xy))));q=normalize(q);
 if(horizontal_displaced_witness){NORMAL=normalize(axis_x_view*q.x+axis_y_view*q.z-axis_z_view*q.y);}
 else{NORMAL_MAP=q*.5+.5; NORMAL_MAP_DEPTH=1.;}
}
