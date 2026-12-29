from field import *
import json
p={'raised_fracture':[pos(s,t,1).tolist()for s,t in[(.48,.38),(.22,.64),(.71,.64),(.22,.16)]],
'lowered_fracture':[pos(s,t,1).tolist()for s,t in[(.22,.38),(.71,.38),(.48,.64),(.48,.16)]],
'front_controls':[pos(s,0,h).tolist()for s,h in[(.24,.25),(.41,.35),(.58,.5),(.72,.38),(.65,.20),(.43,.64)]],
'supports':[(pos(s,t,0)*.001).tolist()for s,t in[(.25,.22),(.75,.22),(.5,.7)]]}
(P/'proof/probe-stations.json').write_text(json.dumps(p,indent=2)+'\n')
