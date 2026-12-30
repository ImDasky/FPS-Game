"""Actual receiver render sheet plus actual opacity image. Only layout/labels, no fake rendered assets."""
from pathlib import Path
import hashlib,json
from PIL import Image,ImageDraw,ImageOps,ImageFont
r=Path(__file__).resolve().parents[1];p=r/'previews/actual';W,H=1340,1260;g=20;cw=640;ih=470;im=Image.new('RGB',(W,H),'#181a1c');d=ImageDraw.Draw(im);fonts=Path('/usr/share/fonts/truetype/dejavu');font=lambda sz,b=False:ImageFont.truetype(str(fonts/('DejaVuSans-Bold.ttf'if b else'DejaVuSans.ttf')),sz)
d.text((20,12),'HARTWARD  /  SOURCE-SCANNED DIRT DECAL',font=font(31,True),fill='#f4eee6');d.text((21,58),'L-DIRT_STAIN-001   •   Optical partial shoe tread, actual physical scale ≈ 18 × 19 cm',font=font(19),fill='#d0bca8')
rows=[]
for i,(name,label,detail)in enumerate([('ceramic-clean-negative.jpg','CERAMIC / NO DECAL','Actual modeled native-source ceramic relief'),('ceramic-actual-dirt.jpg','CERAMIC / LOCAL DECAL','Same real mesh, no added normal or geometry'),('concrete-clean-negative.jpg','CONCRETE / NO DECAL','Existing actual Concrete040 1.4 m PBR surface'),('concrete-actual-dirt.jpg','CONCRETE / LOCAL DECAL','Same physical source stamp and receiver optics')]):
 f=p/name;a=Image.open(f).convert('RGB');x=20+(cw+20)*(i%2);y=96+(ih+48)*(i//2);im.paste(a,(x,y));d.text((x,y+ih+2),label,font=font(18,True),fill='#f3ece2');d.text((x,y+ih+24),detail,font=font(14),fill='#ccb6a5');rows.append({'file':f.relative_to(r).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
f=p/'Hartward-actual-extracted-alpha.png';a=Image.open(f).convert('RGB');a=ImageOps.contain(a,(99,108));im.paste(a,(20,1138));rows.append({'file':f.relative_to(r).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()});d.text((134,1144),'ACTUAL MASK  /  Source tread and dirt perimeter',font=font(18,True),fill='#f2eee7');d.text((134,1171),'The herringbone remains in alpha, but both rendered receivers show a soft dark mark. Art held.',font=font(16),fill='#d4c3b5');d.text((134,1209),'Actual CPU Cycles source renders; not Godot GPU screenshots. Native bindings measured separately.',font=font(14),fill='#bcbcb7')
o=r/'previews/Hartward-R1-Actual-Receiver-Matched-Dirt-Review.jpg'
for quality in [88,85,82,78]:
 im.save(o,quality=quality,optimize=True,subsampling=0)
 if o.stat().st_size<=350000:break
assert o.stat().st_size<=350000
(r/'evidence/actual-decal-panel-source-index.json').write_text(json.dumps({'scope':'Original complete actual matched rendered frames and exact raw opacity channel image. Labels/composition only.','sources':rows,'file':o.relative_to(r).as_posix(),'sha256':hashlib.sha256(o.read_bytes()).hexdigest(),'bytes':o.stat().st_size},indent=2)+'\n');print(o.name,o.stat().st_size,hashlib.sha256(o.read_bytes()).hexdigest())
