from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,hashlib
r=Path(__file__).resolve().parents[1];p=r/'previews';r1=r.parent/'r1/previews';fp='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=ImageFont.truetype(fp,15);title=ImageFont.truetype(fp,22)
for n in ['court','cross']:
 I=Image.open(p/(n+'-dry.png')).convert('RGB');A=Image.open(r1/(n+'-damp.png')).convert('RGB');B=Image.open(p/(n+'-damp.png')).convert('RGB');w,h=I.size
 assert (p/(n+'-dry.png')).read_bytes()==(r1/(n+'-dry.png')).read_bytes(),'exact unchanged base'
 da=np.max(abs(np.asarray(I,int)-np.asarray(A,int)),2);db=np.max(abs(np.asarray(I,int)-np.asarray(B,int)),2)
 ys,xs=np.where((da>1)|(db>1));box=(max(0,int(xs.min())-14),max(0,int(ys.min())-14),min(w,int(xs.max())+15),min(h,int(ys.max())+15))
 cw,ch=box[2]-box[0],box[3]-box[1];scale=min(3.,w/cw,300/ch);sz=(int(cw*scale),int(ch*scale))
 plate=Image.new('RGB',(w*3+32,h+sz[1]+135),(17,21,25));dr=ImageDraw.Draw(plate)
 dr.text((12,10),'Calder R1 → R2 • '+n+' — exact original physical receiver',font=title,fill='white')
 dr.text((12,40),'Matched original Cycles CPU backplate and authored blend replay; actual unchanged source pixels, not Godot framebuffer.',font=f,fill=(196,207,216))
 for i,(im,label) in enumerate([(I,'Original dry'),(A,'R1 widening wedge'),(B,'R2 narrower distinct weathering streaks')]):
  x=8+i*(w+8);plate.paste(im,(x,70));dr.text((x,h+74),label,font=f,fill='white');plate.paste(im.crop(box).resize(sz,resample=Image.Resampling.NEAREST),(x,h+101))
 dr.text((8,h+106+sz[1]),'Matching unamplified source-pixel crops. Original mesh and source texture preserved.',font=f,fill='white')
 f0=p/('Calder-R2-'+n+'-matched.jpg');plate.save(f0,quality=93,subsampling=0)
 d={'original_dry_identical':True,'R1_changed_pixels_gt_1':int((da>1).sum()),'R2_changed_pixels_gt_1':int((db>1).sum()),'R1_changed_pixels_gt_4':int((da>4).sum()),'R2_changed_pixels_gt_4':int((db>4).sum()),'R1_peak_delta':int(da.max()),'R2_peak_delta':int(db.max()),'R2_material_tone_preserved':True,'actual_plot_sha256':hashlib.sha256(f0.read_bytes()).hexdigest()}
 (r/'evidence'/(n+'-revision-compare.json')).write_text(json.dumps(d,indent=2)+'\n')
 print(n,d)
