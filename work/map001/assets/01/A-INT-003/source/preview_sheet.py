"""Reference-only layout from exact unmodified native-source-derived CPU renders; never synthesizes texture or adjusts lighting."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,sys,json
p=Path(sys.argv[1]).resolve();z=p/'preview';left=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20);title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',27)
records={}
def src(n):
 f=next(z.glob('%02d-*.png'%n));ds=f.read_bytes();records[f.name]={'sha256':hashlib.sha256(ds).hexdigest(),'bytes':len(ds)};return Image.open(f).convert('RGB')
a=src(1);a.save(z/'actual-service-room-alcove.webp','WEBP',quality=93,method=6)
s=Image.new('RGB',(1168,958),(22,28,30));d=ImageDraw.Draw(s);d.text((17,11),'MAP 001  /  SERVICE-ROOM ALCOVE',font=title,fill=(239,237,230))
d.text((18,51),'2 m partition  •  108 mm blind recess  •  actual Godot-generated mesh, rendered in Cycles',font=left,fill=(189,201,202))
for idx,n,lab in [(0,13,'Existing 1.2 m doorway + new partition'),(1,1,'Room face at 1.55 m eye height'),(2,2,'Cast sill and plaster return'),(3,5,'Textureless: actual recessed geometry')]:
 im=src(n);im.thumbnail((565,388),Image.Resampling.LANCZOS);x=14+(idx%2)*578;y=88+(idx//2)*426+5;s.paste(im,(x+(565-im.width)//2,y));d.text((x+4,y+389),lab,font=left,fill=(232,232,221))
s.save(z/'actual-room-assembly-and-detail.webp',quality=92,method=6)
(p/'verified/preview-origins.json').write_text(json.dumps({'scope':'Original exact PNG source frames for each WebP; montage only downsizes and labels. No added scene content or cosmetic adjustment.','originals':records},indent=2)+'\n')
