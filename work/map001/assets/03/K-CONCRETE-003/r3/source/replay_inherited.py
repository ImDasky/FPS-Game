from pathlib import Path
import hashlib,runpy,json,sys
import numpy as np
r1=Path(sys.argv[1]).resolve();cpy=Path(sys.argv[2]).resolve();c=Path(sys.argv[3]).resolve();w=Path(sys.argv[4]).resolve();cpy.mkdir(parents=True,exist_ok=True)
script=r1/'source/author_serrin.py';m=json.loads((r1/'evidence/exact-runtime-handoff.json').read_text())['files'];assert hashlib.sha256(script.read_bytes()).hexdigest()==m['source/author_serrin.py']['sha256']
sys.argv=[str(script),str(c),str(w),str(cpy)]
a=runpy.run_path(str(script),run_name='__main__')
for name in ['BaseColor','ORM','NormalMicroGL','NormalFlatGL','Relief16']:
 rel='production/Serrin_'+name+'.png';assert hashlib.sha256((cpy/rel).read_bytes()).hexdigest()==m[rel]['sha256']
data={'mineral':a['platen'],'board':a['boardH'],'fins':a['fins'],'contact':a['wear'],'base':a['M']['base'],'slopeX':a['cx'],'slopeY':a['cy'],'rough':a['M']['rough'],'ao':a['M']['ao']}
np.savez(cpy/'registered-original-contributions.npz',**data)
(cpy/'original-byte-replay.json').write_text(json.dumps({'source_sha256':m['source/author_serrin.py']['sha256'],'replayed_original_fields':{n:m['production/Serrin_'+n+'.png'] for n in ['BaseColor','ORM','NormalMicroGL','NormalFlatGL','Relief16']},'basis':'Original R1 contributors rebuilt without modifying the base and five outputs byte-verified. Local numeric checkpoint only; not a new counted asset.'},indent=2)+'\n')

