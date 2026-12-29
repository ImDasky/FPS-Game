from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np,json,hashlib
r=Path(__file__).resolve().parents[1];p=r/'previews';font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=ImageFont.truetype(font,16);title=ImageFont.truetype(font,21)
for n in ['court','cross']:
 I=Image.open(p/(n+'-dry.png')).convert('RGB');G=Image.open(p/(n+'-damp.png')).convert('RGB');w,h=I.size;diff=np.max(abs(np.asarray(I,int)-np.asarray(G,int)),2);m=diff>1;yy,xx=np.where(m);assert len(xx)>0
 b=(max(0,int(xx.min())-14),max(0,int(yy.min())-14),min(w,int(xx.max())+15),min(h,int(yy.max())+15))
 cw,ch=b[2]-b[0],b[3]-b[1];scale=min(3.,w/cw,260/ch);size=(int(cw*scale),int(ch*scale));W=w*2+24;H=h+size[1]+132
 plate=Image.new('RGB',(W,H),(18,22,27));d=ImageDraw.Draw(plate);d.text((12,10),'Calder R1 — original '+n+' source, reversible damp trail',font=title,fill='white')
 d.text((12,40),'Actual original Cycles CPU frame + native mesh-conforming mask replay. No native Godot screenshot.',font=f,fill=(205,211,218))
 plate.paste(I,(8,70));plate.paste(G,(w+16,70));d.text((8,h+73),'Dry control',font=f,fill='white');d.text((w+16,h+73),'Active (same camera)',font=f,fill='white')
 for x,im in [(8,I),(w+16,G)]:plate.paste(im.crop(b).resize(size,resample=Image.Resampling.NEAREST),(x,h+99))
 d.text((8,H-22),'Unamplified matching source-pixel crops',font=f,fill='white')
 path=p/('Calder-'+n+'-actual.jpg');plate.save(path,quality=92,subsampling=0)
 rcp=r/'evidence'/(n+'-actual-optics.json');d=json.loads(rcp.read_text());d['visual_display_delta']={'changed_pixels_gt_1':int((diff>1).sum()),'changed_pixels_gt_4':int((diff>4).sum()),'peak_change_8bit':int(diff.max()),'matched_unamplified_plate_sha256':hashlib.sha256(path.read_bytes()).hexdigest()};rcp.write_text(json.dumps(d,indent=2)+'\n');print(n,d['visual_display_delta'])
