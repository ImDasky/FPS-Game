"""Finish matched camera images using REAL captured source-pose samples and exact earlier original CPU donor.
Usage: python finish_optical_evidence.py donor-r11-previews optics/replay-source.json work-directory
The display color for the native unshaded art is a linear-sRGB approximation; never describe as Godot realtime pixels.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json,base64,numpy as np,sys,zlib,struct,subprocess,io
from restore_exact_camera_png import chunks,wrap_chunks,original_bytes_from_patch
r=Path(__file__).resolve().parents[1];out=r/'previews';inputs=Path(sys.argv[1]);src=Path(sys.argv[2]);W=Path(sys.argv[3]);W.mkdir(parents=True,exist_ok=True)
h=lambda b:hashlib.sha256(b).hexdigest(); data=json.loads(src.read_text());names=list(data['cameras']);pins=json.loads((r/'source/original-host-custody.json').read_text())['exact_prior_camera_files']
def save(p,j):p.write_text(json.dumps(j,indent=2)+'\n')
basebytes={n:(inputs/(n+'.png')).read_bytes()for n in names};base={n:np.asarray(Image.open(io.BytesIO(b)).convert('RGBA')).copy()for n,b in basebytes.items()}
for n,b in basebytes.items():assert h(b)==pins[n+'.png']['sha256']
def lin(v):return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def code(v):return np.round(np.clip(np.where(v<=.0031308,12.92*v,1.055*np.maximum(v,0)**(1/2.4)-.055),0,1)*255).astype('u1')
def composite(n,s):
 I=base[n].copy();H=I.shape[0]
 for x,y,pr,pg,pb,a in s:
  yi=H-1-y;I[yi,x,:3]=code(lin(I[yi,x,:3]/255.)*(1.-a)+np.array([pr,pg,pb]))
 return I
def paeth(a,b,c):
 p=a+b-c;pa=np.abs(p-a);pb=np.abs(p-b);pc=np.abs(p-c);return np.where((pa<=pb)&(pa<=pc),a,np.where(pb<=pc,b,c))
def encode_original_filters(src,I):
 parts=chunks(src);data=b''.join(b for t,b in parts if t==b'IDAT');raw=zlib.decompress(data);oldh=np.frombuffer(raw,dtype='u1').reshape(I.shape[0],I.shape[1]*4+1);rows=I.astype('i4').reshape(I.shape[0],-1);new=np.zeros_like(oldh);new[:,0]=oldh[:,0]
 zero=np.zeros(4,'i4');prev=np.zeros(rows.shape[1],'i4')
 for j,row in enumerate(rows):
  filt=int(oldh[j,0]);left=np.concatenate([zero,row[:-4]]);up=prev;up_left=np.concatenate([zero,prev[:-4]])
  val=row if filt==0 else row-left if filt==1 else row-up if filt==2 else row-((left+up)//2) if filt==3 else row-paeth(left,up,up_left)
  new[j,1:]=(val%256).astype('u1');prev=row
 packed=zlib.compress(new.tobytes(),1);key=[]
 for i in range(0,len(packed),8192):key.append((b'IDAT',packed[i:i+8192]))
 output=[];done=False
 for t,b in parts:
  if t==b'IDAT':
   if not done:output.extend(key);done=True
  else:output.append((t,b))
 b=wrap_chunks(output);assert np.array_equal(np.asarray(Image.open(io.BytesIO(b)).convert('RGBA')),I)
 return b,new.tobytes()
def delta(src,targ,B):
 p=chunks(src);q=chunks(targ);A=zlib.decompress(b''.join(b for t,b in p if t==b'IDAT'));assert len(A)==len(B)
 idx=np.flatnonzero(np.frombuffer(A,'u1')!=np.frombuffer(B,'u1'));groups=np.split(idx,np.flatnonzero(np.diff(idx)>5)+1);blocks=[]
 for g in groups:
  if len(g):lo=int(g[0]);hi=int(g[-1])+1;blocks.append([lo,base64.b64encode(B[lo:hi]).decode('ascii')])
 rec={'base_sha256':h(src),'exact_target_file_sha256':h(targ),'actual_changed_scanline_runs':blocks,'target_chunk_recipe':[len(b)if t==b'IDAT'else t.decode()for t,b in q],'encoded_original_bytes':len(targ),'differing_uncompressed_filtered_scanline_bytes':len(idx)}
 assert original_bytes_from_patch(src,rec)==targ;return rec
stats=[]
for i,fr in enumerate(data['frames']):
 row={}
 for n in names:
  I=composite(n,fr[n]['actual_alpha_samples']);d=np.abs(I[:,:,:3].astype('i2')-base[n][:,:,:3].astype('i2')).max(-1);row[n]={'pixels_changed':int((d>0).sum()),'codes_over_two_total':int(np.maximum(d-2,0).sum()),'peak':int(d.max())}
 stats.append(row)
score=lambda i:min(stats[i][n]['codes_over_two_total']for n in names)
ix=json.loads((r.parent/'r1/evidence/optical-exact-replay.json').read_text())['selected_common_native_frame'];assert score(ix)>0;meta={};active={};settings={};aliases={}
for n in names:
 I=composite(n,data['frames'][ix][n]['actual_alpha_samples']);active[n]=Image.fromarray(I).convert('RGB');d=np.abs(I[:,:,:3].astype('i2')-base[n][:,:,:3].astype('i2')).max(-1);yy,xx=np.where(d>2);bi,bj=np.unravel_index(np.argmax(d),d.shape)
 body,B=encode_original_filters(basebytes[n],I);pf=out/(n+'-active.png');pf.write_bytes(body);dp=out/(n+'-exact-camera.pngdelta.json');save(dp,delta(basebytes[n],body,B))
 compare=composite(n,data['frames'][ix][n]['wrong_depth_samples']);assert np.array_equal(compare,I)
 assert np.array_equal(base[n],composite(n,[]))
 for fn in [0,47]:assert np.array_equal(base[n],composite(n,data['frames'][fn][n]['actual_alpha_samples']))
 a=data['frames'][ix][n]['actual_meta'];b=data['frames'][ix][n]['no_depth_meta']
 settings[n]={'active_sha256':h(body),'active_bytes':len(body),'donor_base_sha256':h(basebytes[n]),'donor_base_name':n+'.png','delta_path':str(dp.relative_to(r)),'exact_reconstruction':True,'actual_unchanged_OFF':True,'actual_unchanged_start_end':True,'same_visible_pixels_wrong_depth_and_correct_this_camera':True,'actual_active_source_metadata':a,'raw_pixel_diffs':stats[ix][n],'actual_changed_region_xyxy':[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)],'max_display_pixel_xy':[int(bj),int(bi)]}
 meta[n]=(int(bj),int(bi),int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max()))
save(r/'evidence/optical-exact-replay.json',{'scope':'Exact retained original source PNG (prior genuine CPU render) plus actual Godot source-derived projected mesh triangle, UV and material samples. Native unshaded tint display-composited with linear sRGB approximation, not native GPU. Both full active PNG encodings reproducible byte-for-byte from existing retained original PNG plus compact exact filtered scanline differences. Disabled and near/late endpoints exactly original pixels; camera no-depth equivalence scoped, separate actual opposite wall occlusion proof.', 'selected_common_native_frame':ix,'selection':'Exactly the retained R1 selected common native frame, same receiver and camera/exposure, not a new best frame.','cameras':settings,'all_real_frames_difference_stats':stats,'actual_source_receiver_triangles':data['original_native_triangles'],'actual_behind_wall_opaque_negatives':data['actual_wrong_depth_behind_wall_negatives'],'eligible_opaque':sum(x[0]for x in data['actual_wrong_depth_behind_wall_negatives']),'blocked_opaque':sum(x[1]for x in data['actual_wrong_depth_behind_wall_negatives']),'actual_scene_source_capture_sha256':data['original_native_receiver_manifest_sha256'],'raw_source_replay_sha256':h(src.read_bytes())})

font=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
canvas=Image.new('RGB',(1170,930),(19,25,28));D=ImageDraw.Draw(canvas)
def put(x,y,t,s=15,c=(205,209,208)):D.text((x,y),t,font=font(s),fill=c)
put(18,12,'TARNWICK / thinner irregular glints',28,(242,240,232));put(20,52,'Exact same native phase, original passive fixture, source camera and exposure. No generated concept or native GPU claim.',16)
old_p=r.parent/'r1/previews';prior_meta=json.loads((r.parent/'r1/evidence/optical-exact-replay.json').read_text())
n=names[0];x,y,x0,y0,x1,y1=meta[n];rr=[x0,y0,x1,y1];oldroi=prior_meta['cameras'][n]['actual_changed_region_xyxy'];box=(min(rr[0],oldroi[0])-13,min(rr[1],oldroi[1])-13,max(rr[2],oldroi[2])+13,max(rr[3],oldroi[3])+13)
def all_imgs(n):
 return [Image.fromarray(base[n]).convert('RGB'),Image.open(old_p/(n+'-active.png')).convert('RGB'),active[n]]
for j,(I,label)in enumerate(zip(all_imgs(n),['OFF / original','R1 / broad stars','R2 / tapered slivers'])):
 pic=I.copy();dr=ImageDraw.Draw(pic);dr.rectangle(box,outline=(200,222,228),width=2);pic.thumbnail((376,338));canvas.paste(pic,(8+389*j,85));put(16+389*j,90,label,16,(252,250,245))
put(20,437,'Actual matched crops below (3× source pixels). The prior white diamond and cross are intentionally removed.',15)
for j,n in enumerate(names):
 x,y,x0,y0,x1,y1=meta[n];oldroi=prior_meta['cameras'][n]['actual_changed_region_xyxy'];cx=(min(x0,oldroi[0])+max(x1,oldroi[2]))//2;cy=(min(y0,oldroi[1])+max(y1,oldroi[3]))//2
 yy=485+222*j;put(20,yy-24,('Player-eye inspection'if j==0 else 'Close inspection'),16,(232,234,229))
 for k,(im,tag)in enumerate(zip(all_imgs(n),['OFF','R1','R2'])):
  crop=im.crop((cx-62,cy-31,cx+62,cy+31)).resize((372,186),Image.Resampling.NEAREST);canvas.paste(crop,(12+389*k,yy));put(17+389*k,yy+3,tag,13,(255,254,251))
put(20,909,'CPU source-camera visual comparison. Hardware-rendered appearance, native sorting and full visual quality are unverified.',14)
primary=out/'Tarnwick-R2-actual-matched-before-after.jpg';canvas.save(primary,quality=91,subsampling=0,optimize=True)
frame_dir=W/'clip';frame_dir.mkdir(exist_ok=True)
for i,f in enumerate(data['frames']):
 panel=Image.new('RGB',(720,220),(19,25,28));dr=ImageDraw.Draw(panel)
 for k,n in enumerate(names):
  I=Image.fromarray(composite(n,f[n]['actual_alpha_samples'])).convert('RGB');allxy=[(x,base[n].shape[0]-1-y)for fr in data['frames']for x,y,*_ in fr[n]['actual_alpha_samples']];hx=max(x for x,y in allxy);lx=min(x for x,y in allxy);hy=max(y for x,y in allxy);ly=min(y for x,y in allxy);cx=(hx+lx)//2;cy=(hy+ly)//2
  panel.paste(I.crop((cx-90,cy-49,cx+90,cy+49)).resize((360,196),Image.Resampling.NEAREST),(k*360,24));dr.text((k*360+7,3),('Player-eye source 2x'if k==0 else 'Close source 2x'),font=font(13),fill=(238,239,234))
 panel.save(frame_dir/f'{i:03d}.png')
clip=out/'Tarnwick-R2-native-source-motion.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','160/9','-i',str(frame_dir/'%03d.png'),'-frames:v','48','-an','-c:v','libx264','-crf','13','-pix_fmt','yuv420p','-movflags','+faststart',str(clip)],check=True)
md=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(clip),'-f','framemd5','-'],text=True);hashes=[x.rsplit(',',1)[-1].strip()for x in md.splitlines()if x and not x.startswith('#')];dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(clip)],text=True));assert len(hashes)==48 and len(set(hashes))>12 and abs(dur-2.7)<.01
save(r/'evidence/motion-readback.json',{'source':'Exact original source screenshots and actual 48 captured native transforms/tints, sampled at source review frames. Not live game GPU video.','sha256':h(clip.read_bytes()),'decoded_frames':48,'distinct_decoded_frames':len(set(hashes)),'duration_s':dur})
print('Actual selected frame',ix,stats[ix],'preview',primary.stat().st_size,'movie',clip.stat().st_size,flush=True)
