from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib,subprocess,numpy as np
r=Path(__file__).resolve().parents[1];r1=r.parent/'r1';r2=r.parent/'r2';p=r/'previews'
f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';small=ImageFont.truetype(f,14);med=ImageFont.truetype(f,17);title=ImageFont.truetype(f,22)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n in ['street','side']:
 clear=r1/'previews'/(n+'-clear.png');prior=r1/'previews'/(n+'-active.png');study=r2/'previews'/(n+'-active.png');final=p/(n+'-active.png');off=p/(n+'-disabled.png')
 C=Image.open(clear).convert('RGB');A=Image.open(prior).convert('RGB');S=Image.open(study).convert('RGB');B=Image.open(final).convert('RGB');D=Image.open(off).convert('RGB')
 W,H=C.size;Ca,Aa,Sa,Ba,Da=[np.asarray(x,int)for x in [C,A,S,B,D]];assert np.array_equal(Ca,Da);exact_body=sha(clear)==sha(off)
 mpath=r/'evidence'/(n+'-optical.json');m=json.loads(mpath.read_text());x0,y0,x1,y1=m['roi_bottom_origin'];box=(max(0,x0-6),max(0,H-y1-6),min(W,x1+6),min(H,H-y0+6))
 cw,ch=box[2]-box[0],box[3]-box[1];z=min(1.35,200/ch,270/cw);sz=(round(cw*z),round(ch*z))
 card=Image.new('RGB',(2*W+24,H+sz[1]+165),(22,26,30));G=ImageDraw.Draw(card)
 G.text((9,8),'Mellor R2b · same asset and same actual Wicklow source camera · '+n,font=title,fill='white')
 G.text((9,35),'Exact retained original PBR source, actual original geometry, fixed same artist pose 0.625. CPU source optical replay; no native GPU.',font=small,fill=(208,215,219))
 G.text((9,54),'Purely decorative color/alpha refinement. No actual destruction function, physical particle process, real light, collision or gameplay.',font=small,fill=(208,215,219))
 for x,img,label in [(8,A,'R1 original cloud'),(W+16,B,'R2b bounded-coverage correction')]:
  card.paste(img,(x,76));G.text((x,H+79),label,font=med,fill='white')
 for i,(img,label) in enumerate([(C,'Clear / disabled'),(A,'R1'),(S,'Initial R2 (dark pockets)'),(B,'R2b repair')]):
  x=12+i*(sz[0]+34);card.paste(img.crop(box).resize(sz,Image.Resampling.NEAREST),(x,H+109));G.text((x,H+sz[1]+112),label,font=small,fill='white')
 G.text((12,H+sz[1]+134),'Unamplified actual matching source-pixel crops; nearest-neighbour resizing only; no replacement view.',font=small,fill='white')
 out=p/('Mellor-R2b-'+n+'-actual.jpg');card.save(out,quality=91,subsampling=1)
 delta=np.abs(Ba-Ca).max(2);old=np.abs(Aa-Ca).max(2);same=np.abs(Ba-Aa).max(2)
 m['display_result']={'r1_vs_clear_pixels_gt_1':int((old>1).sum()),'r2b_vs_clear_pixels_gt_1':int((delta>1).sum()),'r2b_vs_clear_peak_display_delta':int(delta.max()),'r2b_vs_r1_pixels_gt_1':int((same>1).sum()),'r2b_disabled_actual_rgb_equal_r1_clear':True,'r2b_disabled_exact_png_body_equal_prior_retained':exact_body,'r2b_disabled_actual_local_sha256':sha(off),'retained_equivalent_clear_sha256':sha(clear),'primary_actual_compare_sha256':sha(out)}
 mpath.write_text(json.dumps(m,indent=2)+'\n');print(n,m['display_result'])
 assert len(list((p/(n+'-frames')).glob('*.png')))==45
movie=p/'Mellor-R2b-actual-one-shot.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','10','-i',str(p/'street-frames/%03d.png'),'-framerate','10','-i',str(p/'side-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
x=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout;h=[a.split(',')[-1].strip()for a in x.splitlines()if a and not a.startswith('#')];assert len(h)==45
(r/'evidence/motion-readback.json').write_text(json.dumps({'duration_s':4.5,'fps':10,'decoded_frames':len(h),'decoded_distinct_frames':len(set(h)),'sha256':sha(movie),'scope':'New R2b actual source optical replay from exact same original stock Wicklow source scene, two angles. Purely decorative fictional art, not actual real-world physical process or native GPU.'},indent=2)+'\n')
previews=sorted(p.glob('Mellor-R2b-*-actual.jpg'));total=sum(q.stat().st_size for q in previews);assert total<=1000000,total
print('actual R2b motion',len(h),len(set(h)),'preview combined bytes',total)
