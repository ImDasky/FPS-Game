from pathlib import Path
import sys,hashlib,json
from PIL import Image,ImageDraw,ImageFont
import numpy as np
D=Path(__file__).resolve().parents[1];previous=Path(sys.argv[1]);out=D/'previews'
pairs=[('Player-height / same actual exterior view',previous/'master-eye.jpg',out/'registered-eye.jpg'),('Close louvres / same view',out/'prior-r2-slat.jpg',out/'registered-slat.jpg'),('Physical paint notch / same view',previous/'master-macro.jpg',out/'registered-macro.jpg'),('Gray with maps disabled / same notch, true geometry control',previous/'master-macro-clay.jpg',out/'registered-macro-clay.jpg')]
W=1320;panel_w=644;panel_h=407
canvas=Image.new('RGB',(W,126+len(pairs)*(panel_h+45)+119),(24,29,31));draw=ImageDraw.Draw(canvas)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def text(x,y,t,size=22,fill=(235,237,237),strong=False):
 draw.text((x,y),t,font=ImageFont.truetype(bold if strong else font,size),fill=fill)
text(18,14,'ALDWYCH  /  R3 REGISTERED PHOTOGRAPHIC PAINT',30,strong=True)
text(18,57,'R2 authored olive film  |  R3 exact CC0 photographed pale paint, grain-aligned crops',22)
text(18,86,'Same physical film positions / actual native source camera / CPU Cycles only',17,fill=(189,204,207))
rows=[]
for row,(title,p0,p1) in enumerate(pairs):
 y=126+row*(panel_h+45)
 text(18,y,title,20,strong=True)
 for k,p in enumerate([p0,p1]):
  im=Image.open(p).convert('RGB');assert im.size==(720,455)
  xx=12+k*654
  canvas.paste(im.resize((panel_w,panel_h),Image.Resampling.LANCZOS),(xx,y+30))
 a=np.asarray(Image.open(p0)).astype(np.int16);b=np.asarray(Image.open(p1)).astype(np.int16);diff=np.abs(a-b)
 rows.append({'label':title,'r2_file':p0.name,'r2_sha256':hashlib.sha256(p0.read_bytes()).hexdigest(),'r3_file':p1.name,'r3_sha256':hashlib.sha256(p1.read_bytes()).hexdigest(),'display_abs_channel_mean':float(diff.mean()),'p95':float(np.percentile(diff,95)),'maximum':int(diff.max()),'exact_RGB_pixel_fraction':float(np.mean(np.all(a==b,axis=2)))})
y=126+len(pairs)*(panel_h+45)
text(18,y+7,'HOLD: physical relief preserved; photographic wear visible; broad finish still too pale / clean.',20,strong=True,fill=(241,200,153))
text(18,y+42,'44 unique source board regions, exact native positions and 4 shared material maps; strict corner normals retained held.',17)
text(18,y+70,'Native GPU or final art / performance approval not established. No family scale.',17,fill=(190,205,207))
primary=out/'Aldwych-R3-actual-photographic-master-comparison.jpg'
canvas.save(primary,quality=86,optimize=True)
assert primary.stat().st_size<350000
(out/'actual-matched-display-comparison.json').write_text(json.dumps({'scope':'Actual preserved R2 and newly rendered R3 source photos only; contact sheet resizes images for review; raw source camera receipts retained. Display image statistics not photometric or native GPU.','rows':rows,'primary_sha256':hashlib.sha256(primary.read_bytes()).hexdigest(),'primary_bytes':primary.stat().st_size,'review':'Scoped authentic paint signal and UV assignment improved; broad pale, clean appearance and angular peel remain. Gray display equal except tiny edge normal changes; actual strict native normals mismatch remains held.'},indent=2)+'\n')
print(primary,primary.stat().st_size)
