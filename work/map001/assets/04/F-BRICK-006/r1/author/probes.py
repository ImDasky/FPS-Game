from field import *
import json
pins={'hole':[[0,y,z] for y in [5.1,7.8,10.4] for z in [-11,0,11]],'top_wall':[[x,7.8,z]for x in [-22,0,22]for z in [-9,0,9]],'side_wall':[[x,7.8,0]for x in [-22,0,22]],'supports':[(pos(s,z,0)*.001).tolist()for s,z in[(.25,-9.),(.75,-9.),(.5,9.)]]}
(P/'proof/probe-stations.json').write_text(json.dumps(pins,indent=2)+'\n')
