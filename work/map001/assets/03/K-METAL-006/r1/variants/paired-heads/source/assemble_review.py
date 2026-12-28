"""Compose actual corrected high-sample fixture render and registered input vs output (no invented asset pixels)."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont,ImageOps
r=Path(__file__).resolve().parents[1];base=r.parents[1];out=r/'previews';Q=r/'evidence'
def font(name,sz):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+name,sz)
C=Image.new('RGB',(1100,824),(23,27,29));d=ImageDraw.Draw(C);white=(240,238,230);sub=(186,193,190);gold=(242,197,108)
d.text((32,24),'BERYL  /  BRUSHED ARCHITECTURAL BRASS',font=font('DejaVuSans-Bold.ttf',32),fill=white)
d.text((34,72),'K-METAL-006   •   68 × 180 mm   •   same fixture, two distinct manufacturing finishes',font=font('DejaVuSans.ttf',17),fill=sub)
def contained(path,b):
 im=Image.open(path).convert('RGB');g=ImageOps.contain(im,(b[2]-b[0],b[3]-b[1]),method=Image.Resampling.LANCZOS);x=b[0]+(b[2]-b[0]-g.width)//2;y=b[1]+(b[3]-b[1]-g.height)//2;C.paste(g,(x,y));return(x,y)
contained(base/'controlled/01-mounted-three-quarter.png',(26,110,585,728))
d.text((32,738),'01 / Actual mounted plate, 288-sample CPU render.',font=font('DejaVuSans.ttf',16),fill=white)
d.text((32,765),'Darker lower-left area is a reflected inspection flag.',font=font('DejaVuSans.ttf',14),fill=sub)
pairs=[('Before: brush crossed the fasteners','01-original-brushed-crown.png'),('After: separate turned screw crowns','02-independent-turned-crown.png')]
for i,(s,name) in enumerate(pairs):
 y=110+i*330
 # Compact, registered view of left/right native heads; no sharpening or color adjustment.
 im=Image.open(out/name).convert('RGB');im=im.crop((4,76,275,205));im=im.resize((478,228),Image.Resampling.LANCZOS);C.paste(im,(592,y+34))
 d.text((592,y+1),s,font=font('DejaVuSans-Bold.ttf',18),fill=gold)
 d.text((593,y+277),'Same perspective, light, exposure and source geometry.',font=font('DejaVuSans.ttf',14),fill=sub)
d.text((32,798),'Real meshes and PBR source in Blender Cycles; separate native Godot tests. Not an in-game frame or approval.',font=font('DejaVuSans.ttf',14),fill=sub)
C.save(out/'Beryl-real-material-and-fastener-comparison.jpg',quality=92,subsampling=0)
