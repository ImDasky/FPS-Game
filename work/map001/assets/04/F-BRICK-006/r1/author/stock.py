from pathlib import Path
from PIL import Image
import json,hashlib,shutil
p=Path(__file__).resolve().parents[1];d=p/'author/stock';src=Path('clutter-1229/donor-tile');previous=p.parent.parent/'F-BRICK-005/r2/author/stock'
pins=json.load(open(src/'source-hashes.json'))
# Actual single-tile cropped sections inspected in the full licensed source; no adjacent overlapping roof joint in the selected tile strips.
regions={'outer':(2344,1528,2459,1680),'inner':(2344,232,2459,366),'left_end':(928,272,1073,289),'right_end':(3136,3600,3281,3617)}
ch={'c':'diff','n':'nor_gl','r':'rough','a':'ao','h':'disp'};record={}
for k,s in ch.items():
 f=src/('ceramic_roof_01_'+s+'_4k.png');assert hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()==pins[s]['sha256'];a=Image.open(f);assert a.size==(4096,4096)
 for name,box in regions.items():
  q=d/(name+'_'+k+'.png');z=a.crop(box);z=z.convert('RGB') if k in('c','n') else z;z.save(q);record[q.name]={'rect_xyxy':box,'actual_source_channel':s,'sha256':hashlib.sha256(q.read_bytes()).hexdigest()}
for q in previous.glob('grain_*'):
 t=d/q.name;shutil.copy2(q,t);record[t.name]={'source':'exact retained original Poly Haven Sandstone Cracks actual licensed mineral micrograin crop from Kilnmere/Wyndley, independently measured hash; not actual ceramic fracture specimen','sha256':hashlib.sha256(t.read_bytes()).hexdigest()}
shutil.copy2(p.parent.parent/'F-BRICK-005/r2/author/mineral-grain-original.json',p/'author/mineral-grain-original.json')
(p/'author/scan-provenance.json').write_text(json.dumps({'source':'Poly Haven Ceramic Roof 01 by Rob Tuytel, CC0 1.0, original genuine publicly linked official 4K roof-tile photographs, 3.5 m width. Actual fresh SHA recorded, PNG verified; provider API not accessible from this cloud computer, no claim external checksum supplied. Authored fictional tile cross section; not a scan of a hollow tile specimen.','public_page':'https://polyhaven.com/a/ceramic_roof_01','license':'https://polyhaven.com/license','source_dimensions_m':[3.5,3.5],'actual_source_maps':pins,'actual_stock_crops':record},indent=2)+'\n')
