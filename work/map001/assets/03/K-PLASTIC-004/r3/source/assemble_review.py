"""Build an explicitly labelled contact sheet of genuine existing source photographs (no synthesis)."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps,ImageFont
import json,hashlib
p=Path(__file__).resolve().parent.parent;f=p/'final-preview';e=p/'evidence';c=Image.new('RGB',(810,866),'#ece8e1');d=ImageDraw.Draw(c)
def font(n,bold=False):
 family='DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+family,n)
d.text((22,12),'Graphite ribbed threshold',font=font(28,True),fill='#152227')
d.text((23,49),'K-PLASTIC-004  •  Actual Blender CPU photographs of Godot source',font=font(16),fill='#344a50')
def plate(k,box,tag,note):
 src=Image.open(f/(k+'.png')).convert('RGB');dx,dy,w,h=box;o=ImageOps.fit(src,(w,h),method=Image.Resampling.LANCZOS);c.paste(o,(dx,dy));d.rectangle((dx,dy+h,dx+w,dy+h+36),fill='#223136');d.text((dx+10,dy+h+7),tag,font=font(16,True),fill='#f8f2e9');return {'source':k+'.png','sha':hashlib.sha256((f/(k+'.png')).read_bytes()).hexdigest(),'note':note}
rows=[plate('11-shopfront-standing',(15,80,780,350),'01    Detached fit on the existing limestone threshold','standing photo is center-cropped to presentation width'),plate('02-actual-grazing-end',(15,478,381,238),'02    Real cut edge  /  44 mm view','source centered'),plate('03-true-gray-geometry',(411,478,384,238),'03    Textureless clay  /  same camera','source centered')]
d.text((23,783),'Raised ribs survive with all maps removed. The stone fit is a receiving test,',font=font(17),fill='#263a3e')
d.text((23,809),'not installed gameplay or a target-GPU screenshot.',font=font(17),fill='#263a3e')
out=f/'Graphite-true-fit-and-clay.jpg';c.save(out,quality=82,subsampling=1,optimize=True)
(e/'actual-contact-sheet.json').write_text(json.dumps({'asset':'K-PLASTIC-004','derived_from_exact_sources':rows,'sheet':out.name,'sha':hashlib.sha256(out.read_bytes()).hexdigest(),'bytes':out.stat().st_size},indent=2)+'\n');print(out,out.stat().st_size)
