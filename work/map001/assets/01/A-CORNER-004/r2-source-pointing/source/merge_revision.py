"""Reconcile actual new contour mesh receipt with exact unchanged baseline source roles.
Retain original byte-exact distant tier for ranges over 12m; never alter baseline source archive."""
from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parents[1]/'native'
x=json.loads((p/'R1-source-dimensions-control.json').read_text());n=json.loads((p/'source-pointing.json').read_text())
for tier in ['Near','Far']:
 role=n['roles'][tier];assert hashlib.sha256((p/role['file']).read_bytes()).hexdigest()==role['sha256'];x['roles']['Brick'+tier]=role
original=json.loads((p/'R1-source-dimensions-control.json').read_text())['roles']['BrickFar'];c=original.copy();c['file']=c['file'].replace('Far_','Distant_');assert hashlib.sha256((p/c['file']).read_bytes()).hexdigest()==c['sha256'];x['roles']['BrickDistant']=c
x['revision']='R2 source-contour physical pointing; three brick display tiers at 4 and 12m; untouched structural, plaster, trim, texture inputs.'
(p/'source-dimensions.json').write_text(json.dumps(x,indent=2)+'\n')
