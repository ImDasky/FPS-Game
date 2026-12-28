"""Lay out the two genuine same-camera Blender frames, with no filter, relighting, annotations on the source image, or retouching. A direct chat-viewable contact sheet for human review."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,hashlib,argparse
p=argparse.ArgumentParser();p.add_argument('--previews',type=Path,required=True);a=p.parse_args();s=a.previews;sets=[('r1-control','R1  /  ORIGINAL', 'Narrow opening at the rounded nose'),('r2-exact-restored','R2  /  REVISED', 'The bedding is set back between separate stone ends')]
F='/usr/share/fonts/truetype/dejavu/';drawboard=Image.new('RGB',(760,988),'#151a1c');d=ImageDraw.Draw(drawboard)
def font(n,b=False):return ImageFont.truetype(F+('DejaVuSans-Bold.ttf'if b else'DejaVuSans.ttf'),n)
def label(x,y,t,n,fg,b=False):d.text((x,y),t,font=font(n,b),fill=fg,stroke_width=0)
label(22,13,'CALVER YARD',31,'#f5f4ed',True);label(23,54,'One limestone joint  /  same camera, light and material',20,'#c6d2d1')
rows=[]
for idx,(v,ttl,detail) in enumerate(sets):
 file=s/v/'Calver-jointone.png';im=Image.open(file).convert('RGB');assert im.size==(760,460);i=90+idx*423;label(22,i,ttl,17,'#bcd7d2',True);label(22,i+25,detail,17,'#f2f0e8');crop=(0,44,760,391);drawboard.paste(im.crop(crop),(0,i+56));rows.append({'source':str(file.relative_to(s)),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'identical_crop_xyxy':crop})
label(22,940,'Real source meshes · Blender Cycles CPU · Godot geometry tested separately',16,'#c7ceca');out=s/'Calver-Yard-actual-joint-comparison.jpg';drawboard.save(out,quality=91,subsampling=0,optimize=True);(s/'actual-review-board-provenance.json').write_text(json.dumps({'source_frames':rows,'pixel_changes':'Only identical crops and JPEG encoding; captions outside picture. Geometry, light, area, camera and material source labels are verified by camera and native geometry registers.'},indent=2)+'\n');print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
