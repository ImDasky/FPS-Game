"""Generate independent receiver- and cap-probe locations from editable design coordinates. These are test data, not additional fake physics in the production prefab."""
from field import *
from build import tier,output
import json
q=tier(16,8,4,3,1,True);output(q,P/'proof','SM_URB_Wyndley_FarNoMortarControl.obj')
out={}
for role,points in [('under_mortar',[(.183,.36),(.23,.61),(.31,.50),(.38,.345),(.36,.31),(.47,.47),(.48,.31)]),('outside_mortar',[(.07,.13),(.37,.07),(.45,.94),(.635,.55),(.71,.72),(.83,.32),(.91,.73)]),('through_loss',[(.377,.544),(.366,.531),(.387,.568)]),('supports',[(.25,.25),(.75,.25),(.5,.75)])]:
 out[role]=[(pos(s,t,0 if role=='supports'else 1)*.001).tolist()for s,t in points]
(P/'proof/probe-stations.json').write_text(json.dumps(out,indent=2)+'\n');print('probe locations',sum(map(len,out.values())))
