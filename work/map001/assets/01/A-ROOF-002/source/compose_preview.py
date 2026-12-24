"""A labelled actual 3D photographic evidence sheet, not a concept render. Input images retained individually."""
from PIL import Image,ImageOps,ImageDraw,ImageFont
from pathlib import Path
import sys
p=Path(sys.argv[1]);canvas=Image.new('RGB',(820,892),(24,31,32));d=ImageDraw.Draw(canvas)
def font(s,heavy=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if heavy else '')+'.ttf',s)
def put(n,x,y,w,h,focus=(.5,.5)):
 im=Image.open(next(p.glob(n+'-*'))).convert('RGB');im=ImageOps.fit(im,(w,h),method=Image.Resampling.LANCZOS,centering=focus);canvas.paste(im,(x,y))
d.text((24,13),'MAP 001   /   ROOFTOP KIT',font=font(14,True),fill=(174,198,201));d.text((23,36),'Cast concrete roof coping',font=font(30,True),fill=(244,245,235))
put('02',20,90,780,393,(.50,.55));d.text((23,489),'A  ·  Continuous cast around a 90° return',font=font(18,True),fill=(243,243,235))
put('03',20,536,382,236,(.52,.53));put('14',418,536,382,236,(.56,.70))
d.text((23,783),'B  ·  Recessed 6 mm joint',font=font(16,True),fill=(243,243,235));d.text((422,783),'C  ·  True underside groove, clay',font=font(16,True),fill=(243,243,235))
d.text((23,829),'Real Godot mesh geometry  /  Blender Cycles inspection renders',font=font(16),fill=(191,205,205))
d.text((23,854),'Shared 1.4 m Concrete040 scan; not a screenshot of a running match.',font=font(14),fill=(166,183,184))
canvas.save(p/'actual-roof-coping.webp',quality=93,method=6)
