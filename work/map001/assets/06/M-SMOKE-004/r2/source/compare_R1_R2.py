from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,hashlib
r=Path(__file__).resolve().parents[1];p=r/'previews';old=r.parent/'r1';fp='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=ImageFont.truetype(fp,15);title=ImageFont.truetype(fp,21)
for n in ['street','offset']:
 I=Image.open(p/(n+'-clear.png')).convert('RGB');A=Image.open(old/'previews'/(n+'-woldmere.png')).convert('RGB');B=Image.open(p/(n+'-woldmere.png')).convert('RGB');W,H=I.size
 assert (p/(n+'-clear.png')).read_bytes()==(old/'previews'/(n+'-clear.png')).read_bytes()
 od=json.loads((old/'evidence'/(n+'-optical.json')).read_text());nd=json.loads((r/'evidence'/(n+'-optical.json')).read_text());assert od['selected_phase']['phase']==nd['selected_phase']['phase']
 q=np.asarray([od['roi_bottom_origin'],nd['roi_bottom_origin']]);box=(max(0,int(q[:,0].min())-12),max(0,H-int(q[:,3].max())-12),min(W,int(q[:,2].max())+12),min(H,H-int(q[:,1].min())+12));cw,ch=box[2]-box[0],box[3]-box[1];scale=min(3.,W/cw,290/ch);size=(round(cw*scale),round(ch*scale))
 card=Image.new('RGB',(3*W+32,H+size[1]+128),(18,22,27));dr=ImageDraw.Draw(card);dr.text((12,10),'Woldmere R1 → R2 • exact Far donor modules, same camera, same phase, placement only',font=title,fill='white')
 dr.text((12,40),'Actual Cycles CPU source geometry/material replay. New diagnostic skyline, not historical J building or native GPU.',font=f,fill=(205,213,219))
 for i,(im,label) in enumerate([(I,'Original unchanged'),(A,'R1 partially hidden behind roof'),(B,'R2 detached 0.76m upward, same native field')]):
  x=8+i*(W+8);card.paste(im,(x,70));dr.text((x,H+74),label,fill='white',font=f);card.paste(im.crop(box).resize(size,resample=Image.Resampling.NEAREST),(x,H+96))
 dr.text((8,H+101+size[1]),'Unamplified matching source-pixel crop, no image enhancement.',font=f,fill='white')
 path=p/('Woldmere-R2-'+n+'-matched.jpg');card.save(path,quality=92,subsampling=0)
 d1=abs(np.asarray(I,int)-np.asarray(A,int)).max(2);d2=abs(np.asarray(I,int)-np.asarray(B,int)).max(2)
 d={'same_original_dry_pixels_and_phase':True,'phase':od['selected_phase']['phase'],'R1_gt_1':int((d1>1).sum()),'R2_gt_1':int((d2>1).sum()),'R1_gt_4':int((d1>4).sum()),'R2_gt_4':int((d2>4).sum()),'R1_peak':int(d1.max()),'R2_peak':int(d2.max()),'actual_comparison_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 (r/'evidence'/(n+'-R1-R2-compare.json')).write_text(json.dumps(d,indent=2)+'\n');print(n,d)
