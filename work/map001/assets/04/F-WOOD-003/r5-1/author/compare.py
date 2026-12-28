from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json
P=Path(__file__).resolve().parents[1]/'proof'
W,H=350,165;before,after=P/'cropped-r5',P/'cropped-r51'
def load(p,n):
 im=Image.open(p/(n+'.png')).convert('RGB');assert im.size==(W,H);return im
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(n,bo=0):return ImageFont.truetype(bold if bo else font,n)
ims={};res={}
for mode in ['neutral-terminal','gray-terminal']:
 a=load(before,mode);b=load(after,mode);ims[mode]=(a,b)
 d=np.abs(np.asarray(a,dtype='int16')-np.asarray(b,dtype='int16')).max(2)
 # Fixed source ROI covers corrected upper only / held lower material. Full crop is printed for independent scrutiny.
 res[mode]={'corrected_upper_90x65_px_fraction_delta_gt12':float(np.mean(d[35:100,215:305]>12)),'unchanged_lower_82x39_px_fraction_delta_gt12':float(np.mean(d[100:139,31:113]>12)),'whole_frame_fraction_delta_gt12':float(np.mean(d>12))}
(P/'optical-pair.json').write_text(json.dumps({'source':'Exact camera/lens/lighting/pixel rectangle. 36 fixed Cycles CPU samples. Independent PBR and single flat gray renders; no bump/normal input on either clay shot. Original 720x468 sensor; actual crop at x240..590, y185..350.','measured':res},indent=2)+'\n')
c=Image.new('RGB',(930,640),(23,25,25));d=ImageDraw.Draw(c)
d.text((20,12),'AVENWOOD  /  THE BROKEN END',font=F(25,1),fill='#ede9df')
d.text((20,46),'F-WOOD-003 · same 26 cm offcut and camera; only the upper break changed',font=F(17),fill='#c5c8c3')
for i,title in enumerate(['R5  /  held: one tall fin','R5.1  /  shorter, split fibers']):
 xx=20+i*456;d.text((xx,84),title,font=F(19,1),fill='#e6ceb0')
 for yy,l in [(116,'neutral-terminal'),(352,'gray-terminal')]:c.paste(ims[l][i].resize((434,205),Image.Resampling.LANCZOS),(xx,yy))
d.text((20,326),'The same mesh with all texture and normal maps removed:',font=F(16),fill='#d0d2c9')
d.line((20,573,911,573),fill='#626460')
d.text((20,584),'Upper extension: 5.8 mm to 2.5 mm. Original lower lip, size and material maps are retained.',font=F(16),fill='#e3e3db')
d.text((20,611),'Actual Blender Cycles CPU captures. Godot native import and physical checks are separate from art approval.',font=F(14),fill='#bbc1b9')
c.save(P/'Avenwood-R5-1-fiber-review.jpg',subsampling=0,quality=94,optimize=True)
