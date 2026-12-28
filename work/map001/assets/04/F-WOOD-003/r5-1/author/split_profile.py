"""Verify whether the secondary upper strip is actually exposed in plan. Negative control: R5 old single tongue."""
from pathlib import Path
import numpy as np,sys,json
from scipy.signal import find_peaks
P=Path(__file__).resolve().parents[1]
# Load only computational helper definitions; do not run another asset's authoring.
source=(P/'author/end_sections.py').read_text(); defs=source[source.index('def load('):source.index('R={}')]
exec(defs,globals())
root3=Path(sys.argv[1]);root5=Path(sys.argv[2]);records={}
for t in ['Near','Far']:
 name=f'SM_Avenwood_{t}.obj'; base=load(root3/name);prev=load(root5/name);cur=load(P/'production/meshes'/name)
 base=base[base[:,:,0].max(1)>.075];prev=prev[prev[:,:,0].max(1)>.075];cur=cur[cur[:,:,0].max(1)>.075]
 z=np.arange(-.008737,.0054,.000075)
 vals=np.array([tip(cur,w)-tip(base,w) for w in z])*1e3; old=np.array([tip(prev,w)-tip(base,w)for w in z])*1e3
 def features(d):
  peaks,pr=find_peaks(d,prominence=.27,height=.26,distance=6)
  return [{'z_mm':round(float(z[ix])*1e3,3),'delta_past_original_mm':round(float(d[ix]),3),'prominence_mm':round(float(p),3)} for ix,p in zip(peaks,pr['prominences'])]
 f0,f1=features(old),features(vals);print(t,f0,f1)
 records[t]={'R5_single_crest':f0,'R5_1_paired_crests':f1,'increment_mm':.075,'source':'Actual contour planes through original/R5/R5.1 triangle surfaces. Upper shoulder only.'}
(P/'proof/paired-fiber-contour.json').write_text(json.dumps(records,indent=2)+'\n')
