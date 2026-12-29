from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib,subprocess,numpy as np
r=Path(__file__).resolve().parents[1];p=r/'previews'
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';small=ImageFont.truetype(font,15);med=ImageFont.truetype(font,18);title=ImageFont.truetype(font,23)
for n in ['street','detail']:
 a=Image.open(p/(n+'-clear.png')).convert('RGB');b=Image.open(p/(n+'-active.png')).convert('RGB');off=Image.open(p/(n+'-disabled.png')).convert('RGB')
 W,H=a.size;A=np.asarray(a,int);B=np.asarray(b,int);assert np.array_equal(A,np.asarray(off,int))
 d=np.max(abs(A-B),2);m=json.loads((r/'evidence'/(n+'-optical.json')).read_text());x0,y0,x1,y1=m['roi_bottom_origin']
 box=(max(0,x0-8),max(0,H-y1-8),min(W,x1+8),min(H,H-y0+8));cw,ch=box[2]-box[0],box[3]-box[1]
 z=min(5,(280/ch),(330/cw));size=(round(cw*z),round(ch*z))
 card=Image.new('RGB',(2*W+26,H+size[1]+139),(24,28,31));D=ImageDraw.Draw(card)
 eye=np.array(m['camera']['eye']);target=np.array(m['camera']['target']);dist=np.linalg.norm(eye-target)
 D.text((10,8),f'Bramwell R1 · actual original paired distant casement · {n}',font=title,fill='white')
 D.text((10,38),f'{dist:.1f} m eye-to-datum, actual Godot receiver source arrays and original PBR maps, CPU source replay. No native GPU screenshot.',font=small,fill=(208,215,219))
 D.text((10,58),'Existing diagnostic block fixture only, not a playable map. Purely decorative animated color; no actual emitted light or fire behavior.',font=small,fill=(208,215,219))
 for x,img,label in [(8,a,'Clear original / disabled'),(W+18,b,'Same camera, decorative color art active')]:
  card.paste(img,(x,81));D.text((x,H+84),label,font=med,fill='white')
  card.paste(img.crop(box).resize(size,Image.Resampling.NEAREST),(x,H+111))
  D.text((x+size[0]+12,H+114),'Actual source pixels',font=small,fill=(218,224,227))
  D.text((x+size[0]+12,H+136),'Nearest-neighbour crop',font=small,fill=(218,224,227))
  D.text((x+size[0]+12,H+158),'No contrast gain',font=small,fill=(218,224,227))
  D.text((x+size[0]+12,H+180),'No visual substitution',font=small,fill=(218,224,227))
 f=p/('Bramwell-'+n+'-actual.jpg');card.save(f,quality=94,subsampling=0)
 m['actual_display_delta']={'pixels_gt_1_level':int((d>1).sum()),'pixels_gt_4_levels':int((d>4).sum()),'peak_display_delta':int(d.max()),'disabled_png_actual_rgb_equal':True,'primary_preview_sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
 (r/'evidence'/(n+'-optical.json')).write_text(json.dumps(m,indent=2)+'\n');print(n,m['actual_display_delta'])
 frames=sorted((p/(n+'-frames')).glob('*.png'));assert len(frames)==70
movie=p/'Bramwell-actual-paired-window-loop.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','10','-i',str(p/'street-frames/%03d.png'),'-framerate','10','-i',str(p/'detail-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
raw=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout;hashes=[v.split(',')[-1].strip()for v in raw.splitlines()if v and not v.startswith('#')];assert len(hashes)==70
(r/'evidence/motion-readback.json').write_text(json.dumps({'duration_s':7.,'fps':10,'decoded_frames':len(hashes),'decoded_distinct_frames':len(set(hashes)),'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'scope':'Actual source optical replay, two original geometry camera angles; purely decorative silent visual, not native GPU.'},indent=2)+'\n')
print('actual motion',len(hashes),len(set(hashes)))
