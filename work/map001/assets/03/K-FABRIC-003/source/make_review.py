"""Assemble actual source renders and clearly labeled shader diagnostics, without relighting."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
d=Path(sys.argv[1]);dest=Path(sys.argv[2]);ff='/usr/share/fonts/truetype/dejavu/DejaVuSans'
t=ImageFont.truetype(ff+'-Bold.ttf',25);normal=ImageFont.truetype(ff+'.ttf',16);sm=ImageFont.truetype(ff+'.ttf',13)
pr=Image.new('RGB',(968,665),(26,33,34));dr=ImageDraw.Draw(pr)
dr.text((14,9),'K-FABRIC-003  |  Architectural window screen',font=t,fill='#F2F5F5')
dr.text((15,45),'1.4 × 1.6 mm pitch. Top: actual Godot mesh rendered in Cycles. Bottom: geometry control and real shader diagnostic.',font=sm,fill='#C6D2D1')
panels=[('01-native-open-weave.png','8 × 8 crossings | 11.3 × 12.9 mm sample'),('02-real-crossing-graze.png','7.8 mm grazing field | raised interlacing'),('03-gray-physical-weave.png','Identical view in gray clay | no normal maps'),('05-shader-near.png','Lightweight procedural pane | see-through card')]
for i,(n,l) in enumerate(panels):
 x=10+(i%2)*480;y=73+(i//2)*285;im=Image.open(d/n).convert('RGB')
 if i==3:im=im.crop((0,100,512,412))
 im.thumbnail((467,245),Image.Resampling.LANCZOS);pr.paste(im,(x+(467-im.width)//2,y));dr.text((x+3,y+248),l,font=normal,fill='#E3EAE8')
dr.text((15,642),'True diagnostic geometry is not the full-window LOD. The pane uses calibrated partial coverage; installed-map GPU and shadows remain unverified.',font=sm,fill='#B9C8C6')
pr.save(dest,'WEBP',quality=91,method=6)
