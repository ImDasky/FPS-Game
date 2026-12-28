"""Source-level R1-vs-R2 optics. Run the in-tree C++ helper and cold exports documented in README.
Usage: python compare_water_frames.py STUDYDIR OUTPUTDIR.
This is not the original lost study, and not a GPU screenshot."""
from pathlib import Path
import os,sys,json,ctypes as ct,subprocess,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
d,out=map(lambda v:Path(v).resolve(),sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
j=json.loads((d/'native-drops.json').read_text());r=json.loads((d/'native-source-receiver.json').read_text());scene=json.loads((d/'source-view-provenance.json').read_text());w,h=scene['w'],scene['h'];g2b=np.array([[1,0,0],[0,0,-1],[0,1,0]])
lib=ct.CDLL(str(d/'neris_raster.so'));fill=lib.nearest;pt=lambda a:a.ctypes.data_as(ct.c_void_p);I=ct.c_int;P=ct.c_void_p;fill.argtypes=[I,P,P,I,I,I,I,I,I,I,P,P];fill.restype=None
forms=[tuple(np.array(k[x],dtype=np.int32 if x=='ix'else np.float64) for x in ['p','n','ix','alpha'])for k in j['shapes']]
def srgb(a):
 a=np.maximum(0,a);return np.minimum(255,np.rint(255*np.where(a<=.0031308,12.92*a,1.055*np.power(a,1/2.4)-.055))).astype(np.uint8)
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-8)
def sample(plate,x,y):
 x=np.clip(x,0,w-1.000001);y=np.clip(y,0,h-1.000001);i=x.astype(int);k=y.astype(int);tx=(x-i)[:,None];ty=(y-k)[:,None]
 return ((1-tx)*plate[k,i]+tx*plate[k,i+1])*(1-ty)+((1-tx)*plate[k+1,i]+tx*plate[k+1,i+1])*ty
def smooth(a):return np.clip(a,0,1)**2*(3-2*np.clip(a,0,1))
world_l=np.asarray(scene['light_from_blender']);lg=world_l@g2b;roofv=np.array(r['roof']['v'])+r['roof_pos'];ri=np.array(r['roof']['ix']).reshape(-1,3);aa,bb,cc=roofv[ri[:,0]],roofv[ri[:,1]],roofv[ri[:,2]];e1=bb-aa;e2=cc-aa;hv=np.cross(np.broadcast_to(lg,e2.shape),e2);det=np.einsum('ij,ij->i',hv,e1);valid=np.abs(det)>1e-9;f=1/np.where(valid,det,1)
def sun_visible(p):
 vec=p-aa;u=np.einsum('ij,ij->i',vec,hv)*f;qq=np.cross(vec,e1);v=(qq@lg)*f;tt=np.einsum('ij,ij->i',e2,qq)*f
 return not np.any(valid&(u>=0)&(v>=0)&(u+v<=1)&(tt>.00008))
def lit(n,v,l,rough,f0,light):
 # Approximate neutral sky+one directional fixture lamp, not the Godot lighting implementation.
 hvec=unit(v+l);nv=np.maximum(.0001,np.sum(n*v,axis=1));nl=np.maximum(0,n@l);nh=np.maximum(0,np.sum(n*hvec,axis=1));hv=np.maximum(0,np.sum(hvec*v,axis=1));a2=rough**4
 dd=a2/np.maximum(1e-5,np.pi*(nh**2*(a2-1)+1)**2);k=(rough+1)**2/8;gg=(nv/(nv*(1-k)+k))*(nl/(nl*(1-k)+k));f=f0+(1-f0)*(1-hv)**5;env=f0+(1-f0)*(1-nv)**5
 b=np.clip(dd*gg*f/(4*np.maximum(.001,nv)),0,3)*light
 return np.array([.245,.30,.345])*env[:,None]+b[:,None]*np.array([1.55,1.4415,1.1935]),nl*light
opt={};cam={};sha=lambda a:hashlib.sha256(a).hexdigest()
for name,p in scene['views'].items():
 opt[name]=tuple(np.load(d/(name+k+'.npy')) for k in ['-opaque','-wet','-opaque-depth']);cam[name]={k:np.array(a)for k,a in p.items() if k not in ['lens_mm']}
