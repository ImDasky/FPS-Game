shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley, specular_schlick_ggx;
uniform vec4 tint_face : source_color;
uniform vec4 tint_edge : source_color;
uniform float extinction : hint_range(0.03,0.40);
uniform sampler2D surface_data : hint_default_white, repeat_disable, filter_linear_mipmap_anisotropic;
uniform sampler2D micro_normal : hint_normal, repeat_disable, filter_linear_mipmap_anisotropic;
uniform sampler2D opaque_background : hint_screen_texture, repeat_disable, filter_linear;
uniform vec3 absorption_per_m;
uniform vec3 measured_bulk_absorption_per_m;
uniform sampler2D escape_path_lut : hint_default_white, repeat_disable, filter_linear;
uniform sampler2D mesh_caliper : hint_default_white, repeat_disable, filter_linear_mipmap_anisotropic;
uniform float shell_mm : hint_range(1.0,6.0);
void fragment(){
 vec3 response=texture(surface_data,UV).rgb;
 float nv=clamp(dot(normalize(NORMAL),normalize(VIEW)),0.0,1.0);
 float fr=0.042+0.958*pow(1.0-nv,5.0);
 float edge=response.b;
 ALBEDO=mix(tint_face.rgb,tint_edge.rgb,edge*0.81+0.13*(1.0-nv));
 ROUGHNESS=clamp(response.r,0.055,0.49); METALLIC=0.0; SPECULAR=0.55;
 NORMAL_MAP=texture(micro_normal,UV).rgb; NORMAL_MAP_DEPTH=0.7;
 float far_alpha=clamp(extinction+edge*(0.11+extinction*0.35)+fr*0.61+response.g*0.11,0.065,0.88);
 // The 1.85m tier boundary returns exactly to the existing far coverage, avoiding a hard optical color swap.
 float near_weight=1.0-smoothstep(1.10,1.85,length(VERTEX));
 vec3 view_ray=-normalize(VIEW);
 vec3 rt=refract(view_ray,normalize(NORMAL),1.0/1.51);
 float measured_caliper=max(0.00065,texture(mesh_caliper,UV).r*0.008);
 float travel=measured_caliper*(1.0+0.76*edge)/max(0.48,abs(dot(normalize(NORMAL),rt)));
 vec4 from_clip=PROJECTION_MATRIX*vec4(VERTEX,1.0);
 vec4 into_clip=PROJECTION_MATRIX*vec4(VERTEX+rt*travel,1.0);
 vec2 coord_delta=(into_clip.xy/max(0.001,into_clip.w)-from_clip.xy/max(0.001,from_clip.w))*vec2(0.5,-0.5);
 vec2 limited=clamp(coord_delta,-vec2(0.012),vec2(0.012))*(1.0-0.54*response.g);
 vec3 backdrop=textureLod(opaque_background,clamp(SCREEN_UV+limited,vec2(0.002),vec2(0.998)),0.0).rgb;
 // One linear geometry-derived angular lookup, not a camerabaked tint. Refracted screen coordinates remain unchanged.
 vec3 optical_path_rgb=texture(escape_path_lut,UV).rgb;
 float inside_path_encoding=(nv<=0.51)
  ? mix(optical_path_rgb.r,optical_path_rgb.g,clamp((nv-0.14)/0.37,0.0,1.0))
  : mix(optical_path_rgb.g,optical_path_rgb.b,clamp((nv-0.51)/0.38,0.0,1.0));
 float absorption_travel=travel*exp2(-1.25+3.25*inside_path_encoding);
 // Preserve the R5 thin face exactly. At 10 mm and up use the measured extinction of the authored volume reference, not a uniform saturation shift.
 float bulk_fraction=smoothstep(0.004,0.010,absorption_travel);
 vec3 spectral_absorption=mix(absorption_per_m,measured_bulk_absorption_per_m,bulk_fraction);
 vec3 attenuation=exp(-spectral_absorption*absorption_travel);
 vec3 broad=mix(tint_face.rgb,tint_edge.rgb,edge*0.81+0.13*(1.0-nv));
 ALBEDO=mix(broad,broad*(0.014+0.20*response.g),near_weight);
 EMISSION=backdrop*attenuation*(1.0-fr*0.82)*near_weight;
 ALPHA=mix(far_alpha,0.985,near_weight);
}
