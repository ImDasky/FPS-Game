from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
r=Path(sys.argv[1]);p=r/'previews';ls=[('01-actual-connected-overhead.jpg','ACTUAL NATIVE SOURCE: ORIGINAL STOCK TERMINALS'),('02-actual-entry-player-eye.jpg','ENTRY: ACTUAL PHOTOGRAPHIC PBR'),('03-actual-exit-player-eye.jpg','EXIT: REAL STRAIGHT RECEIVER'),('04-matched-neutral-entry-player-eye.jpg','SAME ENTRY: NO COLOR/NORMAL MAPS'),('05-actual-curb-raking.jpg','ACTUAL CURB GRAZING VIEW'),('06-actual-native-topology.jpg','ACTUAL EMITTED TRIANGLES')]
w,h=1420,1550;out=Image.new('RGB',(w,h),(18,22,26));d=ImageDraw.Draw(out);font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f=ImageFont.truetype(font,16);b=ImageFont.truetype(bold,29);k=ImageFont.truetype(font,18)
d.text((18,11),'BRIARMERE CORNER   |   D-ROAD_CURVE-002',font=b,fill=(243,244,245));d.text((18,47),'Actual editable geometry / stock road + curb + sidewalk / 90° original municipal bend / CPU Cycles',font=k,fill=(186,195,203))
for i,(nm,caption) in enumerate(ls):
 x=18+(i%2)*700;y=86+(i//2)*475
 im=Image.open(p/nm).convert('RGB');im.thumbnail((684,440));out.paste(im,(x+(684-im.width)//2,y));d.text((x,y+443),caption,font=f,fill=(230,234,238))
d.text((18,1521),'Native Godot geometry & controller validated separately; not a native GPU frame or final visual approval.',font=f,fill=(184,195,205))
out.save(p/'Briarmere-actual-quarter-turn-review.jpg',quality=89,optimize=True)
