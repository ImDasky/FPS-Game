"""Independent full-sphere diffuse irradiance integration of the exact stored lighting law, including the continuous lower horizon transition."""
from pathlib import Path
import json,numpy as np, math
r=Path(__file__).resolve().parents[1];j=json.loads((r/'source/overcast-model.json').read_text())
Y=np.array(j['upper']['zenith_radiance_rgb']);H=np.array(j['upper']['horizon_radiance_rgb']);G=np.array(j['lower']['physical_mean_ground_exitant_radiance_rgb']);width=j['lower']['horizon_blend_cos_elevation'];l=np.array([.2126,.7152,.0722])
x=(np.arange(65536)+.5)/65536.;upper=(H+(Y-H)*x[:,None])*(1+2*x[:,None])/3
t=np.clip((width-x)/width,0,1);t=t*t*(3-2*t)
lower=G+(H/3-G)*t[:,None]
Eh=2*np.pi*np.mean(upper*x[:,None],axis=0);Edown=2*np.pi*np.mean(lower*x[:,None],axis=0);Evert=2*np.mean((upper+lower)*np.sqrt(1-x[:,None]**2),axis=0)
u=Eh/np.pi;EisoV=2*np.mean((u+lower)*np.sqrt(1-x[:,None]**2),axis=0)
out={'model':'Full continuous exact authored sky; disjoint hemispheres and lower transition integrated numerically. Relative radiance units, not field lux or GPU.', 'integration_midpoints_per_hemisphere':len(x),'raw_radiance_zenith_to_horizon_luma':float((Y@l)/(H@l)*3),'horizontal_irradiance_rgb':Eh.tolist(),'opposing_ground_irradiance_rgb':Edown.tolist(),'true_vertical_irradiance_rgb':Evert.tolist(),'true_vertical_to_horizontal_luminance':float((Evert@l)/(Eh@l)),'upper_only_isotropic_equal_horizontal_rgb':u.tolist(),'isotropic_control_vertical_to_horizontal':float((EisoV@l)/(Eh@l)),'overcast_wall_irradiance_reduction_vs_equal_horizontal_control_pct':float(100*(1-(Evert@l)/(EisoV@l))),'horizon_continuity_at_zero_rgb':(H/3).tolist(),'neutral_lower_approx_for_separate_native_bound_check_only':float((2*np.mean((upper+G)*np.sqrt(1-x[:,None]**2),axis=0)@l)/(Eh@l))}
assert .985<Eh@l<1.02 and 2.94<out['raw_radiance_zenith_to_horizon_luma']<3.06
assert out['overcast_wall_irradiance_reduction_vs_equal_horizontal_control_pct']>14
(r/'evidence/exact-analytic-sky-integral.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
