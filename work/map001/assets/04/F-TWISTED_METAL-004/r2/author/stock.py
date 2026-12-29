"""Preserve physically scaled exact original provider crop pixels. Source geometry of this game prop original."""
from pathlib import Path
from PIL import Image
import sys,json,hashlib
p=Path(__file__).resolve().parents[1];d=Path(sys.argv[1]);s=p/'author/stock';s.mkdir(exist_ok=True);rows=[]
# Each original crop 790x520 px corresponds to roughly .13 by .086m from official 1.4m 8192px texture.
for i,box in enumerate([(5500,700,6290,1220),(3940,1820,4730,2340)]):
 for k in ['diff','rough','disp','ao','nor_gl','arm']:
  f=d/(k+'.png');im=Image.open(f);raw=f.read_bytes();q=s/(f'face{i}_{k}.png');im.crop(box).save(q)
  rows.append({'side':i,'channel':k,'source_name':f.name,'source_sha256':hashlib.sha256(raw).hexdigest(),'source_size':im.size,'physical_source_width_m':1.4,'source_pixel_crop_bbox':box,'source_crop_exact_pixels':True,'retained_source':str(q.relative_to(p)),'crop_mode':im.mode,'crop_sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'bytes':q.stat().st_size})
(p/'author/scan-provenance.json').write_text(json.dumps({'source':json.loads((d/'source.json').read_text()),'rows':rows,'role':'Genuine actual CC0 licensed Amal Kumar flat painted metal texture with weathering and source relief reference; provider reference image available. New fictional debris geometry, not a reproduction of a scanned object or identified alloy.'},indent=2)+'\n')
print(len(rows),sum(r['bytes']for r in rows))
