shader_type spatial;
render_mode blend_mix, unshaded, cull_front, depth_draw_never, depth_test_disabled, fog_disabled, shadows_disabled;
uniform sampler2D opaque_depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec4 scatter_tint : source_color = vec4(.64,.675,.70,1.);
uniform float extinction_per_m : hint_range(0.0,0.020,0.0005)=0.0105;
uniform float max_alpha : hint_range(0.0,0.24,0.01)=0.19;
uniform float cull_begin_m=44.;
uniform float cull_end_m=60.;
uniform float enabled_density : hint_range(0.0,1.0,0.01)=1.;

varying flat vec3 eye_local;
varying flat vec3 irow_x;
varying flat vec3 irow_y;
varying flat vec3 irow_z;
void vertex() {
	// The 2m proxy cube is transformed into the field bounds by its native node.
	mat4 inv_model=inverse(MODEL_MATRIX);
	eye_local=(inv_model*vec4(CAMERA_POSITION_WORLD,1.)).xyz;
	irow_x=vec3(inv_model[0].x,inv_model[1].x,inv_model[2].x);
	irow_y=vec3(inv_model[0].y,inv_model[1].y,inv_model[2].y);
	irow_z=vec3(inv_model[0].z,inv_model[1].z,inv_model[2].z);
}
vec3 unproject(vec2 uv,float depth,mat4 ip) {
	// Godot 4.8 actual Compatibility depth is opposite-Z in OpenGL NDC [-1,1].
	#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 ndc=vec3(uv,depth)*2.0-1.0;
	#else
	vec3 ndc=vec3(uv*2.0-1.0,depth);
	#endif
	vec4 p=ip*vec4(ndc,1.);
	return p.xyz/p.w;
}
float prim(float u) {
	float u2=u*u;
	return u*(1.0+u2*(-2.0/3.0+0.2*u2));
}
void fragment() {
	// This local effect deliberately targets perspective player cameras, not orthographic editor cameras.
	if (PROJECTION_MATRIX[3][3] > .5 || enabled_density <= 0. || extinction_per_m <= 0.) { discard; }
	vec3 view_ray=normalize(unproject(SCREEN_UV,1.0,INV_PROJECTION_MATRIX));
	vec3 world_ray=normalize(mat3(INV_VIEW_MATRIX)*view_ray);
	vec3 v=vec3(dot(irow_x,world_ray),dot(irow_y,world_ray),dot(irow_z,world_ray));
	float A=dot(v,v);
	if(A<=0.00000001) { discard; }
	float mid=-dot(eye_local,v)/A;
	vec3 closest=eye_local+v*mid;
	float R2=1.-dot(closest,closest);
	if(R2<=0.) { discard; }
	float wid=sqrt(R2/A);
	float z=texture(opaque_depth,SCREEN_UV).x;
	float opaque_t=1800.;
	if(z>0.0000001) {
		vec3 p=unproject(SCREEN_UV,z,INV_PROJECTION_MATRIX);
		opaque_t=max(dot(p,view_ray),0.);
	}
	float t0=max(mid-wid,0.);
	float t1=min(mid+wid,opaque_t);
	if(t1<=t0) { discard; }
	float u0=clamp((t0-mid)/wid,-1.,1.);
	float u1=clamp((t1-mid)/wid,-1.,1.);
	// Integrate compact quadratic radial density: (1 - normalized_radius^2)^2.
	float optical_path=max(0.,R2*R2*wid*(prim(u1)-prim(u0)));
	float dist_m=length(CAMERA_POSITION_WORLD-NODE_POSITION_WORLD);
	float feather=1.-smoothstep(cull_begin_m,cull_end_m,dist_m);
	float density=clamp(extinction_per_m,0.,.020)*clamp(enabled_density,0.,1.);
	float alpha=min(1.-exp(-density*optical_path),clamp(max_alpha,0.,.24))*feather;
	if(alpha<.00002){discard;}
	ALBEDO=scatter_tint.rgb;
	ALPHA=alpha;
}
