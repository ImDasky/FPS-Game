from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
r=Path(sys.argv[1]);a=r/'initial-dark-control/previews';p=r/'previews';pairs=[('01-entry-player-eye','ACTUAL ENTRY PLAYER VIEW'),('02-exit-player-eye','ACTUAL REVERSE / STOCK EXIT'),('03-curb-grazing','ACTUAL GRAZING CURB AND JOINT'),('04-slab-close-grazing','ACTUAL CLOSE CAST SLAB')]
w,h=1440,2110;out=Image.new('RGB',(w,h),(18,22,26));d=ImageDraw.Draw(out);font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f=ImageFont.truetype(font,18);b=ImageFont.truetype(bold,28);k=ImageFont.truetype(font,18)
d.text((18,12),'BRIARMERE | TARGETED ORIGINAL MATERIAL BALANCE',font=b,fill=(243,245,245));d.text((18,48),'R1 ORIGINAL     →     R2.1 MEASURED NEUTRAL BALANCE | identical geometry, original photos and view',font=k,fill=(190,200,208))
for j,(nm,title)in enumerate(pairs):
 y=86+j*494;d.text((18,y),title+' | R1',font=f,fill=(228,231,233));d.text((732,y),title+' | R2.1',font=f,fill=(228,231,233))
 for i,path in enumerate([a/(nm+'-R1.jpg'),p/(nm+'-R2.jpg')]):
  im=Image.open(path).convert('RGB');im.thumbnail((696,456));out.paste(im,(18+i*714,y+26))
d.text((18,2072),'Actual native mesh CPU source comparison; image-level material improvement only. No geometry / AAA / GPU claim.',font=f,fill=(190,200,208))
out.save(p/'Briarmere-R21-actual-matched-material-review.jpg',quality=89,optimize=True)
