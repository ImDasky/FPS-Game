from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,hashlib
r=Path(__file__).resolve().parents[1];p=r/'previews';r1=r.parent/'r1/previews';fp='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=ImageFont.truetype(fp,15);title=ImageFont.truetype(fp,21)
for n in ['seat','entry']:
 I=Image.open(p/(n+'-clear.png')).convert('RGB');A=Image.open(r1/(n+'-larkmere.png')).convert('RGB');B=Image.open(p/(n+'-larkmere.png')).convert('RGB');W,H=I.size
 assert (p/(n+'-clear.png')).read_bytes()==(r1/(n+'-clear.png')).read_bytes(),'identical original source pixels'
 oldm=json.loads((r.parent/'r1/evidence'/(n+'-optical.json')).read_text());newm=json.loads((r/'evidence'/(n+'-optical.json')).read_text())
 assert oldm['selected_phase']['phase']==newm['selected_phase']['phase']
 x0,y0,x1,y1=newm['roi_bottom_origin'];box=(max(0,x0-10),max(0,H-y1-10),min(W,x1+10),min(H,H-y0+10));cw,ch=box[2]-box[0],box[3]-box[1];sc=min(3,W/cw,320/ch);size=(round(cw*sc),round(ch*sc))
 card=Image.new('RGB',(W*3+32,H+size[1]+126),(20,24,28));dr=ImageDraw.Draw(card)
 dr.text((12,10),'Larkmere R1 → R2 | same original passive seat, same phase, same physical volume',font=title,fill='white')
 dr.text((12,40),'Actual original native room geometry and textures. Cycles CPU source transfer comparison; not a Godot-rendered frame.',font=f,fill=(205,211,218))
 for i,(im,label) in enumerate([(I,'Dry original'),(A,'R1 extremely faint veil'),(B,'R2 calibrated source intensity / same support')]):
  x=8+i*(W+8);card.paste(im,(x,70));dr.text((x,H+72),label,font=f,fill='white');card.paste(im.crop(box).resize(size,resample=Image.Resampling.NEAREST),(x,H+96))
 dr.text((8,H+100+size[1]),'Unamplified matched source pixels. No image enhancement.',font=f,fill='white')
 path=p/('Larkmere-R2-'+n+'-matched.jpg');card.save(path,quality=92,subsampling=0)
 d1=abs(np.asarray(A,int)-np.asarray(I,int)).max(2);d2=abs(np.asarray(B,int)-np.asarray(I,int)).max(2)
 rec={'exact_same_dry_and_phase':True,'phase':newm['selected_phase']['phase'],'R1_display_gt_1':int((d1>1).sum()),'R2_display_gt_1':int((d2>1).sum()),'R1_display_gt_4':int((d1>4).sum()),'R2_display_gt_4':int((d2>4).sum()),'R1_peak':int(d1.max()),'R2_peak':int(d2.max()),'comparison_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 (r/'evidence'/(n+'-R1-R2-compare.json')).write_text(json.dumps(rec,indent=2)+'\n');print(n,rec)
