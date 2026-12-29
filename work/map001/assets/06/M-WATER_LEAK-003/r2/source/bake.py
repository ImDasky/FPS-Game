from pathlib import Path
r=Path(__file__).resolve().parents[1];r1=r.parent/'r1';s=(r1/'production/calder_damp.gdshader').read_text()
a=s.index('float wet_width');b=s.index('void fragment')
s=s[:a]+'''float ribbon(float d,float w){return 1.0-smoothstep(.30,1.0,abs(d)/w);}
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
'''+s[b:]
(r/'production/calder_damp_r2.gdshader').write_text(s)
T=(r1/'production/PF_URB_CalderDampTrail_003.tscn').read_text().replace('path="CalderDamp.gd"','path="../../r1/production/CalderDamp.gd"').replace('path="calder_damp.gdshader"','path="calder_damp_r2.gdshader"').replace('path="Calder-wall.obj"','path="../../r1/production/Calder-wall.obj"').replace('path="Calder-paving.obj"','path="../../r1/production/Calder-paving.obj"').replace('name="CalderDampTrail003"','name="CalderDampTrail003R2"')
(r/'production/PF_URB_CalderDampTrail_003_R2.tscn').write_text(T)
s=(r1/'inspection/probe.gd').read_text().replace('PF_URB_CalderDampTrail_003.tscn','PF_URB_CalderDampTrail_003_R2.tscn')
(r/'inspection/probe.gd').write_text(s)
c=(r1/'source/cold.py').read_text().replace("shutil.copytree(r/'production',h/base/'production')","shutil.copytree(r.parent/'r1/production',h/base/'r1/production');shutil.copytree(r/'production',h/base/'r2/production')").replace("'res://'+base","'res://'+base+'/r2'")
(r/'source/cold.py').write_text(c)
