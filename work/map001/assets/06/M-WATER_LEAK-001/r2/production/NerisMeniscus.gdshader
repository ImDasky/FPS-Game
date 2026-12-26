shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley, specular_schlick_ggx;
uniform sampler2D opaque_scene : hint_screen_texture, repeat_disable, filter_linear;
uniform sampler2D opaque_depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform float visibility_weight : hint_range(0.0,1.0) = 0.0;
uniform float radius_m : hint_range(0.001,0.006) = 0.0032;
uniform float bend_fraction : hint_range(0.0,1.0) = 0.43;
uniform float max_bend_px : hint_range(0.0,8.0) = 6.0;
varying float radial_scale;
void vertex() {
 radial_scale=0.5*(length(MODEL_MATRIX[0].xyz)+length(MODEL_MATRIX[2].xyz));
}
float opaque_eye_z(vec2 uv,mat4 inv_proj,bool compat) {
 float raw=texture(opaque_depth,uv).r;
 float ndc=compat ? 2.0*raw-1.0 : raw;
 vec4 h=inv_proj*vec4(uv*2.0-1.0,ndc,1.0);
 return h.z/(abs(h.w)>0.000001 ? h.w : 0.000001);
}
void fragment() {
 vec3 n=normalize(NORMAL),v=normalize(VIEW);
 vec2 ax=abs(vec2(PROJECTION_MATRIX[0][0],PROJECTION_MATRIX[1][1]));
 vec2 projected=ax*(0.5*radius_m*radial_scale/max(-VERTEX.z,0.015));
 vec2 scale=min(projected*bend_fraction,vec2(max_bend_px)/VIEWPORT_SIZE);
 vec2 margin=vec2(0.5)/VIEWPORT_SIZE;
 // Godot projects view-up towards decreasing screen Y. Undo it for the
 // outward normal before offsetting a background texel towards the drop.
 vec2 bend=-vec2(n.x,-n.y)*scale;
 vec2 try_uv=clamp(SCREEN_UV+bend,margin,vec2(1.0)-margin);
 float dz=VERTEX.z-opaque_eye_z(try_uv,INV_PROJECTION_MATRIX,OUTPUT_IS_SRGB);
 // Reject foregrounds and roll in over millimetres, not a metre.
 float safe=smoothstep(0.00025,0.0035,dz);
 vec3 behind=texture(opaque_scene,mix(SCREEN_UV,try_uv,safe)).rgb;
 float c=clamp(dot(n,v),0.0,1.0);
 float f=0.02037+0.97963*pow(1.0-c,5.0);
 // Already-lit transmitted scene color, no independent light source, white
 // pigment, emission color, backlight, or artificial glow in a black scene.
 ALBEDO=vec3(0.0);
 EMISSION=behind*vec3(0.997,0.999,1.0)*(1.0-f);
 METALLIC=0.0;ROUGHNESS=0.079;SPECULAR=0.32;
 ALPHA=clamp(visibility_weight*COLOR.a,0.0,1.0);
}
