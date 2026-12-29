from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib,numpy as np,subprocess
r=Path(__file__).resolve().parents[1];p=r/'previews';q=r.parents[5];b=r.parent/'r1';stock=r.parent.parent/'M-DESTRUCTION_DUST-001/r1'
f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';s=ImageFont.truetype(f,14);med=ImageFont.truetype(f,17);t=ImageFont.truetype(f,21)
aliases={}
for n in ['street','side']:
 I=Image.open(p/(n+'-clear.png')).convert('RGB');D=Image.open(p/(n+'-disabled.png')).convert('RGB');R=Image.open(b/'previews'/f'{n}-active.png').convert('RGB');A=Image.open(p/f'{n}-active.png').convert('RGB')
 W,H=I.size;assert np.array_equal(np.asarray(I),np.asarray(D))
 z=stock/'previews'/f'{n}-clear.png';assert (p/f'{n}-clear.png').read_bytes()==(p/f'{n}-disabled.png').read_bytes()==z.read_bytes()
 for k in ['clear','disabled']:aliases[f'previews/{n}-{k}.png']={'same_bytes_as_retained':str(z.relative_to(q)),'bytes':z.stat().st_size,'sha256':hashlib.sha256(z.read_bytes()).hexdigest()}
 z=p/f'{n}-no-depth-negative.png';a=p/f'{n}-active.png'
 if z.read_bytes()==a.read_bytes():aliases[f'previews/{n}-no-depth-negative.png']={'same_bytes_as_new_active':str(a.relative_to(r)),'bytes':a.stat().st_size,'sha256':hashlib.sha256(a.read_bytes()).hexdigest()}
 m=json.loads((r/'evidence'/f'{n}-optical.json').read_text());old=json.loads((b/'evidence'/f'{n}-optical.json').read_text());assert m['selected_frame']==old['selected_frame']
 B=[m['selected']['roi_bottom_origin'],old['selected']['roi_bottom_origin']];x0=min(z[0]for z in B);y0=min(z[1]for z in B);x1=max(z[2]for z in B);y1=max(z[3]for z in B)
 box=(max(0,x0-10),max(0,H-y1-10),min(W,x1+10),min(H,H-y0+10));cw,ch=box[2]-box[0],box[3]-box[1]
 scale=min(1.5,176/ch,380/cw);size=(round(cw*scale),round(ch*scale))
 C=Image.new('RGB',(2*W+24,H+size[1]+144),(22,26,30));g=ImageDraw.Draw(C)
 g.text((9,8),f'Harrowby · same actual {n} camera and native pose · R1 → corrected R2b',font=t,fill='white')
 g.text((9,35),'Actual captured native folded geometry and source-map ray replay over identical original Wicklow camera and source. Not native GPU.',font=s,fill=(208,215,219))
 g.text((9,54),'Local artistic motion, original receiver, world transforms, tints and alpha unchanged; geometry and material art revised.',font=s,fill=(208,215,219))
 for x,img,label in [(8,R,'R1 actual source art'),(W+16,A,'R2b actual source art, same pose')]:
  C.paste(img,(x,76));g.text((x,H+79),label,font=med,fill='white')
 for i,(img,label) in enumerate([(I,'Exact clear original'),(R,'R1 actual matched crop'),(A,'R2b actual matched crop')]):
  x=12+i*(size[0]+38);C.paste(img.crop(box).resize(size,Image.Resampling.NEAREST),(x,H+109));g.text((x,H+size[1]+111),label,font=s,fill='white')
 g.text((12,H+size[1]+130),'Actual unchanged camera-pixel crops, nearest-neighbour resize only; R1 5× vs R2b 4× source supersampling.',font=s,fill='white')
 pi=p/f'Harrowby-R2b-{n}-actual.jpg';C.save(pi,quality=89,subsampling=1)
 d=np.max(abs(np.asarray(I,int)-np.asarray(A,int)),2);x=np.max(abs(np.asarray(R,int)-np.asarray(A,int)),2)
 m['actual_display_delta']={'pixels_gt_1_level':int((d>1).sum()),'pixels_gt_4_levels':int((d>4).sum()),'peak_display_delta':int(d.max()),'same_exact_prior_pose_pixels_delta_gt_4':int((x>4).sum()),'primary_preview_sha256':hashlib.sha256(pi.read_bytes()).hexdigest(),'source_sampling_scope':'R2b 4x proof, R1 5x proof; identical original source camera and native pose, raw ray counts are not directly comparable.'}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(m,indent=2)+'\n');print(n,m['actual_display_delta'])
(r/'evidence/optical-exact-aliases.json').write_text(json.dumps({'scope':'Actual exact clear/disabled PNG bytes matched retained original source. Unobstructed normal source views may have no-depth image equal to active; independent actual source opaque negatives supplied separately.','files':aliases},indent=2)+'\n')
movie=p/'Harrowby-R2b-actual-source-one-shot.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','10','-i',str(p/'street-frames/%03d.png'),'-framerate','10','-i',str(p/'side-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','23','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
raw=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout;hs=[x.split(',')[-1].strip()for x in raw.splitlines()if x and not x.startswith('#')];assert len(hs)==36
(r/'evidence/motion-readback.json').write_text(json.dumps({'duration_s':3.6,'fps':10,'actual_decoded_frames':len(hs),'actual_decoded_distinct_frames':len(set(hs)),'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'scope':'Same captured native motion/phase as earlier R1, new native mesh and actual original source maps over actual source frames. CPU preview not GPU. Silent.','canonical_evidence_note':'Actual selected camera source PNGs, close native shape evidence, source scripts and actual decoded motion stored. Per-frame and intermediate scratch PNGs are reproducible from exact durable native raw capture and retained original source; not separately duplicated.'},indent=2)+'\n')
print('motion actual',len(hs),len(set(hs)))
