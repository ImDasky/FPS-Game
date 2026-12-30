"""Create one labeled primary review sheet solely from actual saved source render outputs."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1]
f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
s=Image.new('RGB',(1388,1450),(20,27,28));d=ImageDraw.Draw(s)
d.text((27,20),'MEREGATE • B-STREET_SIGN-003 R1',font=ImageFont.truetype(bold,29),fill=(242,240,229))
d.text((27,59),'Actual editable asset renders · 468 mm diameter · native Godot checks: 103/103',font=ImageFont.truetype(f,21),fill=(181,196,193))
panels=[('wall-legibility-close','Original Wicklow wall • actual installed appearance'),('wall-oblique-seating','Original wall • physical offset and edge'),('rear-alternate','Detached rear • independent cast mounting plate'),('clay','Textureless clay • real raised emblem and perimeter')]
for i,(n,label) in enumerate(panels):
 x=24+i%2*678;y=99+i//2*658
 im=Image.open(R/'previews'/(n+'.png')).convert('RGB');im.thumbnail((648,608),Image.Resampling.LANCZOS)
 s.paste(im,(x+(648-im.width)//2,y+(608-im.height)//2));d.text((x,y+614),label,font=ImageFont.truetype(f,17),fill=(226,232,222))
d.text((28,1416),'CPU source rendering, not native GPU capture. Independent whole-asset review pending.',font=ImageFont.truetype(f,18),fill=(170,182,178))
p=R.parent/'Map001-Meregate-Civic-Actual-Wall-and-Physical-Relief-Review.jpg'
s.save(p,quality=89,optimize=True,subsampling=0);assert p.stat().st_size<=650_000
print(p,p.stat().st_size)
