from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib,subprocess
import numpy as np
r=Path(__file__).resolve().parents[1];p=r/'previews'
fp='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=ImageFont.truetype(fp,15);title=ImageFont.truetype(fp,21)
for n in ['street','interior']:
 I=Image.open(p/(n+'-clear.png')).convert('RGB');N=Image.open(p/(n+'-fensholm.png')).convert('RGB');X=Image.open(p/(n+'-no-depth-negative.png')).convert('RGB');W,H=I.size
 d=json.loads((r/'evidence'/(n+'-optical.json')).read_text())
 x0,y0,x1,y1=d['roi_bottom_origin'];box=(max(0,x0-8),max(0,H-y1-8),min(W,x1+8),min(H,H-y0+8))
 cw,ch=box[2]-box[0],box[3]-box[1];scale=min(2.4,W/cw,290/ch);size=(round(cw*scale),round(ch*scale))
 card=Image.new('RGB',(2*W+24,H+size[1]+126),(20,24,28));dr=ImageDraw.Draw(card);dr.text((10,10),'Fensholm R1 • actual original Holbeck paired casement • '+n,font=title,fill='white');dr.text((10,40),'Actual original native Holbeck geometry/glass. Stylized window flicker only; no native GPU/transparent-sort claim., Cycles CPU optics. Not native GPU.',font=f,fill=(205,211,218))
 for x,im,label in [(8,I,'Original unchanged'),(W+16,N,'Same first-person view, decorative amber art active')]:
  card.paste(im,(x,70));dr.text((x,H+72),label,font=f,fill='white');card.paste(im.crop(box).resize(size,resample=Image.Resampling.NEAREST),(x,H+96))
 dr.text((8,H+100+size[1]),'Unamplified matching source-pixel crops',font=f,fill='white')
 path=p/('Fensholm-'+n+'-actual.jpg');card.save(path,quality=92,subsampling=0)
 delta=np.max(abs(np.asarray(N,int)-np.asarray(I,int)),2)
 d['actual_display_delta']={'pixels_gt_1_level':int((delta>1).sum()),'pixels_gt_4_levels':int((delta>4).sum()),'peak_display_delta':int(delta.max()),'comparison_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 (r/'evidence'/(n+'-optical.json')).write_text(json.dumps(d,indent=2)+'\n');print(n,d['actual_display_delta'])
 frames=sorted((p/(n+'-frames')).glob('*.png'));assert len(frames)==50;assert len(set(hashlib.sha256(f.read_bytes()).hexdigest() for f in frames))>=35
movie=p/'Fensholm-actual-window-loop.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','10','-i',str(p/'street-frames/%03d.png'),'-framerate','10','-i',str(p/'interior-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
q=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout
hashes=[s.split(',')[-1].strip() for s in q.splitlines() if s and not s.startswith('#')];assert len(hashes)==50
(r/'evidence/motion-readback.json').write_text(json.dumps({'duration_s':5.,'fps':10,'decoded_frames':len(hashes),'decoded_distinct_frames':len(set(hashes)),'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'scope':'Actual original Holbeck geometry plus purely decorative stylized optical source replay, synchronized angles, silent. Not native GPU rendering.'},indent=2)+'\n')
print('actual motion',len(hashes),len(set(hashes)))
