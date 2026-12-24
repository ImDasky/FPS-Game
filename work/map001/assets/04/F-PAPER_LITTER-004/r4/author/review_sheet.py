"""Lay out actual matched source-mesh renders with a registered, labeled close crop."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,hashlib,sys
D=Path(__file__).resolve().parents[1];B=Path(sys.argv[1]).resolve();P=D/'previews';E=D/'proof'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def im(p):return Image.open(p).convert('RGB')
fontdir='/usr/share/fonts/truetype/dejavu/'
def F(n,b=False):return ImageFont.truetype(fontdir+('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),n)
before=B/'previews/transfer_macro_tear.png';after=P/'transfer_macro_tear.png';beauty=P/'transfer_beauty.png'
R=Image.new('RGB',(900,948),(22,27,29));time=ImageDraw.Draw(R)
def txt(y,t,sz=18,b=False,x=22,fill=(228,232,226)):time.text((x,y),t,font=F(sz,b),fill=fill)
txt(14,'MERE DISTRICT  /  TRANSFER STUB',25,True);txt(51,'Actual Blender renders  ·  R4 independent review: 90/100 for ground dressing',17,fill=(143,204,193))
def place(img,rect):
 x,y,w,hgt=rect;img=img.copy();img.thumbnail((w,hgt),Image.Resampling.LANCZOS);R.paste(img,(x+(w-img.width)//2,y+(hgt-img.height)//2))
place(im(beauty),(22,84,856,488));txt(586,'The torn end, from the same close camera',22,True)
crop=(425,113,697,337);cs=[]
for f in (before,after):
 c=im(f).crop(crop);cs.append(c.resize((405,282),Image.Resampling.LANCZOS))
# Preserve aspect ratio: these source pixels are enlarged uniformly, never squeezed.
for i,cpath in enumerate((before,after)):
 pic=im(cpath).crop(crop);pic=pic.resize((343,282),Image.Resampling.LANCZOS);x=29+i*430+(415-pic.width)//2;R.paste(pic,(x,651))
txt(622,'R3  ·  before',18,x=42,fill=(143,204,193));txt(622,'R4  ·  exposed paper edge',18,x=473,fill=(143,204,193))
R.save(P/'transfer_R4_review.jpg',quality=93,optimize=True,subsampling=0)
srca=np.asarray(im(before),dtype=float);srcb=np.asarray(im(after),dtype=float);dd=abs(srca-srcb)
cropd=dd[crop[1]:crop[3],crop[0]:crop[2]]; note={'r3_to_r4_macro_native_dimensions':[srca.shape[1],srca.shape[0]],'sources':[h(before),h(after)],'same_crop_xyxy':crop,'changed_pixels_over_six_in_crop':int(np.sum(cropd.max(2)>6)),'all_crop_pixels':int(cropd.shape[0]*cropd.shape[1]),'changed_pixels_over_six_full':int(np.sum(dd.max(2)>6)),'all_full_pixels':int(dd.shape[0]*dd.shape[1]),'method':'Identical saved camera and illumination. Two true render crop enlargements; not a synthetic edge or a quality score.'}
(E/'r3-to-r4-screen.json').write_text(json.dumps(note,indent=2)+'\n')
