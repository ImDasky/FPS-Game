shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform sampler2D cast_micro : repeat_enable, filter_linear_mipmap;
varying vec3 finish_mask;
void vertex() { finish_mask=COLOR.rgb; }
void fragment() {
    // Actual moulded ribs, gaps and exposed rim are meshes. A subordinate,
    // original 51.2-mm physically calibrated skin adds roughness and pore relief.
    vec3 skin=texture(cast_micro,UV*10.546875).rgb;
    float polish=finish_mask.r;
    float oxid=clamp(finish_mask.g*(.61+.87*skin.b),0.,.94);
    vec3 body=mix(vec3(.037,.049,.049),vec3(.131,.151,.150),polish);
    ALBEDO=mix(body,vec3(.104,.052,.029),oxid)*(.84+.28*finish_mask.b);
    ROUGHNESS=clamp(.757-.292*polish+.155*oxid+.33*(skin.g-.52),.38,.93);
    METALLIC=clamp(.86-.64*oxid,.24,.88);
    SPECULAR=.49;
    // Derivative bump stays in the material only, and automatically filters with
    // distance. No fake normal map is used for the slot / frame geometry.
    float h=(skin.r-.74117647)*.000170;
    vec3 qx=dFdx(VERTEX), qy=dFdy(VERTEX);
    vec3 tx=cross(qy,NORMAL), ty=cross(NORMAL,qx);
    float det=dot(qx,tx);
    if (abs(det)>1e-16) {
        vec3 gradient=sign(det)*(dFdx(h)*tx+dFdy(h)*ty);
        NORMAL=normalize(abs(det)*NORMAL-gradient);
    }
}
