from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib,subprocess,numpy as np
r=Path(__file__).resolve().parents[1];p=r/'previews'
f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';small=ImageFont.truetype(f,14);med=ImageFont.truetype(f,17);title=ImageFont.truetype(f,22)
for n in ['street','side']:
 I=Image.open(p/(n+'-clear.png')).convert('RGB');A=Image.open(p/(n+'-active.png')).convert('RGB');off=Image.open(p/(n+'-disabled.png')).convert('RGB');early=Image.open(p/(n+'-early.png')).convert('RGB');late=Image.open(p/(n+'-late.png')).convert('RGB')
 W,H=I.size;orig=np.asarray(I,int);active=np.asarray(A,int);assert np.array_equal(orig,np.asarray(off,int));d=np.max(abs(orig-active),2)
 m=json.loads((r/'evidence'/(n+'-optical.json')).read_text());x0,y0,x1,y1=m['roi_bottom_origin'];box=(max(0,x0-5),max(0,H-y1-5),min(W,x1+5),min(H,H-y0+5))
 cw,ch=box[2]-box[0],box[3]-box[1];s=min(1.5,185/ch,250/cw);size=(round(cw*s),round(ch*s))
 card=Image.new('RGB',(2*W+24,H+size[1]+140),(22,26,30));D=ImageDraw.Draw(card)
 D.text((9,8),'Fenmere R1 · actual original Wicklow sidewalk art · '+n,font=title,fill='white')
 D.text((9,35),'Exact retained original PBR source camera and actual original opaque geometry. CPU source optical replay; not native GPU.',font=small,fill=(208,215,219))
 D.text((9,54),'Purely decorative one-shot color/alpha art. No destruction function, physical dust process, fire, lighting, collision or gameplay.',font=small,fill=(208,215,219))
 for x,img,label in [(8,I,'Clear original / disabled'),(W+16,A,'Same source camera, art active')]:
  card.paste(img,(x,76));D.text((x,H+79),label,font=med,fill='white')
 for i,(img,label) in enumerate([(I,'Clear'),(early,'Earlier art pose'),(A,'Selected art pose'),(late,'Later art pose')]):
  x=12+i*(size[0]+32)
  card.paste(img.crop(box).resize(size,Image.Resampling.NEAREST),(x,H+109));D.text((x,H+size[1]+111),label,font=small,fill='white')
 D.text((12,H+size[1]+129),'Unamplified matching source-pixel crops; nearest-neighbour resize only.',font=small,fill='white')
 path=p/('Fenmere-'+n+'-actual.jpg');card.save(path,quality=91,subsampling=1)
 m['actual_display_delta']={'pixels_gt_1_level':int((d>1).sum()),'pixels_gt_4_levels':int((d>4).sum()),'peak_display_delta':int(d.max()),'disabled_png_actual_rgb_equal':True,'primary_preview_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 (r/'evidence'/(n+'-optical.json')).write_text(json.dumps(m,indent=2)+'\n');print(n,m['actual_display_delta'])
 frames=sorted((p/(n+'-frames')).glob('*.png'));assert len(frames)==38
movie=p/'Fenmere-actual-art-one-shot.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','10','-i',str(p/'street-frames/%03d.png'),'-framerate','10','-i',str(p/'side-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','24','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
raw=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout;hashes=[x.split(',')[-1].strip()for x in raw.splitlines()if x and not x.startswith('#')];assert len(hashes)==38
(r/'evidence/motion-readback.json').write_text(json.dumps({'duration_s':3.8,'fps':10,'decoded_frames':len(hashes),'decoded_distinct_frames':len(set(hashes)),'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'scope':'Actual exact retained Wicklow source reference and new purely decorative color/alpha source art replay in two matched original source views. No native GPU capture, no audio, no actual destructive process.'},indent=2)+'\n')
previews=sorted(p.glob('Fenmere-*-actual.jpg'));total=sum(x.stat().st_size for x in previews);assert total<=1000000,total
print('actual motion',len(hashes),len(set(hashes)),'actual preview bytes',total)
