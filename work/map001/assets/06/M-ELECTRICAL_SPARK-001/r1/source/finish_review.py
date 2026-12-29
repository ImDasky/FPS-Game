from pathlib import Path
import hashlib,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];q=r.parents[5];p=r/'previews';old=r.parent.parent/'M-FIRE-001/r1';f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';s=ImageFont.truetype(f,14);med=ImageFont.truetype(f,17);title=ImageFont.truetype(f,21)
aliases={}
for n in ['interior','street']:
 I=Image.open(p/f'{n}-clear.png').convert('RGB');A=Image.open(p/f'{n}-active.png').convert('RGB');D=Image.open(p/f'{n}-disabled.png').convert('RGB');N=Image.open(p/f'{n}-no-depth-negative.png').convert('RGB')
 W,H=I.size;assert np.array_equal(np.asarray(I),np.asarray(D));z=old/'previews'/f'{n}-clear.png'
 assert (p/f'{n}-clear.png').read_bytes()==(p/f'{n}-disabled.png').read_bytes()==z.read_bytes()
 for k in ['clear','disabled']:aliases[f'previews/{n}-{k}.png']={'same_bytes_as_retained':str(z.relative_to(q)),'bytes':z.stat().st_size,'sha256':hashlib.sha256(z.read_bytes()).hexdigest()}
 a=p/f'{n}-active.png';z=p/f'{n}-no-depth-negative.png'
 if a.read_bytes()==z.read_bytes():aliases[f'previews/{n}-no-depth-negative.png']={'same_bytes_as_new_active':str(a.relative_to(r)),'bytes':a.stat().st_size,'sha256':hashlib.sha256(a.read_bytes()).hexdigest()}
 m=json.loads((r/'evidence'/f'{n}-optical.json').read_text());x0,y0,x1,y1=m['actual']['roi_bottom_origin'];box=(max(0,x0-18),max(0,H-y1-18),min(W,x1+22),min(H,H-y0+20));cw,ch=box[2]-box[0],box[3]-box[1]
 scale=min(2.4,220/ch,290/cw);size=(round(cw*scale),round(ch*scale))
 C=Image.new('RGB',(2*W+24,H+size[1]+144),(22,26,30));g=ImageDraw.Draw(C)
 g.text((9,8),f'Ravensill R1 · actual original inert window-pull ornamental glints · {n}',font=title,fill='white')
 g.text((9,35),'Actual native closed art meshes and original Holbeck opaque/glass source camera. CPU source replay, not native GPU.',font=s,fill=(208,215,219))
 g.text((9,54),'Pure ornamental local art only: no actual electrical/ignition, heat, light source, gameplay, equipment or collision.',font=s,fill=(208,215,219))
 for x,img,label in [(8,I,'Exact clear original / disabled'),(W+16,A,'Same source camera, art active')]:
  C.paste(img,(x,76));g.text((x,H+79),label,font=med,fill='white')
 for i,(img,label) in enumerate([(I,'Exact clear source crop'),(A,'Actual active crop'),(N,'Wrong opaque-depth bypass control')]):
  x=12+i*(size[0]+40);C.paste(img.crop(box).resize(size,Image.Resampling.NEAREST),(x,H+109));g.text((x,H+size[1]+111),label,font=s,fill='white')
 g.text((12,H+size[1]+130),'Unamplified source pixel crops, nearest-neighbour resize only. Street view applies original actual pane depth plus source art transmission approximation.',font=s,fill='white')
 path=p/f'Ravensill-{n}-actual.jpg';C.save(path,quality=89,subsampling=1)
 d=np.max(abs(np.asarray(I,int)-np.asarray(A,int)),2);negative=np.max(abs(np.asarray(N,int)-np.asarray(A,int)),2)
 m['actual_display_delta']={'pixels_gt_1_level':int((d>1).sum()),'pixels_gt_4_levels':int((d>4).sum()),'peak_display_delta':int(d.max()),'actual_wrong_depth_changed_pixels_gt_4':int((negative>4).sum()),'primary_preview_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(m,indent=2)+'\n');print(n,m['actual_display_delta'])
(r/'evidence/optical-exact-aliases.json').write_text(json.dumps({'scope':'Actual newly replayed clear/disabled byte identical retained original source. Interior no-depth identical if no original foreground opaque surface in chosen view. Street wrong-depth remains unique actual negative proof.','files':aliases},indent=2)+'\n')
movie=p/'Ravensill-actual-ornamental-one-shot.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','30','-i',str(p/'interior-frames/%03d.png'),'-framerate','30','-i',str(p/'street-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','23','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
raw=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout;hs=[x.split(',')[-1].strip()for x in raw.splitlines()if x and not x.startswith('#')];assert len(hs)==36
(r/'evidence/motion-readback.json').write_text(json.dumps({'actual_decoded_frames':len(hs),'actual_decoded_distinct_frames':len(set(hs)),'duration_s':1.2,'fps':30,'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'scope':'Actual native geometry/pose/alpha and original source optical diagnostics, no native GPU, actual electrical process or audio.'},indent=2)+'\n')
print('decoded actual motion',len(hs),len(set(hs)),'preview bytes',sum(x.stat().st_size for x in p.glob('Ravensill-*.jpg')))
