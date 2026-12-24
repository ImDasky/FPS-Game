from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
D=Path(__file__).resolve().parents[1];P=D/'previews';fnt='/usr/share/fonts/truetype/dejavu/DejaVuSans'
font=lambda s,b=False:ImageFont.truetype(fnt+('-Bold' if b else '')+'.ttf',s)
im=Image.new('RGB',(872,995),(24,29,30));draw=ImageDraw.Draw(im)
draw.text((28,20),'NORTH BANK / LAUNDRY REFILL',font=font(32,True),fill=(242,236,221))
draw.text((29,66),'URBAN CONFLICT 001    /    F-CAN_BOTTLE-002    /    195 mm ground prop',font=font(17),fill=(191,204,193))
def frame(p,box):
 x,y,w,h=box;i=Image.open(p).convert('RGB');i=ImageOps.contain(i,(w,h));im.paste(i,(x+(w-i.width)//2,y+(h-i.height)//2))
frame(P/'washhouse_beauty.png',(22,112,828,510))
draw.text((28,637),'What changed: the shoulder turns smoothly and catches a satin reflection.',font=font(19),fill=(230,228,213))
labels=['R2 / original','R3 / geometry only','R3 / geometry + satin']
for i,n in enumerate(['strip_r2','strip_geometry_only','strip_r3']):
 x=25+i*279;frame(P/('washhouse_'+n+'.png'),(x,694,264,172));draw.text((x,872),labels[i],font=font(16,True),fill=(235,230,215))
draw.text((28,918),'Matched lamp and camera. Actual Blender CPU renders of the source meshes.',font=font(16),fill=(174,192,179))
draw.text((28,947),'Godot imported both LODs; no native graphical frame or in-map placement is claimed.',font=font(16),fill=(174,192,179))
im.save(P/'washhouse_R3_review.jpg',quality=91,optimize=True,subsampling=0)
