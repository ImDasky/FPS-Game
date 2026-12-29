from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
r=Path(sys.argv[1]);p=r/'previews/corrected-stock';a=[('01-actual-assembled-double-tube.jpg','ACTUAL 2 × 2m MODULAR ASSEMBLY, STOCK RECEIVER'),('03-actual-saddle-socket-close.jpg','ACTUAL ROUND SADDLE, COLLAR AND SEATED TUBE'),('04-matched-saddle-gray-no-maps.jpg','SAME VIEW: TRUE TEXTURELESS GRAY GEOMETRY'),('05-actual-drilled-flange-foot-close.jpg','ACTUAL PIERCED FLANGE AND SEPARATE HARDWARE'),('06-matched-far-assembled.jpg','ACTUAL FAR LOD, MATCHED BEAUTY CAMERA'),('07-actual-native-wire.jpg','ACTUAL EMITTED TRIANGLE TOPOLOGY')]
out=Image.new('RGB',(1420,1570),(18,22,26));d=ImageDraw.Draw(out);font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';b=ImageFont.truetype(bold,28);f=ImageFont.truetype(font,17);sm=ImageFont.truetype(font,17)
d.text((18,10),'HOLLINWICK | D-RAIL-004 | ACTUAL ROUND-TUBE KIT',font=b,fill=(243,246,248));d.text((18,50),'Original 2m modular game-art cell | 7,068 → 3,350 panel triangles | exact stock sidewalk fit',font=sm,fill=(180,190,200))
for i,(nm,cap)in enumerate(a):
 x=18+(i%2)*700;y=88+(i//2)*472;im=Image.open(p/nm).convert('RGB');im.thumbnail((684,434));out.paste(im,(x+(684-im.width)//2,y));d.text((x,y+438),cap,font=f,fill=(230,234,236))
d.text((18,1520),'Actual emitted meshes and original registered zinc PBR, CPU Cycles. Neutral stage. Not a finished game or GPU frame.',font=sm,fill=(184,194,204));d.text((18,1544),'Native Godot physics and source geometry verified separately; overall art held.',font=sm,fill=(184,194,204))
out.save(r/'previews/Hollinwick-actual-native-source-review.jpg',quality=89,optimize=True)
