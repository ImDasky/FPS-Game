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
(P/'proof/probe-stations.json').write_text(json.dumps(j,indent=2)+'\n')
