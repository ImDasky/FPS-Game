from pathlib import Path
import hashlib,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];q=r.parents[5];p=r/'previews';stock=r.parent.parent/'M-FLOATING_DUST-005/r1';f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';s=ImageFont.truetype(f,14);med=ImageFont.truetype(f,17);title=ImageFont.truetype(f,21)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();aliases={};patches={}
for n in ['crossing','oblique']:
 I=Image.open(p/f'{n}-clear.png').convert('RGB');D=Image.open(p/f'{n}-disabled.png').convert('RGB');A=Image.open(p/f'{n}-active.png').convert('RGB');N=Image.open(p/f'{n}-no-shadow-negative.png').convert('RGB');W,H=I.size;assert np.array_equal(np.asarray(I),np.asarray(D))
 old=stock/'previews'/f'{n}-clear.png'
 assert (p/f'{n}-clear.png').read_bytes()==(p/f'{n}-disabled.png').read_bytes()==old.read_bytes()
 for tag in ['clear','disabled']:aliases[f'previews/{n}-{tag}.png']={'same_bytes_as_retained':str(old.relative_to(q)),'bytes':old.stat().st_size,'sha256':sha(old)}
 a=p/f'{n}-active.png';z=p/f'{n}-no-shadow-negative.png';ar=np.asarray(A);nr=np.asarray(N);diff=np.any(ar!=nr,axis=2);assert diff.any()
 yy,xx=np.where(diff);box0=(int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1));pp=p/f'{n}-no-shadow-pixel-patch.png';N.crop(box0).save(pp);rest=A.copy();rest.paste(Image.open(pp),box0[:2]);assert np.array_equal(np.asarray(rest),nr)
 patches[n]={'scope':'Lossless actual no-shadow source proof pixel reconstruction from actual canonical active and true changed RGB patch. Full original encoded duplicate PNG not separately saved; original encoding SHA recorded, reconstructed decoded pixels exactly match.','canonical_active_path':str(a.relative_to(r)),'canonical_active_sha256':sha(a),'actual_no_shadow_patch_path':str(pp.relative_to(r)),'actual_patch_sha256':sha(pp),'decoded_RGB_patch_box_top_origin':list(box0),'actual_original_no_shadow_decoded_RGB_sha256':hashlib.sha256(nr.tobytes()).hexdigest(),'original_full_no_shadow_png_sha256':sha(z),'original_full_no_shadow_png_bytes':z.stat().st_size,'actual_exact_reconstructed_pixels':True,'changed_pixel_count':int(diff.sum())}
 m=json.loads((r/'evidence'/f'{n}-optical.json').read_text());x0,y0,x1,y1=m['actual']['roi_bottom_origin'];box=(max(0,x0-13),max(0,H-y1-13),min(W,x1+13),min(H,H-y0+13));cw,ch=box[2]-box[0],box[3]-box[1];scale=min(1.8,205/ch,330/cw);size=(round(cw*scale),round(ch*scale))
 C=Image.new('RGB',(2*W+24,H+size[1]+144),(22,26,30));g=ImageDraw.Draw(C)
 g.text((9,8),f'Merecross R1 · actual original Henshaw ground-skimming torn paper · {n}',font=title,fill='white')
 g.text((9,35),'Actual closed native paper geometry, registered real original ground and material source on exact stock camera. CPU source replay, not GPU.',font=s,fill=(208,215,219))
 g.text((9,54),'Passive art contact-shadow ray approximation from actual source geometry/daylight; purely decorative preauthored motion, no physics/gameplay.',font=s,fill=(208,215,219))
 for x,img,label in [(8,I,'Exact original clear / disabled'),(W+16,A,'Actual native paper CPU source proof')]:
  C.paste(img,(x,76));g.text((x,H+79),label,font=med,fill='white')
 for i,(img,label) in enumerate([(I,'Clear actual source crop'),(A,'Actual near-ground paper crop'),(N,'Same actual source, contact shadow off')]):
  x=12+i*(size[0]+35);C.paste(img.crop(box).resize(size,Image.Resampling.NEAREST),(x,H+109));g.text((x,H+size[1]+111),label,font=s,fill='white')
 g.text((12,H+size[1]+130),'Unamplified actual source pixels, nearest-neighbour crop enlargement. Original authentic concrete / limestone tactile crossing (not cobble).',font=s,fill='white')
 pi=p/f'Merecross-{n}-actual.jpg';C.save(pi,quality=86,subsampling=1)
 d=np.max(abs(np.asarray(I,int)-np.asarray(A,int)),2);sh=np.max(abs(np.asarray(N,int)-np.asarray(A,int)),2)
 m['actual_display_delta']={'pixels_gt_1_level':int((d>1).sum()),'pixels_gt_4_levels':int((d>4).sum()),'peak_display_delta':int(d.max()),'actual_contact_shadow_difference_pixels_gt4':int((sh>4).sum()),'primary_preview_sha256':sha(pi)}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(m,indent=2)+'\n');print(n,m['actual_display_delta'])
(r/'evidence/optical-exact-aliases.json').write_text(json.dumps({'scope':'Actual new clear/disabled source PNG byte identical retained prior original Quaymere stock source.','files':aliases},indent=2)+'\n')
(r/'evidence/actual-no-shadow-pixel-restores.json').write_text(json.dumps({'scope':'Canonical source shadow-negative decoded RGB pixel proof reconstructed losslessly from source active camera and small actual patch, not duplicated full encoded source stock PNG.','patches':patches},indent=2)+'\n')
movie=p/'Merecross-actual-source-one-shot.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','55/7','-i',str(p/'crossing-proof-frames/%03d.png'),'-framerate','55/7','-i',str(p/'oblique-proof-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','24','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
raw=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout;hs=[x.split(',')[-1].strip()for x in raw.splitlines()if x and not x.startswith('#')];assert len(hs)==33,len(hs)
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(movie)],capture_output=True,text=True,check=True).stdout)
(r/'evidence/motion-readback.json').write_text(json.dumps({'actual_decoded_frames':len(hs),'actual_decoded_distinct_frames':len(set(hs)),'actual_container_duration_s':dur,'actual_native_capture_sample_indices':list(range(0,129,4)),'sampled_source_proof_rate_fps':55/7,'sha256':sha(movie),'scope':'33 actual sampled native transforms from 129 actual native pose capture, both original source cameras with exact stock opaque geometry and source contact shadow art approximation. CPU sampled source proof, not GPU frame-rate. Silent.'},indent=2)+'\n')
print('actual decoded sampled motion',len(hs),len(set(hs)),dur,'primary bytes',sum(x.stat().st_size for x in p.glob('Merecross-*.jpg')))
