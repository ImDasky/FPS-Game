from field import *
import json
j={'seam':[],'outside':[],'supports':[]}
for t in [.29,.36,.42,.49,.56,.61]:
 h=.35+.012*np.sin(5*t)-.009*t;j['seam'].append(pos(t,0,h,False).tolist())
for t in [.12,.78,.89]:
 h=.35+.012*np.sin(5*t)-.009*t;j['outside'].append(pos(t,0,h,False).tolist())
for t in [.33,.49,.62]:
 for h in [.16,.53]:j['outside'].append(pos(t,0,h,False).tolist())
for s,t in[(.25,.25),(.75,.25),(.5,.7)]:j['supports'].append((pos(s,t,0)*.001).tolist())
j['chips']=[pos(s,t,1).tolist() for s,t in[(.163,.11),(.183,.12),(.194,.07),(.780,.08),(.793,.12),(.805,.07)]]
j['chip_controls']=[pos(s,t,1).tolist()for s,t in[(.33,.12),(.46,.16),(.63,.15),(.55,.31),(.1,.6),(.91,.7)]]
(P/'proof/probe-stations.json').write_text(json.dumps(j,indent=2)+'\n')
