"""Independent R4.2 erosion/contact metrics using source-authored frames, not screenshot pixels."""
from pathlib import Path
from PIL import Image
import numpy as np,json
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence'
a=np.asarray(Image.open(P/'Ashdown_UnfilledControlY16.png'),np.float64)*35./65535+50;b=np.asarray(Image.open(P/'Ashdown_InstalledY16.png'),np.float64)*35./65535+50
dz=b-a;cell=(570*970/a.size)/1000.;negative=float(dz.clip(max=0).sum()*-cell);positive=float(dz.clip(min=0).sum()*cell);net=positive-negative
report={'scope':'True R1 installed depth and R4.2 final level-zero 16-bit surface, referenced to 50..85mm. Positive/negative volumes are occupant volume differences, not a claim to separate hidden sediment layers from scans.','final_signed_surface_change_cm3':net,'above_original_cm3':positive,'below_original_cm3':negative,'net_min_max_change_mm':[float(dz.min()),float(dz.max())],'over_0p5mm_above_fraction':float(np.mean(dz>.5)),'over_0p5mm_below_fraction':float(np.mean(dz<-.5)),'control':'All level-zero original and candidate 16-bit sample stations, with both signs. A forced no-change reference has zero negative/positive occupancy.'}
assert negative>1 and positive>100 and np.min(dz)<-.5 and np.max(dz)>5
(E/'actual-signed-erosion-and-fill.json').write_text(json.dumps(report,indent=2)+'\n')
print(positive,negative,net,dz.min(),dz.max())
