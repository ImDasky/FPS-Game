from pathlib import Path
import hashlib,json
from PIL import Image,ImageDraw,ImageOps,ImageFont
r=Path(__file__).resolve().parents[1];old=r.parent/'terracotta-r1';p=r/'previews/actual';cells=[
 (old/'previews/registered-source/06-actual-2x2-neutral-tiling.jpg','BEFORE / FOUR MATCHING PERIODS','The same dark footprint repeats in all four periods.'),
 (p/'02-actual-2x2-neutral-tiling-clean-variant.jpg','AFTER / THREE OPTICAL VARIANTS','One original; three same-scan corrected stain centers.'),
 (p/'03-original-scanned-dark-stain-close.jpg','SAME PHYSICAL TILE / ORIGINAL','Actual worn footprint and its dark broad staining.'),
 (p/'04-actual-donor-clean-alternative-close.jpg','SAME PHYSICAL TILE / ALTERNATE','Broad darkness reduced; tread and geometry still present.')]
W,H=1360,1330; cw=640; ih=524;im=Image.new('RGB',(W,H),'#181a1c');d=ImageDraw.Draw(im);fonts=Path('/usr/share/fonts/truetype/dejavu');font=lambda sz,b=False:ImageFont.truetype(str(fonts/('DejaVuSans-Bold.ttf'if b else'DejaVuSans.ttf')),sz);d.text((24,15),'BRAMRIDGE  /  LOCAL STAIN RECURRENCE',font=font(31,True),fill='#f5efe7');d.text((24,61),'R1.2   •   Same geometry and photographic source   •   Actual matched source renders',font=font(18),fill='#d0beae');rows=[]
for i,(f,h,s)in enumerate(cells):
 a=Image.open(f).convert('RGB');c=ImageOps.contain(a,(cw,ih));x=24+672*(i%2);y=106+590*(i//2);im.paste(c,(x+(cw-c.width)//2,y+(ih-c.height)//2));d.text((x,y+ih+2),h,font=font(19,True),fill='#f3ece2');d.text((x,y+ih+27),s,font=font(15),fill='#ceb9a5');rows.append({'frame':str(f.relative_to(r.parent)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
d.line((24,1284,W-24,1284),fill='#4c4945');d.text((24,1295),'Actual Cycles CPU render, not Godot GPU pixels. Scoped stain improvement only; repeated macro wear and close clarity still held.',font=font(15),fill='#b9b5ab')
o=r/'previews/Bramridge-R12-Actual-Matched-Stain-Recurrence.jpg';im.save(o,quality=89,subsampling=0,optimize=True);assert o.stat().st_size<350000;(r/'evidence/actual-review-panel-source-index.json').write_text(json.dumps({'scope':'Only complete existing rendered source frames composition and labels; no alteration.','bytes':o.stat().st_size,'sha256':hashlib.sha256(o.read_bytes()).hexdigest(),'sources':rows},indent=2)+'\n');print(o.name,o.stat().st_size,hashlib.sha256(o.read_bytes()).hexdigest())
