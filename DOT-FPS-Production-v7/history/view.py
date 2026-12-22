"""Generate a portable, self-contained instrument from the 12 Cycles plates and scalar arrays."""
import json,base64,subprocess,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;L=P/'lab'
sys.path.insert(0,str(P.parent))
from history.bridge import hierarchy
def encode(raw):return base64.b64encode(raw).decode('ascii')
plates={}
for file in sorted((L/'plates').glob('*.png')):
    code=subprocess.check_output(['magick',str(file),'-quality','92','webp:-'])
    plates[file.stem]='data:image/webp;base64,'+encode(code)
assert len(plates)==12
fields={}
# Keep the viewer light. Downsample the inspector only. Numerical evidence stays at full resolution.
with np.load(L/'inputs'/'proof.npz') as v:
    for k in ['form','before','memory','repair','active','film','after','shift','cut','wear','off']:
        q=v[k][::-2,::2]
        scale=max(float(abs(q).max()),1.)
        buf=np.rint(np.clip(.5+q/42,0,1)*255 if k=='form' else q/scale*255).astype('u1')
        fields[k]=encode(buf.tobytes())
stages,cards,f=hierarchy()
content=(P/'template.html').read_text()
for k,v in [('PLATES',plates),('FIELDS',fields),('STAGES',stages),('CARDS',cards)]:
    content=content.replace('@@'+k+'@@',json.dumps(v,ensure_ascii=False).replace('</','<\\/'))
Path(sys.argv[1] if len(sys.argv)>1 else 'History-Lab-033.html').write_text(content,encoding='utf8')
