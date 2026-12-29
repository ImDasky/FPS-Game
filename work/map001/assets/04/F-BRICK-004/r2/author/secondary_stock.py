"""Recover genuinely photographed fine sandstone grain for the exposed mineral and bedding (not a claim that this supplier photo is sand-lime). Use the official Poly Haven Sandstone Cracks four-kilopixel PNG roles, whose 2m capture footprint gives ~0.488 mm per source texel. All new rectangular windows are untiled and registered across channels."""
from pathlib import Path
from PIL import Image
import json,hashlib,sys
p=Path(__file__).resolve().parents[1];s=Path(sys.argv[1]);doc=json.loads((s/'sandstone-cracks-meta.json').read_text())
spots={'coreA':(2080,833,352,146),'coreB':(1229,2213,328,154),'mortargrain':(669,1487,278,163),'exposedEdge':(2365,1750,337,123)}
out={'source':'Poly Haven Sandstone Cracks, Rob Tuytel, 2m scanned/photo-derived sandstone; a mineral substrate donor, not a claim about measured sand-lime chemistry or an actual shattered brick.','source_url':'https://polyhaven.com/a/sandstone_cracks','licence':'CC0 1.0 https://polyhaven.com/license','source_density_mm_px':.48828125,'original_source_channels':{},'derivative_crops':{}}
for k,API,suf in [('c','Diffuse','diff'),('n','nor_gl','nor_gl'),('r','Rough','rough'),('a','AO','ao'),('h','Displacement','disp')]:
 src=s/f'sandstone_cracks_{suf}_4k.png';im=Image.open(src);out['original_source_channels'][k]={'source_url':doc[API]['4k']['png']['url'],'bytes':src.stat().st_size,'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'width_height':list(im.size)}
 for name,(x,y,w,h)in spots.items():
  q=p/'author/stock'/(name+'_'+k+'.png');im.crop((x,y,x+w,y+h)).save(q,optimize=True);out['derivative_crops'][q.name]={'source_xywh':[x,y,w,h],'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'bytes':q.stat().st_size}
(p/'author/secondary-scan-provenance.json').write_text(json.dumps(out,indent=2)+'\n')
