"""Fresh independent 16-bit height samples at Halton and deliberately localized shoulder points, not the retained mesh-grid stations."""
from pathlib import Path
from PIL import Image
from scipy.stats import qmc
from scipy.ndimage import map_coordinates
import numpy as np,json,hashlib
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';f=P/'Oriel_TrueFaceZ16.png';im=np.asarray(Image.open(f),np.float64);H,W=im.shape
uv=qmc.Halton(d=2,scramble=False).random(192)[1:]
rows=[]
for side,x0,x1 in [('long',3,511),('short',517,797)]:
 pts=[(x0+2.0+a*(x1-x0-4),5+b*230,'interior')for a,b in uv]
 for rate in [.1,.3,.62,.87]:
  for offset in [2.2,7.2,9.2,10.2,11.1,12.,14.1,17.9]:
   pts.extend([(x0+rate*(x1-x0),3+offset,'top/bottom shoulder'),(x0+offset,3+rate*234,'end shoulder')])
 for x,y,part in pts:
  z=16+12*map_coordinates(im,[[float((240-y)*H/240-.5)],[float(x*W/800-.5)]],order=1)[0]/65535
  rows.append([float(x),float(y),float(z),side+' '+part])
d={'height16_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'coordinates':'x/y at actual source mm, z is displacement from authored mounting back mm','count':len(rows),'stations':rows};(E/'actual-independent-depth-stations.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
