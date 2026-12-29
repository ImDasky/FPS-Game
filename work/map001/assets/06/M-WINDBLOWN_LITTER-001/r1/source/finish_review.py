from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib,numpy as np,subprocess
r=Path(__file__).resolve().parents[1];p=r/'previews';q=r.parents[5]
f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';s=ImageFont.truetype(f,14);med=ImageFont.truetype(f,17);title=ImageFont.truetype(f,20)
aliases={}
old=r.parent.parent/'M-DESTRUCTION_DUST-001/r1'
for n in ['street','side']:
 I=Image.open(p/(n+'-clear.png')).convert('RGB');A=Image.open(p/(n+'-active.png')).convert('RGB');D=Image.open(p/(n+'-disabled.png')).convert('RGB');E=Image.open(p/(n+'-earlier.png')).convert('RGB')
 W,H=I.size;assert np.array_equal(np.asarray(I),np.asarray(D))
 stock=old/'previews'/(n+'-clear.png');assert (p/(n+'-clear.png')).read_bytes()==(p/(n+'-disabled.png')).read_bytes()==stock.read_bytes()
 for k in ['clear','disabled']:aliases[f'previews/{n}-{k}.png']={'same_bytes_as_retained':str(stock.relative_to(q)),'bytes':stock.stat().st_size,'sha256':hashlib.sha256(stock.read_bytes()).hexdigest()}
 dd=p/(n+'-no-depth-negative.png');a=p/(n+'-active.png')
 if dd.read_bytes()==a.read_bytes():aliases[f'previews/{n}-no-depth-negative.png']={'same_bytes_as_new_active':str(a.relative_to(r)),'bytes':a.stat().st_size,'sha256':hashlib.sha256(a.read_bytes()).hexdigest()}
 m=json.loads((r/'evidence'/f'{n}-optical.json').read_text())
 x0,y0,x1,y1=m['selected']['roi_bottom_origin'];box=(max(0,x0-12),max(0,H-y1-12),min(W,x1+12),min(H,H-y0+12));cw,ch=box[2]-box[0],box[3]-box[1]
 scale=min(1.5,174/ch,385/cw);size=(round(cw*scale),round(ch*scale))
 card=Image.new('RGB',(2*W+24,H+size[1]+144),(22,26,30));g=ImageDraw.Draw(card)
 g.text((9,8),'Harrowby R1 · original folded paper and dry-leaf game art · '+n,font=title,fill='white')
 g.text((9,35),'Actual captured native closed meshes and transforms over original Wicklow PBR source camera. CPU source replay, not native GPU.',font=s,fill=(208,215,219))
 g.text((9,54),'Purely decorative artist keyframes; no physics, wind simulation, collision, gameplay, light or audio.',font=s,fill=(208,215,219))
 for left,img,label in [(8,I,'Exact original clear / disabled'),(W+16,A,'Actual source art active')]:
  card.paste(img,(left,76));g.text((left,H+79),label,font=med,fill='white')
 for i,(img,label) in enumerate([(I,'Clear actual source crop'),(A,'Matched actual active crop'),(E,'Earlier actual source pose (same crop)')]):
  x=12+i*(size[0]+36);card.paste(img.crop(box).resize(size,Image.Resampling.NEAREST),(x,H+109));g.text((x,H+size[1]+111),label,font=s,fill='white')
 g.text((12,H+size[1]+130),'Unamplified original-pixel crops, nearest-neighbour resize only.',font=s,fill='white')
 pi=p/f'Harrowby-{n}-actual.jpg';card.save(pi,quality=90,subsampling=1)
 d=np.max(abs(np.array(I,int)-np.array(A,int)),2)
 m['actual_display_delta']={'pixels_gt_1_level':int((d>1).sum()),'pixels_gt_4_levels':int((d>4).sum()),'peak_display_delta':int(d.max()),'primary_preview_sha256':hashlib.sha256(pi.read_bytes()).hexdigest()}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(m,indent=2)+'\n');print(n,m['actual_display_delta'])
(r/'evidence/optical-exact-aliases.json').write_text(json.dumps({'scope':'Exact actual clear/disabled replay PNG matches retained original source asset; no-depth image identical to active if no foreground hit in that view. Actual separate opaque depth negatives supplied.','files':aliases},indent=2)+'\n')
movie=p/'Harrowby-actual-native-source-one-shot.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','10','-i',str(p/'street-frames/%03d.png'),'-framerate','10','-i',str(p/'side-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','22','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
raw=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout;hashes=[x.split(',')[-1].strip()for x in raw.splitlines()if x and not x.startswith('#')];assert len(hashes)==36
(r/'evidence/motion-readback.json').write_text(json.dumps({'duration_s':3.6,'fps':10,'actual_decoded_frames':len(hashes),'actual_decoded_distinct_frames':len(set(hashes)),'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'scope':'Actual captured native shape/transform/opacity CPU source camera replay; no GPU, no audio, no real wind.'},indent=2)+'\n')
print('native motion decoded ',len(hashes),len(set(hashes)),'preview bytes',sum(x.stat().st_size for x in p.glob('Harrowby-*.jpg')))
