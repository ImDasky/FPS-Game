from field import *
import json
j={'front_return':[-12,2,14],'left_return':[-12,2,14],
'underside':[[x,0,-33]for x in[-12,2,14]]+[[-33,0,z]for z in[-12,2,14]],
'top':[[x,0,z]for x,z in[(-15,-16),(2,-15),(17,-13),(-13,5),(2,6),(12,6),(-13,18)]],
'supports':[[-.012,0,-.012],[.009,0,-.016],[-.015,0,.008]]}
(P/'proof/probe-stations.json').write_text(json.dumps(j,indent=2)+'\n')
