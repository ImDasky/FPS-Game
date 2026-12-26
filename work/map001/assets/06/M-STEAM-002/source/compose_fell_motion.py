"""Optional source-optics motion witness on real recorded native mesh-particle frames.
CPU translucent triangle rasterizer over a single fixed scene-linear Cycles plate.
No camera-facing rectangle, optical flow, invented in-between frames, video
generation or hand retouching. Lighting model is documented as an approximate
two-sided diffuse reference, not the Godot Compatibility framebuffer."""
from pathlib import Path
import argparse,json,hashlib,math,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser();p.add_argument('--study',type=Path,required=True);p.add_argument('--frames',type=int,default=101);p.add_argument('--reuse-movie',action='store_true',help='Only if the existing index, pose, plate and movie hashes all match');a=p.parse_args()
r=Path(__file__).resolve().parents[1];raw=a.study;out=r/'previews';out.mkdir(exist_ok=True);h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((raw/'native-states.json').read_text());geo=d['meshes'];ctx=json.loads((raw/'native-context.json').read_text());assert h(raw/'native-states.json')==ctx['native_dump_sha256']
tex=np.asarray(Image.open(r/'production/TEX_URB_FellCondensation_Opacity.png').convert('RGBA'),dtype=float)[:,:,3]/255
tint=np.array(d['tint_sRGB']);tint=np.where(tint<=.04045,tint/12.92,((tint+.055)/1.055)**2.4)
ambient=np.array(ctx['CPU_reference_world_linear'])*ctx['CPU_reference_world_strength'];sun=np.array(ctx['sun_linear_rgb'])*ctx['sun_strength']/math.pi;ld=np.array(ctx['sun_direction_world_blender_from_surface']);ld/=np.linalg.norm(ld)
god2bl=np.array([[1,0,0],[0,0,-1],[0,1,0]],dtype=float)
G=[(np.array(g['p']),np.array(g['n']),np.array(g['uv']),np.array(g['idx']).reshape((-1,3))) for g in geo]
def srgb(v):
 return np.uint8(np.clip(np.floor(np.where(v<.0031308,v*12.92,1.055*np.power(np.maximum(v,0),1/2.4)-.055)*255+.5),0,255))
def smooth_sample(u,v):
 # Source PNG y increases downwards; authored Godot UV (0,0) is the top.
 H,W=tex.shape;px=np.clip(u*W-.5,0,W-1.000001);py=np.clip(v*H-.5,0,H-1.000001);xx=px.astype(int);yy=py.astype(int);fx=px-xx;fy=py-yy
 return (1-fx)*((1-fy)*tex[yy,xx]+fy*tex[yy+1,xx])+fx*((1-fy)*tex[yy,xx+1]+fy*tex[yy+1,xx+1])
def render(plate,pars,parts):
 img=plate.copy();hh,ww=img.shape[:2];proj=np.array(pars['projection']);cam=np.array(pars['camera_at']);built=[]
 for i,(on,tf,amp) in enumerate(parts):
  if not on or amp<=0.:continue
  v,n,uv,tri=G[[0,1,2,0,1][i]]
  T=np.array(tf[:3]).T;pos=np.array(tf[3]);w=(v@T.T+pos)@god2bl.T
  # All visible reference geometry receiving these optical wisps lies at or
  # below y=0 in Godot. Every rendered particle vertex and both cameras are
  # above that plane: the fixture cannot obscure a particle in these views.
  assert w[:,2].min()>=-1e-7 and cam[2]>w[:,2].max()-.07
  nor=n@np.linalg.inv(T)@god2bl.T;nor/=np.maximum(np.linalg.norm(nor,axis=1)[:,None],1e-15)
  facing=np.sum(nor*(cam-w),axis=1);nor[facing<0]*=-1
  ndl=nor@ld;shade=tint[None,:]*(ambient[None,:]+sun[None,:]*(np.maximum(ndl,0)+.12*np.maximum(-ndl,0))[:,None])
  clip=np.column_stack([w,np.ones(len(w))])@proj.T;inv=1./clip[:,3];screen=clip[:,:2]*inv[:,None];screen[:,0]=(screen[:,0]*.5+.5)*ww;screen[:,1]=(-screen[:,1]*.5+.5)*hh
  built.append((float(np.linalg.norm(w.mean(axis=0)-cam)),screen,inv,uv,shade,tri,amp))
 for _,s,z,uv,shade,tr,amp in sorted(built,key=lambda a:-a[0]):
  # Triangle depth inside one mildly folded sheet: draw further pieces first.
  for ids in tr[np.argsort(z[tr].mean(axis=1))]:
   p0,p1,p2=s[ids];pmin=np.maximum(0,np.floor(np.min(s[ids],axis=0)).astype(int));pmax=np.minimum([ww-1,hh-1],np.ceil(np.max(s[ids],axis=0)).astype(int))
   if (pmax<pmin).any():continue
   x,y=np.meshgrid(np.arange(pmin[0],pmax[0]+1)+.5,np.arange(pmin[1],pmax[1]+1)+.5);D=(p1[1]-p2[1])*(p0[0]-p2[0])+(p2[0]-p1[0])*(p0[1]-p2[1])
   if abs(D)<1e-9:continue
   aa=((p1[1]-p2[1])*(x-p2[0])+(p2[0]-p1[0])*(y-p2[1]))/D;bb=((p2[1]-p0[1])*(x-p2[0])+(p0[0]-p2[0])*(y-p2[1]))/D;cc=1-aa-bb;inside=(aa>=0)&(bb>=0)&(cc>=0)
   if not np.any(inside):continue
   box=img[pmin[1]:pmax[1]+1,pmin[0]:pmax[0]+1];w0=np.stack([aa[inside],bb[inside],cc[inside]],axis=-1)*z[ids];w0/=w0.sum(axis=1)[:,None]
   texuv=w0@uv[ids];alpha=(amp*smooth_sample(texuv[:,0],texuv[:,1]))[:,None];box[inside]=box[inside]*(1-alpha)+(w0@shade[ids])*alpha
 return img
