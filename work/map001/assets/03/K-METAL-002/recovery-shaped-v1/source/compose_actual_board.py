"""Labeled comparison layout only: every image is a genuine already rendered registered frame, never concept art."""
from pathlib import Path
import sys,hashlib,json
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];p=r/'previews';card=Image.new('RGB',(1220,1040),(25,31,37));d=ImageDraw.Draw(card);base='/usr/share/fonts/truetype/dejavu/'
def font(sz,which='DejaVuSans.ttf'):return ImageFont.truetype(base+which,sz)
def at(x,y,text,sz,col=(224,230,235),strong=False):d.text((x,y),text,font=font(sz,'DejaVuSans-Bold.ttf' if strong else 'DejaVuSans.ttf'),fill=col)
at(30,20,'Map 001  /  Restored five-rib surface witness',32,strong=True)
at(32,66,'K-METAL-002   ·   375 × 328 mm source crop   ·   native geometry with original scanned material',18,(169,187,198))
# Deliberate negatives stay with the actual source so normal-map tricks can be distinguished from geometry.
spec=[('06-source-metal-black-card-edge.png','Actual aged metal / side reflection','Original metallic, roughness, color and repaired residual.'),
      ('07-wrong-dielectric-same-card.png','Negative / metallic response disabled','Same light, camera and geometry as left; only metalness changes.'),
      ('02-repaired-clay-rake.png','Actual mesh / solid gray clay','Textures and normal map removed. Five ribs remain.'),
      ('03-flat-clay-same-camera.png','Negative / solid gray flat mesh','Same clay, raking light and camera as left.')]
regions=[]
for i,(fname,title,sub) in enumerate(spec):
 x=28+(i%2)*592;y=109+(i//2)*441;f=p/fname;im=Image.open(f).convert('RGB');im.thumbnail((573,351),Image.Resampling.LANCZOS)
 card.paste(im,(x+(573-im.width)//2,y+(351-im.height)//2));d.line((x,y+355,x+573,y+355),fill=(78,92,99),width=1)
 at(x+4,y+362,title,20,strong=True);at(x+4,y+392,sub,14,(170,188,198));regions.append({'master':fname,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'display_crop':'none','label':title})
at(30,999,'Blender Cycles CPU from Godot-imported mesh and tested inputs. Not gameplay or native Godot GPU pixels.',16,(160,181,193))
dest=p/'Actual-Corrugated-Geometry-Inspection.jpg';card.save(dest,quality=94,subsampling=0,optimize=True);(p/'contact-proof.json').write_text(json.dumps({'image':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source_frames':regions},indent=2)+'\n')
print(dest, dest.stat().st_size,flush=True)