def paint(name,idx):
 op,wet,depth=opt[name];C=cam[name];M=C['clip_blender'];V=C['view_blender'];proj=C['projection'];light=world_l@V[:3,:3].T;first=wet.copy();second=wet.copy();parts=j['frames'][idx]['parts'];visible=[]
 for i,(show,tf,opacity) in enumerate(parts):
  if not show:continue
  p,n,ind,va=forms[0 if i==0 else 1 if i<4 else 2];T=np.array(tf[:3]);pos=np.array(tf[3]);world=p@T+pos;bl=world@g2b.T;v4=np.column_stack((bl,np.ones(len(p))));c=v4@M.T;vz=c[:,3]
  if vz.min()<=.005:continue
  xy=c[:,:2]/vz[:,None];xy[:,0]=(xy[:,0]+1)*w*.5;xy[:,1]=(1-xy[:,1])*h*.5;lo=np.maximum(np.floor(xy.min(0)).astype(int),[0,0]);ho=np.minimum(np.ceil(xy.max(0)).astype(int),[w,h]);ww,hh=ho-lo
  if min(ww,hh)<=0:continue
  ep=(v4@V.T)[:,:3];nn=unit(n@np.linalg.inv(T).T@g2b.T@V[:3,:3].T)
  verts=np.ascontiguousarray(np.column_stack((xy,vz,ep,nn,va)));aa=4;rr=np.zeros((hh*aa,ww*aa,8),np.float32)
  fill(len(ind)//3,pt(ind),pt(verts),w,h,int(lo[0]),int(lo[1]),int(ww),int(hh),aa,pt(depth),pt(rr));b=rr[:,:,0]>0
  if not np.any(b):continue
  ys,xs=np.nonzero(b);obs=rr[ys,xs];xp=lo[0]+(xs+.5)/aa-.5;yp=lo[1]+(ys+.5)/aa-.5
  v=unit(-obs[:,1:4]);n=unit(obs[:,4:7]);z=obs[:,0];va=obs[:,7];vis=sun_visible(pos)
  nl=n@light;nv=np.clip(np.sum(n*v,axis=1),0,1);F=.02037+.97963*(1-nv)**5
  gloss1,nd1=lit(n,v,light,.135 if i>=4 else .095,.16*.57**2,vis)
  shade1=(np.array([.20,.24,.26])[None,:]+np.maximum(nd1[:,None],0)*np.array([.77,.72,.60])[None,:])*np.array([.83,.91,.94])[None,:]+gloss1
  a1=np.clip(opacity*va,0,1);a2=np.clip((opacity/(.44 if i>=4 else .63))*va,0,1)
  if i<4:
   fpx=np.minimum(np.array([proj[0,0]*w,proj[1,1]*h])[None,:]*.5*.0032*(np.linalg.norm(T[0])+np.linalg.norm(T[2]))*.5/np.maximum(z[:,None],.015)*.43,6)
   bx=-n[:,0]*fpx[:,0];by=n[:,1]*fpx[:,1];dx=np.clip(xp+bx,0,w-1.00001);dy=np.clip(yp+by,0,h-1.00001);behind_z=depth[np.clip(np.rint(dy).astype(int),0,h-1),np.clip(np.rint(dx).astype(int),0,w-1)]
   safe=smooth((behind_z-z-.00025)/(.0035-.00025));trans=sample(op,xp+bx*safe,yp+by*safe);spec,nd=lit(n,v,light,.079,.16*.32**2,vis)
   shade2=trans*(1-F[:,None])*np.array([.997,.999,1])+spec
  else:
   a2*=.09+.40*F;spec,nd=lit(n,v,light,.12,.16*.39**2,vis);shade2=spec+np.array([.001,.0015,.0018])*(np.array([.20,.24,.26])+nd[:,None]*np.array([.77,.72,.60]))
  # Optional thin overlapping crests are folded in native pool order. On complex transparent receivers,
  # native sorting, multiple transparent hits and offscreen refraction require a real renderer.
  for buf,col,al in [(first,shade1,a1),(second,shade2,a2)]:
   roi=buf[lo[1]:ho[1],lo[0]:ho[0]];delta=np.zeros((hh*aa,ww*aa,3),np.float32);delta[ys,xs]=(col-roi[ys//aa,xs//aa])*al[:,None];roi+=delta.reshape(hh,aa,ww,aa,3).mean(axis=(1,3))
  visible.append(i)
 return srgb(first),srgb(second),visible
def title(p,x,y,t,sz=14,b=False):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',sz);ImageDraw.Draw(p).text((x,y),t,font=f,fill=(235,238,242))
def to(a):return Image.fromarray(a,'RGB')
def ctr(im,where,sz,scale):
 x,y=where;n=sz//2;return im.crop((x-n,y-n,x+n,y+n)).resize((sz*scale,sz*scale),Image.Resampling.NEAREST)
# Fix open-of-environment samples: last attached bead before the 1.19 s release; one real spreading first-wave frame.
sel={'source':46,'landing':31,'player':31};stats={};cache={}
for name,idx in sel.items():
 a,b,vis=paint(name,idx);a0=srgb(opt[name][1]);assert vis
 d1=np.abs(a.astype(int)-a0.astype(int)).max(2);d2=np.abs(b.astype(int)-a0.astype(int)).max(2);different=np.max(np.abs(a.astype(int)-b.astype(int)),2);ys,xs=np.nonzero(d1|d2)
 mid=(int((xs.min()+xs.max())//2),int((ys.min()+ys.max())//2));stats[name]={'index':idx,'s':j['frames'][idx]['at'],'visible_parts':vis,'R1_total_display_delta':int(d1.sum()),'R2_total_display_delta':int(d2.sum()),'R1_pixels_ge3':int((d1>=3).sum()),'R2_pixels_ge3':int((d2>=3).sum()),'R1_to_R2_pixels_ge3':int((different>=3).sum()),'control_centre_pixels':mid};cache[name]=(to(a),to(b),mid)
 for key,ar in [('R1',a),('R2',b),('off',a0)]:to(ar).save(out/(name+'-'+key+'.webp'),lossless=True,method=5)
canvas=Image.new('RGB',(1016,815),(25,31,36));title(canvas,20,12,'NERIS  /  THE DROP AND ITS LANDING',24,True);title(canvas,21,47,'Same original geometry and motion. Prior translucent pigment (left); optical revision (right).',16)
for ix,nm in enumerate(['source','landing']):
 p0,p1,mid=cache[nm];yy=91+ix*335
 title(canvas,20,yy-15,('01  Beneath the cast roof edge' if ix==0 else '02  On the original shallow wet receiver')+'    /    '+format(stats[nm]['s'],'.3f')+' s',17,True)
 for k,im in enumerate([p0,p1]):
  x=20+k*500;small=im.resize((431,277),Image.Resampling.LANCZOS);canvas.paste(small,(x+23,yy+16));title(canvas,x,yy+294,('R1'if k==0 else'R2')+'  /  physical-source optics study',14)
title(canvas,20,770,'Actual Blender CPU source plates + software shader study. Not Godot GPU footage.',17)
canvas.save(out/'Neris-R2-actual-source-comparison.webp',quality=94,method=5)
movie=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','896x540','-framerate','20','-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'Neris-R2-real-source-motion.mp4')],stdin=subprocess.PIPE)
frames=[]
for ix in range(0,162,2):
 sheet=Image.new('RGB',(896,540),(25,31,36));title(sheet,10,9,'NERIS  /  REGISTERED SOURCE MOTION',18,True);title(sheet,12,40,'R1   /   tinted body',15);title(sheet,458,40,'R2   /   same body, screen-sampled transmission',15)
 sig=[]
 for yi,nm in enumerate(['source','landing']):
  a,b,on=paint(nm,ix);sig.append([nm,len(on)]);ar=opt[nm][1];ref=srgb(ar)
  for xi,col in enumerate([a,b]):
   im=to(col);outx=8+xi*448;outy=71+yi*210
   # Enlarge camera crop only in final character sheet; same rectangle every frame, originals remain 1:1.
   cx,cy=stats[nm]['control_centre_pixels'];sw,sh=330,155;xx=max(0,min(w-sw,cx-sw//2));yy=max(0,min(h-sh,cy-sh//2));view=im.crop((xx,yy,xx+sw,yy+sh)).resize((436,205),Image.Resampling.LANCZOS);sheet.paste(view,(outx,outy))
 frames.append(sig);title(sheet,10,500,'Real original 20 Hz witness / 4.05 s. CPU source comparison, not game frames.',15)
 movie.stdin.write(np.asarray(sheet).tobytes())
movie.stdin.close()
if movie.wait():raise RuntimeError('video')
proof={'kind':'New post-reset actual source optical comparison; NOT original historical pictures, framebuffer or final review.','same_origins':j['source_world']==r['ground_pos'] or bool(np.max(np.abs(np.array(j['source_world'])-np.array(r['ground_pos'])-[0,1.06,0]))<1e-6),'basis':'Real native 40 Hz R1 geometry and transforms, R2 shared trajectories and native-mesh identity cross-checked by two original 7770-pose gates. Exact supplied shaders translated for projected displacement cap, opacity, Schlick transmission and opaque-depth safe gate; separately approximated lighting, specular and transparent order.','negative':'Bead and crest pixels are depth-tested against original opaque roof/substrate analytic camera-axis BVH. Input plates include separate true source substrates without and with translucent wet film.','pinned_native_drops_sha256':sha((d/'native-drops.json').read_bytes()),'pinned_actual_receiving_sha256':sha((d/'native-source-receiver.json').read_bytes()),'source_view_provenance_sha256':sha((d/'source-view-provenance.json').read_bytes()),'coverage_aa_per_axis':4,'same_camera':stats,'sample_count':len(frames),'rate_hz':20,'movie_states':frames}
(out.parent/'optical-inspection.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(stats,indent=2),flush=True)
