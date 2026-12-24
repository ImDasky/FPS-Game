"""Compile existing actual source gallery camera renders into a labelled review sheet.
No synthesis, relighting, histogram manipulation or unsupported engine claims."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageStat,ImageChops
import hashlib,json
r=Path(__file__).resolve().parents[1];pp=r/'previews';poses=json.loads((r/'evidence/gallery-poses.json').read_text())
font='/usr/share/fonts/truetype/dejavu/DejaVuSans'
card=Image.new('RGB',(920,1440),(22,29,33));d=ImageDraw.Draw(card)
def txt(x,y,v,sz=14,b=False,c=(240,239,232)):
 d.text((x,y),v,font=ImageFont.truetype(font+('-Bold.ttf' if b else '.ttf'),sz),fill=c)
txt(16,10,'Four native light fixture assets',30,True)
txt(18,48,'SHARED RECEIVING GALLERY   /   BLENDER SOURCE-MESH COMPANION',15,True,(184,209,213))
txt(22,73,'Exact 44 staged native inputs  •  Five local light proxies  •  Not Godot pixels',14)
records=[]
for i,c in enumerate(poses):
 yy=103+i*328
 txt(13,yy,c['aid']+'     |     '+c['name'],16,True)
 txt(15,yy+26,'ALL PROXIES ON',13,True);txt(471,yy+26,'ALL PROXIES OFF',13,True)
 imgs=[];row=[]
 for j,mode in enumerate(('on','off')):
  p=pp/f'{i+1:02d}-{c["aid"]}-{mode}.png';size=p.stat().st_size
  src=Image.open(p).convert('RGB');assert src.size==(540,378)
  imgs.append(src)
  # Actual aspect-preserving thumbnail and black surrounding area.
  frame=src.copy();frame.thumbnail((448,279),Image.Resampling.LANCZOS)
  x=8+j*458+(448-frame.width)//2
  card.paste(frame,(x,yy+43))
  row.append({'path':p.relative_to(r).as_posix(),'bytes':size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'resolution':list(src.size),'state':mode})
 diff=ImageChops.difference(imgs[0],imgs[1]);mean=sum(ImageStat.Stat(diff).mean)/3
 records.append({'asset_id':c['aid'],'frames':row,'whole_frame_mean_absolute_RGB_display_code_delta':mean})
txt(16,1420,'Native headless data QA passed. Real Godot lighting, map placement, hardware cost are held.',14,False,(212,219,219))
out=pp/'combined-gallery-review.jpg';card.save(out,quality=93,subsampling=0,optimize=True)
index={'scope':'Actual original geometry from single pinned gallery in Blender, all five local proxies toggled together; identical cell cameras; no native Godot graphical, photometric, map or frame-time proof.','renderer':'Blender Cycles CPU 96 sample cap, adaptive sampling .023, no denoiser','source_manifest_sha256':hashlib.sha256((r/'evidence/gallery-source-manifest.json').read_bytes()).hexdigest(),'staging_receipt_sha256':hashlib.sha256((r/'evidence/staging.json').read_bytes()).hexdigest(),'native_result_sha256':hashlib.sha256((r/'evidence/native-gallery.json').read_bytes()).hexdigest(),'pairs':records,'review_sheet':{'path':str(out.relative_to(r)),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'bytes':out.stat().st_size}}
(r/'evidence/visual-gallery-index.json').write_text(json.dumps(index,indent=2)+'\n')
print(index['review_sheet'])
