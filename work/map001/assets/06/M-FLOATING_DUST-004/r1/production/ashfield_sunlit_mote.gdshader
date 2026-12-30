shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
uniform vec3 lit_tone_linear=vec3(.70,.61,.47);
uniform float visibility_cap:hint_range(0.0,0.5)=0.34;
uniform float strength:hint_range(0.0,1.0)=1.0;
uniform float individual_opacity=0.65;
void vertex(){
 float sx=length(MODEL_MATRIX[0].xyz),sy=length(MODEL_MATRIX[1].xyz),sz=length(MODEL_MATRIX[2].xyz);
 MODELVIEW_MATRIX=VIEW_MATRIX*mat4(INV_VIEW_MATRIX[0]*sx,INV_VIEW_MATRIX[1]*sy,INV_VIEW_MATRIX[2]*sz,MODEL_MATRIX[3]);

}
void fragment(){
 float d=length(UV-vec2(.50)) * 2.0;
 float mask=(1.0-smoothstep(.23,1.0,d))*(.80-.20*smoothstep(.0,1.0,d));
 if(mask<.0001)discard;
 ALBEDO=lit_tone_linear;
 ALPHA=visibility_cap*strength*individual_opacity*mask;
}
