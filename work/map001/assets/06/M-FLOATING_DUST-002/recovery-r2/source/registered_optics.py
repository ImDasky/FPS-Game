"""Compose actual Venn retained native triangle/transform submissions over fixed original-source CPU plates.
Usage: python3 registered_optics.py path-to-study path-to-output. diagnostic alpha, not game/GPU pixels."""
from pathlib import Path
import sys,json,hashlib,math,subprocess
import numpy as np
from PIL import Image,ImageFont,ImageDraw
study,out=map(Path,sys.argv[1:3]);out.mkdir(exist_ok=True,parents=True)
data=json.loads((study/'actual-submission.json').read_text());registered=json.loads((study/'plates-and-provenance.json').read_text());H,W=registered['h'],registered['w']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plate={k:np.load(study/(k+'-linear.npy')).astype(np.float64) for k in registered['views']}
fams=[np.array(a) for a in data['families_flat_triangles']]
def sRGB(a):
 a=np.maximum(a,0);return np.clip(np.rint(255*np.where(a<=.0031308,12.92*a,1.055*np.power(a,1/2.4)-.055)),0,255).astype(np.uint8)
def label(d,x,y,s,font=16,bold=False):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',font)
 d.text((x,y),s,font=f,fill=(226,233,238),stroke_width=0)
def raster_one(verts,clip):
 pts=np.column_stack([verts[:,0],-verts[:,2],verts[:,1],np.ones(len(verts))])@clip.T
 if pts[:,3].max()<=.02:return None
 # None of these tiny shapes actually spans the clipping plane.
 assert pts[:,3].min()>.02
 p=pts[:,:2]/pts[:,3,None];p[:,0]=(p[:,0]+1)*.5*W;p[:,1]=(1-p[:,1])*.5*H
 a=np.maximum(np.floor(p.min(0)).astype(int),[0,0]);b=np.minimum(np.ceil(p.max(0)).astype(int),[W,H])
 if min(b-a)<=0:return None
 # A single physical particle layer per coverage sample (admitted optical model, not renderer parity).
 # 24x24 analytic subpixel binary samples. A union handles both sides of a closed folded shape only once.
 fac=24;ww,hh=b-a
 xx,yy=np.meshgrid((np.arange(ww*fac)+.5)/fac+a[0],(np.arange(hh*fac)+.5)/fac+a[1]);mask=np.zeros_like(xx,dtype=bool)
 for t in p.reshape((-1,3,2)):
  x1,y1=t[0];x2,y2=t[1];x3,y3=t[2];d=(y2-y3)*(x1-x3)+(x3-x2)*(y1-y3)
  if abs(d)<1e-12:continue
  aa=((y2-y3)*(xx-x3)+(x3-x2)*(yy-y3))/d;bb=((y3-y1)*(xx-x3)+(x1-x3)*(yy-y3))/d
  mask|=(aa>=0)&(bb>=0)&(aa+bb<=1)
 coverage=mask.reshape(hh,fac,ww,fac).mean(axis=(1,3));return (a,b,coverage,p.mean(0).tolist())
def make(v,k):
 src=plate[v];res=src.copy();mode=data['frames'][k]['instances'];pose=registered['views'][v];clip=np.array(pose['blender_clip']);camera=np.array(pose['camera']);centers={};areas={};capt=[]
 for i,(T,col) in enumerate(mode):
  pos=np.array(T[3]);world=fams[i%3]@np.array(T[:3])+pos
  # Actual measured original assembly bounds leave this whole convex room interval clear:
  # front z>=0, rear cabinet z<=-3.8419, ceiling y>=4. Thus camera-to-geometry rays do not cross a receiver.
  assert -.001>world[:,2].max() and world[:,2].min()>-3.84 and world[:,1].max()<3.99
  assert -3.84<camera[2]<-.001 and camera[1]<3.99
  capt.append((float(np.linalg.norm(camera-pos)),i,col,world))
 for d,i,c,world in sorted(capt,reverse=True,key=lambda x:x[0]):
  rr=raster_one(world,clip)
  if rr is None:continue
  a,b,aa,m=rr
  if not aa.any():continue
  centers[i]=m;areas[i]=float(aa.sum());patch=res[a[1]:b[1],a[0]:b[0]];weight=aa[...,None]*c[3]
  patch[:]=patch*(1.-weight)+np.array(c[:3])*weight
 return sRGB(res),centers,areas
