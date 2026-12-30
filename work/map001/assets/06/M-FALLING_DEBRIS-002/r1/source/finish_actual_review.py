"""Actual native source frame/camera comparison, exact PNG delta reconstruction, cropped source-motion preview."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import json,hashlib,numpy as np,sys,zlib,base64,subprocess
from restore_exact_camera_png import chunks,original_bytes_from_patch
r=Path(__file__).resolve().parents[1];p=r/'previews';w=Path(sys.argv[1]);stock=r.parent.parent/'M-EMBER-001/r1/previews';names=['street','side'];h=lambda b:hashlib.sha256(b).hexdigest()
def make_delta(A,B):
 a=chunks(A);b=chunks(B);assert [(t,v)for t,v in a if t!=b'IDAT']==[(t,v)for t,v in b if t!=b'IDAT']
 x=zlib.decompress(b''.join(v for t,v in a if t==b'IDAT'));y=zlib.decompress(b''.join(v for t,v in b if t==b'IDAT'));assert len(x)==len(y)
 ids=np.flatnonzero(np.frombuffer(x,'u1')!=np.frombuffer(y,'u1'));blocks=[]
 for g in np.split(ids,np.flatnonzero(np.diff(ids)>5)+1):
  if len(g):lo=int(g[0]);hi=int(g[-1])+1;blocks.append([lo,base64.b64encode(y[lo:hi]).decode()])
 v={'base_sha256':h(A),'exact_target_file_sha256':h(B),'actual_changed_scanline_runs':blocks,'encoded_original_bytes':len(B),'target_chunk_recipe':[len(v)if t==b'IDAT'else t.decode()for t,v in b],'differing_uncompressed_filtered_scanline_bytes':int(len(ids))}
 assert original_bytes_from_patch(A,v)==B;return v
def dump(q,v):q.write_text(json.dumps(v,indent=2)+'\n')
def load(q):return Image.open(q).convert('RGB')
data={};aliases={};records={}
for n in names:
 base=stock/f'{n}-clear.png';source=base.read_bytes();t=p/f'{n}-active.png';A=t.read_bytes();assert (p/f'{n}-clear.png').read_bytes()==(p/f'{n}-disabled.png').read_bytes()==source
 for k in ['clear','disabled']:aliases[f'previews/{n}-{k}.png']={'donor_canonical_path':'work/map001/assets/06/M-EMBER-001/r1/previews/'+base.name,'sha256':h(source),'bytes':len(source)}
 assert (p/f'{n}-no-depth-negative.png').read_bytes()==A;aliases[f'previews/{n}-no-depth-negative.png']={'same_revision_alias':f'previews/{n}-active.png','sha256':h(A),'bytes':len(A)}
 dp=p/f'{n}-exact-camera.pngdelta.json';dump(dp,make_delta(source,A))
 off,on=load(base),load(t);D=np.abs(np.asarray(off,dtype='i2')-np.asarray(on,dtype='i2')).max(-1);y,x=np.where(D>2);x0,y0,x1,y1=int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1);cx=(x0+x1)//2;cy=(y0+y1)//2
 data[n]=(off,on,[x0,y0,x1,y1],cx,cy)
 records[n]={'exact_active_full_png_sha256':h(A),'encoded_active_bytes':len(A),'donor_clear_sha256':h(source),'donor_canonical_path':'work/map001/assets/06/M-EMBER-001/r1/previews/'+base.name,'delta_path':str(dp.relative_to(r)),'actual_pixels_above_two_codes':int((D>2).sum()),'peak_rgb_code_delta':int(D.max()),'actual_minmax_image_bbox':[x0,y0,x1,y1], 'exact_full_encoded_reconstruction':True}
dump(r/'evidence/optical-exact-restore.json',{'source':'Actual original original CPU source camera pictures, actual native captured shape/UV/pose and original material sample; exact donor encoded clear/OFF aliases and compact exact filtered scanline changes restoring both entire active PNG encodings. No stock duplication. Runtime GPU, exact photometric parity and actual physical process not claimed.','aliases':aliases,'active_exact_restore':records})
font=lambda k:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',k)
clip=w/'clip';clip.mkdir(exist_ok=True)
centres={}
for n in names:
 off=np.asarray(data[n][0],dtype='i2');coords=[]
 for j in range(48):
  diff=np.abs(np.asarray(load(w/f'{n}-frames/{j:03}.png'),dtype='i2')-off).max(-1);Y,X=np.where(diff>2);coords.extend(zip(X.tolist(),Y.tolist()))
 x,y=zip(*coords);centres[n]=(int((min(x)+max(x))/2),int((min(y)+max(y))/2),max(170,max(x)-min(x)+32),max(180,max(y)-min(y)+26))
for i in range(48):
 canvas=Image.new('RGB',(720,390),(20,25,27));dr=ImageDraw.Draw(canvas)
 for k,n in enumerate(names):
  a=load(w/f'{n}-frames/{i:03}.png');x,y,ww,hh=centres[n];a=a.crop((x-ww//2,y-hh//2,x+(ww+1)//2,y+(hh+1)//2));a.thumbnail((360,362));factor=min(2.,360/a.width,360/a.height);a=a.resize((round(a.width*factor),round(a.height*factor)),Image.Resampling.NEAREST);canvas.paste(a,(k*360+(360-a.width)//2,25));dr.text((k*360+12,6),n.capitalize()+' actual source motion crop',font=font(12),fill=(226,230,220))
 canvas.save(clip/f'{i:03}.png')
mov=p/'Woodmere-R1-actual-source-motion.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','120/13','-i',str(clip/'%03d.png'),'-frames:v','48','-an','-c:v','libx264','-crf','13','-pix_fmt','yuv420p','-movflags','+faststart',str(mov)],check=True)
output=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(mov),'-f','framemd5','-'],text=True);hs=[x.rsplit(',',1)[-1].strip()for x in output.splitlines()if x and not x.startswith('#')];duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(mov)],text=True));assert len(hs)==48 and abs(duration-5.2)<.01 and len(set(hs))>15
dump(r/'evidence/motion-readback.json',{'actual_derived_native_pose_frames':48,'distinct_decoded_frames':len(set(hs)),'duration_seconds':duration,'sha256':h(mov.read_bytes()),'scope':'Actual native 48 captured poses replayed over exact original CPU source cameras, fixed crops. No native GPU, actual material failure or physics model or runtime frame rate.'})
print('actual paired pixels',records,'movie',mov.stat().st_size)
