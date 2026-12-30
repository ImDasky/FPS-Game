from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
r,out=map(lambda x:Path(x).resolve(),sys.argv[1:3]);p=r/'previews';CAN=(924,1130);im=Image.new('RGB',CAN,(21,25,27));d=ImageDraw.Draw(im)
def font(sz,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',sz)
d.text((24,17),'LINDENFOLD',font=font(37,True),fill=(237,239,235));d.text((291,28),'Square cast sidewalk cover  |  R1.1',font=font(21),fill=(207,210,203))
hero=Image.open(p/'r11/01-three-quarter.jpg').convert('RGB');im.paste(hero.resize((876,626),Image.Resampling.LANCZOS),(24,78))
d.text((24,714),'Revised graphite casting  ·  same physical mesh and camera',font=font(20),fill=(228,230,224))
for x,f,lab in [(24,'01-three-quarter.jpg','Previous finish'),(470,'03-matched-gray-clay.jpg','Clay  ·  no maps')]:
 small=Image.open(p/f).convert('RGB');im.paste(small.resize((429,306),Image.Resampling.LANCZOS),(x,756));d.text((x,1073),lab,font=font(19),fill=(219,222,215))
d.text((24,1105),'Rendered from the exported asset in Blender Cycles. Visual review candidate, not approved for release.',font=font(13),fill=(181,187,180));im.save(out,quality=89,optimize=True,subsampling=0)
