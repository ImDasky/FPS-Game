"""Compare actual native geometry buffers by actual node path, retaining unchanged source receiver/material/camera lock."""
from pathlib import Path
import json,sys
a,b=map(Path,sys.argv[1:]);x,y=[json.loads((d/'native-geometry-manifest.json').read_text()) for d in [a,b]]
assert x['cameras']==y['cameras'] and x['materials']==y['materials']
X={o['path']:o for o in x['objects']};Y={o['path']:o for o in y['objects']};assert X.keys()==Y.keys()
changed=[];same=[];buffers=0
for n,g in X.items():
 h=Y[n];assert g['world']==h['world'] and len(g['parts'])==len(h['parts'])
 ok=True
 for (k,m),(q,t) in zip(g['parts'],h['parts']):
  assert m==t
  for e in ['.xyz','.norm','.uv','.idx']:
   if (a/(k+e)).read_bytes()!=(b/(q+e)).read_bytes():ok=False
   else:buffers+=1
 if ok:same.append(n)
 else:changed.append(n)
assert set(changed)=={'Corner/Visual/Mortar','Corner/Visual/BrickNear'},changed
print(json.dumps(dict(scope='Actual visible native mesh geometry buffers by actual node paths and actual material/camera locks. Only localized BrickNear and Mortar actual selected visible bodies changed; Far verified separately native indexed geometry. No new fixture placements or source materials.',same_placements=same,changed_visible_placements=changed,actual_camera_count=len(x['cameras']),actual_material_instances=len(x['materials']),exact_buffer_comparisons=buffers),indent=2))
