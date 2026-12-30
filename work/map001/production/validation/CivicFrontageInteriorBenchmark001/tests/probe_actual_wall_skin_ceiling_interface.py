"""Supplementary truthful source probe. Original core gate remains failed.
Actual original partition top board skins occupy z0..13mm and z132..150mm,
not hollow core. Keep same frozen 2mm source contact threshold."""
from pathlib import Path
import json,sys,ast,numpy as np,hashlib
d,q=map(lambda p:Path(p).resolve(),sys.argv[1:]);j=json.loads((d/'native-geometry-manifest.json').read_text())
g=q/'tests/prove_actual_inner_source_contacts.py';m=ast.parse(g.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)and n.name in ['local','get','ray']],type_ignores=[]),str(g),'exec'))
ceil,_=get('InnerRoom/MerrinCeiling');rows=[]
for name,zoff,turn in [('InnerRearA',-4,False),('InnerRearB',-4,False),('InnerSideA',0,True),('InnerSideB',-2,True)]:
 t,_=get('InnerRoom/'+name)
 for u in [.2,.7,1.3,1.8]:
  for v in [.0065,.141]:
   x,z=(v,zoff-u)if turn else(u+(2 if name=='InnerRearB'else 0),zoff+v)
   top=ray(t,[x,3.15,z],[0,-1,0],.3);above=ray(ceil,[x,2.85,z],[0,1,0],.38);gap=(above[1]-top[1])*1000 if top is not None and above is not None else None
   rows.append({'partition':name,'actual_skin':'rear_0_13mm'if v<.02 else'front_132_150mm','local_core':[u,v],'actual_source_top_y':top[1]if top is not None else None,'actual_source_ceiling_y':above[1]if above is not None else None,'actual_source_skin_gap_mm':gap,'within_same_frozen_2mm_contact':bool(gap is not None and abs(gap)<=2.)})
out={'scope':'Read-only diagnostic checks of actual original partition skin geometry, not replacing previous failed source-core test or acceptance. Native original proxy spans hollow core; actual rear/top and front/top skins separately inspected under same frozen 2mm threshold. No exterior roof/foundation claim.','checks':len(rows),'actual_within_2mm':sum(v['within_same_frozen_2mm_contact']for v in rows),'samples':rows}
(q/'evidence/actual-source-wall-skin-contact-diagnostic.json').write_text(json.dumps(out,indent=2,default=lambda x:x.item())+'\n')
print('ACTUAL skin contact',out['actual_within_2mm'],out['checks']);print([p for p in rows if not p['within_same_frozen_2mm_contact']][:3])
