"""Independent audit of photographed fill/untouched strata, distinct from grid construction. Original and new high-bit data sampled in common world units."""
from pathlib import Path
import json,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.stats import qmc
r=Path(__file__).resolve().parents[1];base=r.parents[1];P=r/'production'
a0=np.asarray(Image.open(base/'production/Ashdown_InstalledY16.png'),float);a1=np.asarray(Image.open(P/'Ashdown_InstalledY16.png'),float);cover=np.asarray(Image.open(P/'Ashdown_SettledSiltMask.png'),float);H,W=a0.shape;uv=qmc.Halton(2,scramble=False).random(3072)[1:];x=4+uv[:,0]*562;t=4+uv[:,1]*962;crd=[t*H/970-.5,x*W/570-.5]
arr=lambda q:map_coordinates(q,crd,order=1);v0,v1=50+35*arr(a0)/65535,50+35*arr(a1)/65535;alpha=arr(cover)/255;rows=[]
for cat,mask in [('filling',(v1-v0>2.8)&(alpha>.985)),('untouched',(v1-v0<.005)&(alpha<.005))]:
 ii=np.flatnonzero(mask);assert len(ii)>=215;ids=ii[np.linspace(0,len(ii)-1,215).astype(int)];rows.extend([[float(x[i]),float(t[i]),float(v0[i]),float(v1[i]),cat]for i in ids])
(r/'evidence/paired-actual-source-stations.json').write_text(json.dumps({'source':'430 common meter-space probes: 215 substantial accretion and 215 unchanged wings. 16bit original/revised heights and independently decoded coverage maps.','stations':rows},separators=(',',':'))+'\n')
