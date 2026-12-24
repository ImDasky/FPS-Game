"""Arrange only actual native-array-derived rendered pixels, no novel imagery; write one viewable story frame."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=Image.new('RGB',(920,625),(29,33,35));d=ImageDraw.Draw(s)
def font(n):
 try:return ImageFont.truetype('DejaVuSans.ttf',n)
 except OSError:return ImageFont.load_default()
d.text((16,13),'Urban Conflict 001  /  Painted plaster ceiling cove',font=font(25),fill=(247,245,234))
d.text((17,49),'Actual Godot mesh • Cycles CPU evidence • original 2 m run',font=font(15),fill=(184,191,189))
for i,(fname,lab) in enumerate([('10-matched-formed-stop','Finished free end'),('01-standalone-cut-section','Cut end for concealed joints'),('07-inside-corner-seated','2 m + 2 m internal miter'),('14-player-eye-1550mm-window-graze','Installed end from 1.55 m eye')]):
 im=Image.open(p/(fname+'.png')).convert('RGB');im.thumbnail((452,232),Image.Resampling.LANCZOS);x=10+(i%2)*456;y=85+(i//2)*270;s.paste(im,(x+(452-im.width)//2,y));d.text((x+9,y+234),lab,font=font(16),fill=(229,232,224))
s.save(p/'actual-cove-construction.webp',quality=88,method=6)
