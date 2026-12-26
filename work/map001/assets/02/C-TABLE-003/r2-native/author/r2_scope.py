"""Source export comparison: retain actual position/normal/UV values for each OBJ corner, not line numbers."""
from pathlib import Path
import json,sys,hashlib
def signed(p):
 V=[[],[],[]];groups={};name=None
 for row in p.read_text().splitlines():
  bits=row.split()
  if not bits:continue
  if bits[:2]==['#','component']:name=bits[2];groups[name]=hashlib.sha256()
  elif bits[0] in ['v','vt','vn']:V[['v','vt','vn'].index(bits[0])].append(' '.join(bits[1:]))
  elif bits[0]=='f':
   assert name and len(bits)==4
   for w in bits[1:]:
    ix=list(map(int,w.split('/')));assert len(ix)==3
    groups[name].update((';'.join(V[i][j-1]for i,j in enumerate(ix))+'\n').encode())
 return {k:h.hexdigest()for k,h in groups.items()}
r1,r2=map(Path,sys.argv[1:3]);out={}
for tier in ['Near','Far']:
 sets=[{},{}]
 for i,root in enumerate([r1,r2]):
  for role in ['wood','fitting']:
   sets[i].update(signed(root/'production/Map001/Props/C-TABLE-003/meshes'/f'SM_Sella_{role}_{tier}.obj'))
 x,y=sets;assert set(x)==set(y)and len(x)==41
 diff=[k for k in x if x[k]!=y[k]];assert len(diff)==4 and all(k.startswith('taper_stile_')for k in diff)
 out[tier]={'all_R1_corner_data':x,'all_R2_corner_data':y,'changed_only':diff,'unchanged_components':len(x)-len(diff)}
(r2/'proof/change-scope.json').write_text(json.dumps({'scope':'actual native OBJ positions, normals and UV per face-corner, values not reindexed references','tiers':out},indent=2)+'\n')
print([(k,v['changed_only'])for k,v in out.items()])
