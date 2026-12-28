"""Create labelled panel exclusively from real registered source, CPU shader-equation comparison and independent source dielectric render. The reference has different rendering/illumination, so do not treat pixel differences as engine parity. Also encode the actual linear metering EXR in display sRGB without altering source data."""
from pathlib import Path
import os,json,math
import numpy as np
from PIL import Image,ImageFont,ImageDraw
p=Path(__file__).resolve().parents[1];r4=Path(os.environ.get('COMBER_R4',p.parent/'r4')).resolve();r5=Path(os.environ.get('COMBER_R5',p.parent/'r5')).resolve();font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def tx(im,at,text,size,b=False,co=(237,238,232)):ImageDraw.Draw(im).text(at,text,font=ImageFont.truetype(bold if b else font,size),fill=co)
def fit(im,sz,step=Image.Resampling.LANCZOS):
 w,h=sz;im=im.copy();q=min(w/im.width,h/im.height);im=im.resize((int(im.width*q),int(im.height*q)),step);ret=Image.new('RGB',sz,(39,41,42));ret.paste(im,((w-im.width)//2,(h-im.height)//2));return ret
images=[Image.open(r5/'proof/equation-frames/r5/hero-screen-diagnostic.png').convert('RGB'),Image.open(p/'proof/equation-frames/hero-screen-diagnostic.png').convert('RGB'),Image.open(r4/'optical-study/reference/physical-hero.png').convert('RGB')]
out=Image.new('RGB',(1152,726),(23,28,31));tx(out,(24,18),'COMBER  /  BOTTLE-GLASS OPTICS',29,True);tx(out,(24,62),'Source geometry, matched viewpoint. First two columns use the same CPU renderer and same light.',17)
for j,title in enumerate(['R5  /  prior bulk color','R6  /  measured bulk color','Cycles dielectric reference¹']):
 tx(out,(18+j*377,107),title,18,True);out.paste(fit(images[j],(368,229)),(18+j*377,140))
for i,(asset,txt)in enumerate([('AmberHeel','Amber heel'),('OliveShoulder','Olive shoulder')]):
 a=np.load(r5/f'proof/work/{asset}-paths.npz')['rows'];a=a[a[:,1]==26];x=a[:,8];y=a[:,9];b=np.array([x.min()-6,y.min()-5,x.max()+7,y.max()+6])
 for j,im in enumerate(images):
  z=b*np.array([im.width/360,im.height/244,im.width/360,im.height/244]);detail=im.crop(tuple(z.astype(int)));out.paste(fit(detail,(368,111)),(18+j*377,392+i*141))
 tx(out,(24,375+i*141),txt,13,True)
tx(out,(20,675),'¹ Full multi-interface reference from original mesh; illumination and reflections differ. No Godot GPU capture.',15);tx(out,(20,700),'The phase-space correction changes only sufficiently long paths through two near materials, not geometry or gameplay.',14,False,(201,209,204));out.save(p/'proof/Comber-R5-R6-registered-optics.jpg',quality=89,optimize=True)
