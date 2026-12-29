from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
r=Path(sys.argv[1]);p=r/'previews';pairs=[('01-actual-connected-overhead.jpg','ACTUAL GRID-SNAPPED DIAGONAL + 2 STOCK TERMINALS'),('02-actual-entry-player-eye.jpg','ACTUAL ENTRY PLAYER EYE'),('03-actual-diagonal-exit-player-eye.jpg','ACTUAL REVERSE PLAYER EYE'),('04-matched-neutral-entry-player-eye.jpg','SAME VIEW: GRAY WITH NO MAPS'),('05-actual-right-curb-grazing.jpg','ACTUAL ROUNDING CURB GRAZING'),('06-actual-native-topology.jpg','ACTUAL EMITTED TRIANGLE TOPOLOGY')]
W,H=1420,1570;out=Image.new('RGB',(W,H),(18,22,26));d=ImageDraw.Draw(out);font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';b=ImageFont.truetype(bold,28);f=ImageFont.truetype(font,17);k=ImageFont.truetype(font,17)
d.text((18,11),'FENBARROW DIAGONAL | D-ROAD_CURVE-004',font=b,fill=(244,246,247));d.text((18,49),'Original 45° left curve | level 8m road + 2m flanks | actual source, shared neutral material option',font=k,fill=(190,199,209))
for i,(nm,title)in enumerate(pairs):
 x=18+(i%2)*700;y=88+(i//2)*472;im=Image.open(p/nm).convert('RGB');im.thumbnail((684,434));out.paste(im,(x+(684-im.width)//2,y));d.text((x,y+437),title,font=f,fill=(232,236,240))
d.text((18,1520),'Actual emitted mesh CPU Cycles. Native raw exact boundary ray criterion held; other native behavior verified separately.',font=k,fill=(183,195,205));d.text((18,1543),'Not a native GPU frame, finished map, or final AAA approval.',font=k,fill=(183,195,205))
out.save(p/'Fenbarrow-actual-diagonal-source-review.jpg',quality=89,optimize=True)
