shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley, specular_schlick_ggx;
// This transparent detail sits on another transparent surface. It must NOT
// sample the opaque screen (doing so would erase the wet film underneath).
uniform float visibility_weight : hint_range(0.0,1.0) = 0.0;
void fragment(){
 vec3 n=normalize(NORMAL),v=normalize(VIEW);
 float c=clamp(dot(n,v),0.0,1.0);
 float f=0.02037+0.97963*pow(1.0-c,5.0);
 ALBEDO=vec3(0.001,0.0015,0.0018);METALLIC=0.0;ROUGHNESS=0.12;SPECULAR=0.39;
 ALPHA=clamp(visibility_weight*COLOR.a*(0.09+0.40*f),0.0,1.0);
}