def dec(a):return Image.fromarray(a,'RGB')
def zindex(im,center,size,scale):
 cx,cy=map(lambda x:int(round(x)),center);x=max(0,min(W-size,cx-size//2));y=max(0,min(H-size,cy-size//2));return im.crop((x,y,x+size,y+size)).resize((size*scale,size*scale),Image.Resampling.NEAREST),(x,y,size)
base={k:sRGB(v)for k,v in plate.items()};off={k:dec(a)for k,a in base.items()};metrics={};witness={};cent={}
for name in registered['views']:
 a,c,h=make(name,0);d=np.abs(a.astype(int)-base[name].astype(int)).max(axis=2);metrics[name]={'visible_of_12':len(h),'max_abs_srgb_code_delta_first_frame':int(d.max()),'pixels_any_srgb_change':int((d>0).sum()),'pixels_delta_at_least_3':int((d>=3).sum()),'per_particle_projected_pixel_area':h};iid=max(h,key=h.get);cent[name]=c[iid];witness[name]=dec(a)
 # Store lossless displayed-code frames because the feature can be only 1–3 display codes at a distance.
 off[name].save(out/(name+'-off.webp'),lossless=True,method=5);witness[name].save(out/(name+'-on.webp'),lossless=True,method=5)
 assert np.array_equal(a,np.array(Image.open(out/(name+'-on.webp'))))
pair=Image.new('RGB',(1000,732),(24,30,35));d=ImageDraw.Draw(pair)
label(d,24,14,'VENN   /   DUST INSIDE A FIXED WORKSHOP WINDOW',23,True)
label(d,24,50,'Original 4 m bay, 1.62 m eye. Source-geometry inspection; not a Godot GPU screenshot.',16)
for j,n in enumerate(['outward','inward']):
 x=18+j*490;y=90;small=witness[n].resize((472,273),Image.Resampling.LANCZOS);pair.paste(small,(x,y))
 label(d,x,y+280,('A   Toward the sealed glazing' if j==0 else 'B   Looking back into the room'),16,True)
 label(d,x,y+307,'Unmarked, full field. Smallest motes can be subpixel.',14)
 # Enlargements compare the same exact pixels, with and without, not an independently reframed camera.
 size=56;zoom=4;i0,rect=zindex(off[n],cent[n],size,zoom);i1,_=zindex(witness[n],cent[n],size,zoom)
 pair.paste(i0,(x,449));pair.paste(i1,(x+241,449));label(d,x,420,'OFF  /  x4 native pixel crop',14);label(d,x+241,420,'ON  /  same 56px crop',14)
 metrics[n]['first_control_crop_xywh']=[rect[0],rect[1],rect[2],rect[2]]
label(d,24,689,'Identical camera, material and light. No enlargement or brightening of the actual particles.',15)
pair.save(out/'Venn-fixed-glazing-inspection.webp',quality=94,method=6)
# Actual 12 s sampling, with room view and fixed nearest-feature crop included so movement can be seen.
# The image view is not tracked or recentered for movement. Retain identical physical size every frame.
writer=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','896x518','-framerate','5','-i','-','-an','-vcodec','libx264','-threads','2','-preset','fast','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'Venn-native-motion-study.mp4')],stdin=subprocess.PIPE)
summary=[];hashes=set()
for k,frame in enumerate(data['frames']):
 arr,c,area=make('inward',k);diff=np.abs(arr.astype(int)-base['inward'].astype(int)).max(axis=2);im=dec(arr);movie=Image.new('RGB',(896,518),(23,29,33));dm=ImageDraw.Draw(movie)
 movie.paste(im.resize((582,336),Image.Resampling.LANCZOS),(12,78));detail,_=zindex(im,cent['inward'],66,4);movie.paste(detail,(617,109))
 label(dm,12,13,'VENN  /  INWARD FROM THE FIXED WINDOW',22,True);label(dm,13,47,'Original submitted geometry and slow motion, conditional CPU optics, no game pixels.',15);label(dm,617,78,'Fixed x4 pixel crop',15)
 label(dm,13,432,'12 seconds, 5 sampled states/s. No scale, color or opacity boost.',16)
 label(dm,13,467,'Optical diagnostic over a Blender Cycles CPU render of actual project geometry.',14)
 writer.stdin.write(np.asarray(movie).tobytes());hashes.add(hashlib.sha256(arr.tobytes()).hexdigest())
 summary.append({'time':frame['time'],'visible':len(area),'altered_pixels':int((diff>0).sum()),'pixels_delta_ge3':int((diff>=3).sum()),'max_delta':int(diff.max()),'coverage_px2':round(sum(area.values()),4)})
writer.stdin.close()
if writer.wait():raise RuntimeError('ffmpeg')
assert len(hashes)==len(data['frames'])
record={'sample':'Original Venn closed mesh-family arrays x original CPU-submitted per-instance native transforms over two original architecture plates; 24x24 optical coverage; linear original unshaded pigment/alpha, one optical layer per covered point; no GPU framebuffer, transparency sorting/face compositing parity or lifetime claims.','occlusion':'Every submitted vertex and both camera eyes are inside the convex room interval. Measured frontage z>=0, rear cabinet z<=-3.8419, ceiling y>=4. No receiving mesh crosses a camera-to-dust segment.', 'source_provenance_sha256':sha(study/'plates-and-provenance.json'),'godot_submission_json_sha256':sha(study/'actual-submission.json'),'headless_multimesh_readbacks_per_family':data['native_multimesh_readback_available'],'first_frame':metrics,'motion':{'view':'inward','unique_before_encoding':len(hashes),'duration_first_to_last_s':12.,'sampled_hz':5,'samples':summary}}
(out.parent/'evidence/registered-optics.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'first_frame':metrics,'frame_count':len(hashes),'altered_pixels_range':[min(x['altered_pixels']for x in summary),max(x['altered_pixels']for x in summary)]},indent=2))
