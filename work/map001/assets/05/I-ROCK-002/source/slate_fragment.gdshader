shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform sampler2D slate_micro : repeat_enable, filter_linear_mipmap;
varying vec3 stone_pos;
varying vec4 lithology;
void vertex(){stone_pos=VERTEX;lithology=COLOR;}
void fragment(){
    // The authored packed periodic photo-free skin is measured in metres, not
    // a fake broad random-colour overlay. All terraces exist in clay as meshes.
    vec3 skin=texture(slate_micro,UV*7.0).rgb;
    float face=lithology.r, oxide=lithology.g;
    vec3 fresh=mix(vec3(.068,.079,.079),vec3(.185,.194,.180),face);
    fresh=mix(fresh,vec3(.157,.111,.074),oxide*skin.b*.84);
    ALBEDO=fresh*(.62+.67*skin.b-.13*lithology.b);
    ROUGHNESS=clamp(.79+(.33*(skin.g-.5))-.07*lithology.b,.57,.98);
    METALLIC=0.0;
    SPECULAR=.33;
    float height=(skin.r-.52)*.00048;
    vec3 qx=dFdx(VERTEX),qy=dFdy(VERTEX);
    vec3 tx=cross(qy,NORMAL),ty=cross(NORMAL,qx);
    float det=dot(qx,tx);
    if(abs(det)>1.e-16) NORMAL=normalize(abs(det)*NORMAL-sign(det)*(dFdx(height)*tx+dFdy(height)*ty));
}