ims={};metrics={};take=27;record=d['frames'][:a.frames]
for cam in ['eye','rake']:
 plate=np.load(raw/(cam+'-linear.npy')).astype(np.float64);pars=ctx['witness_poses'][cam]
 images={'still':render(plate,pars,d['still']),'off':plate,'active':render(plate,pars,d['frames'][take]['parts'])}
 got={k:srgb(v)for k,v in images.items()}
 dz=got['active'].astype(float)-got['off'];mask=np.max(np.abs(dz),axis=2)>1;metrics[cam]={'presented_native_seconds':d['frames'][take]['at_s'],'pixels_changed_gt_one_RGB_code':int(mask.sum()),'max_abs_RGB8_step':int(np.max(np.abs(dz))),'mean_abs_RGB8_in_changed_region':round(float(np.abs(dz[mask]).mean()),3)}
 for k,q in got.items():
  im=Image.fromarray(q);ims[cam,k]=im;im.save(out/(cam+'-'+k+'.webp'),'WEBP',quality=91,method=6)
 # The low-angle clip uses every sixth recorded native 60-Hz step; no frame interpolation.
 if cam=='rake':
  target=raw/'Fell-native-motion-source.mp4';cmd=['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{im.width}x{im.height}','-framerate','10','-i','-','-an','-threads','1','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
  if a.reuse_movie:
   old=json.loads((r/'evidence/source-motion-readback.json').read_text());assert old['native_pose_dump']==h(raw/'native-states.json') and old['source_plate_index']==h(raw/'native-context.json') and old['source_preview']['sha256']==h(target) and len(record)==old['source_preview']['frames']
  else:
   q=subprocess.Popen(cmd,stdin=subprocess.PIPE)
   for j,frame in enumerate(record):
    u=render(plate,pars,frame['parts']);q.stdin.write(srgb(u).tobytes())
    if j%18==0:print('actual native motion snapshot',j,flush=True)
   q.stdin.close();assert q.wait()==0
fontroot=Path('/usr/share/fonts/truetype/dejavu');font=lambda sz,b=False:ImageFont.truetype(str(fontroot/('DejaVuSans-Bold.ttf'if b else'DejaVuSans.ttf')),sz)
card=Image.new('RGB',(894,742),(23,32,34));dr=ImageDraw.Draw(card);dr.text((13,11),'FELL  /  COLD PAVEMENT AIR',font=font(23,True),fill='#f3efe3');dr.text((14,44),'Same actual R2 casting and source camera. No brightening of the effect for the layout.',font=font(14),fill='#bbccc9')
for i,(c,k,cap) in enumerate([('eye','active','A   Player eye · 1.55 m'),('rake','active','B   Low inspection · moving'),('rake','off','C   Same low view · effect off'),('rake','still','D   Reduced motion · stationary')]):
 x=14+440*(i%2);y=78+324*(i//2);dr.text((x,y),cap,font=font(15,True),fill='#ede4c8');card.paste(ims[c,k].resize((429,286),Image.Resampling.LANCZOS),(x,y+24))
dr.text((14,719),'Cycles receiver + recorded Godot meshes and alpha through a CPU optical reference. Not an in-game screenshot.',font=font(12),fill='#aebfbd')
card.save(out/'Fell-Frost-Air-Actual.webp','WEBP',quality=85,method=6)
report={'asset':'M-STEAM-002','renderer':'Actual evaluated native meshes, actual full transforms and actual alpha on 101 successive time samples of a running Godot profile. Matched static Blender CPU receiver and tiled CC0 Asphalt033; non-additive textured CPU triangle alpha composition of the translucent particles. Original native sources, but NOT a Godot-rendered frame, fluid simulation, target video, GPU stress test or proof of atmospheric fidelity at map scale.','source_plate_index':h(raw/'native-context.json'),'native_pose_dump':h(raw/'native-states.json'),'protected-bytes':'No synthetic in-between frames; 10 fps samples of actual 60 Hz fixed-step evaluation; not 60 fps continuous camera motion.','two_views':metrics,'source_preview':{'local_file':target.name,'bytes':target.stat().st_size,'sha256':h(target),'frames':len(record),'silent':True,'fps':10},'primary':{'file':'Fell-Frost-Air-Actual.webp','sha256':h(out/'Fell-Frost-Air-Actual.webp')}}
(r/'evidence/source-motion-readback.json').write_text(json.dumps(report,indent=2)+'\n');print(metrics)
