"""Compose exact real Blender coupon renders and measure displayed RGB code values.
No new illustration or photometric/GPU claims."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageStat
import hashlib,json
r=Path(__file__).resolve().parents[1];p=r/'previews'
names=['01-dim-preset-on.png','02-dim-preset-off.png','03-dim-overbright-negative.png','04-neutral-preset-on.png','05-neutral-preset-off.png']
labels=['DIM / PRESET .22','DIM / OFF CONTROL','DIM / WRONG 1.6','NEUTRAL / PRESET .22','NEUTRAL / OFF CONTROL']
im=[Image.open(p/n).convert('RGB') for n in names]
assert all(i.size==(740,500) for i in im)
card=Image.new('RGB',(1000,660),(23,30,34));d=ImageDraw.Draw(card);family='/usr/share/fonts/truetype/dejavu/DejaVuSans'
def tx(x,y,text,size=16,b=False,color=(238,237,230)):
 d.text((x,y),text,font=ImageFont.truetype(family+('-Bold.ttf' if b else '.ttf'),size),fill=color)
tx(17,9,'Neutral low-emission decorative panel',31,True)
tx(18,48,'MAP 001   /   O-EMISSIVE_PRESET-001   /   ACTUAL NATIVE MATERIAL SOURCE',15,True,(184,208,211))
for k in range(3):
 x=8+k*330;tx(x,83,labels[k],14,True);i=im[k].copy();i.thumbnail((320,217),Image.Resampling.LANCZOS);card.paste(i,(x,106))
for k in range(3,5):
 x=8+(k-3)*497;tx(x,337,labels[k],15,True);i=im[k].copy();i.thumbnail((490,287),Image.Resampling.LANCZOS);card.paste(i,(x+(490-i.width)//2,360))
d.rectangle((0,635,1000,660),fill=(23,30,34));tx(14,639,'Blender material-parameter stage • Relative emission, not measured Godot pixels, nits, or GI.',15,False,(214,222,222))
out=p/'R1-review-sheet.jpg';card.save(out,quality=92,subsampling=0,optimize=True)
def lum(i,rect):
 vals=ImageStat.Stat(i.crop(rect)).mean
 return round(sum(a*b for a,b in zip(vals,[.2126,.7152,.0722])),3)
zones={'blank_panel':(285,205,450,275),'backdrop':(15,20,100,70)}
measure={z:{n:lum(i,rect) for n,i in zip(names,im)} for z,rect in zones.items()}
d={'asset_id':'O-EMISSIVE_PRESET-001','scope':'Actual source TRES values with camera-ray emission in Blender controlled pair. Display RGB arithmetic only; no Godot pixels, GI, nits or human visual safety. Not a signage claim.','inputs':{'material_sha256':hashlib.sha256((r/'production/MAT_URB_InteriorSoftPanel_001.tres').read_bytes()).hexdigest(),'source_manifest_sha256':hashlib.sha256((r/'evidence/handoff-source.json').read_bytes()).hexdigest()},'renderer':'Cycles CPU 128 spp max adaptive threshold .014; no denoiser','images':[{ 'path':'previews/'+n,'sha256':hashlib.sha256((p/n).read_bytes()).hexdigest(),'bytes':(p/n).stat().st_size,'resolution':list(i.size)} for n,i in zip(names,im)],'luma_display_code_measurements':{z:{'pixel_rect_xyxy':list(rect),'mean_luma_0_to_255':measure[z]} for z,rect in zones.items()},'review_sheet':{'path':'previews/R1-review-sheet.jpg','sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'bytes':out.stat().st_size}}
(r/'evidence/companion-preview-index.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d['luma_display_code_measurements']))
