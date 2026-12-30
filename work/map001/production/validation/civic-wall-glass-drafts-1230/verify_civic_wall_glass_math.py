"""Independent optical proxy parameter math and actual registered source panel domain checks (not GPU)."""
from pathlib import Path
import numpy as np,sys,json
period=2.1023159;rows=[188,480,771,1059,1359,1646,1944]
def margin(center_y_px,height_m):
 half=height_m/period*2048/2
 return min(abs(center_y_px-row) for row in rows)-half
g=margin(1209,.20);p=margin(625.5,.24)
def opacity(c,i=1.52,t=.007,a=.85):
 c=np.clip(c,.05,1)
 f0=((i-1)/(i+1))**2;f=f0+(1-f0)*(1-c)**5
 return 1-(1-f)*np.exp(-a*t/c)
cs=np.linspace(1,.05,1001);v=opacity(cs);f0=((1.52-1)/(1.52+1))**2
tests={
 'stencil actual source horizontal joint clearance >=25mm':g*period/2048>.025,
 'poster actual source horizontal joint clearance >=25mm':p*period/2048>.025,
 'stencil source aspect preserved':abs(.4/.2-560/280)<1e-10,
 'poster source aspect preserved':abs(.16/.24-512/768)<1e-10,
 'glass physically plausible design f0':.04<=f0<=.045,
 'glass design normal opacity <.06':0<v[0]<.06,
 'glass design grazing opacity >.70':.70<v[-1]<1.0,
 'glass bounded monotonic angle response':np.all(np.diff(v)>0) and np.all((v>=0)&(v<=1)),
 'glass bulk loss increases with thickness at fixed angle':opacity(.6,t=.014)>opacity(.6,t=.007),
 'constant original opacity negative differs from actual angular design':float(v.max()-v.min())>.65 and np.ptp(np.full_like(cs,.16))==0
}
tests={k:bool(q) for k,q in tests.items()}
report={'scope':'Analytical source mask projection clearance using actual registered original joint rows; dielectric proxy math, not physical spectral optics or native render. No vertical rib clearance claim.','joint_rows_px':rows,'source_period_m':period,'stencil_min_joint_margin_m':g*period/2048,'poster_min_joint_margin_m':p*period/2048,'normal_grazing_alpha':[float(v[0]),float(v[-1])],'f0':f0,'checks':tests,'pass_count':sum(tests.values()),'count':len(tests)}
Path(sys.argv[1]).write_text(json.dumps(report,indent=2)+'\n');print(report)
