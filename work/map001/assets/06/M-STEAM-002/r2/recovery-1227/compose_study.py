"""Matched R2 source-optics reuse of original author's software translucent-triangle reference. Uses the actual CPU receiver plate, original R1 native meshes/transforms/alpha and R2's decoded native target vertices + normals + per-state blend weights; not a Godot framebuffer. Does not modify the R1 proof."""
from pathlib import Path
import argparse,hashlib,json,math,subprocess
from PIL import Image,ImageDraw,ImageFont
import numpy as np
app=argparse.ArgumentParser();app.add_argument("--study",required=True,type=Path);a=app.parse_args();raw=a.study.resolve()
root=Path(__file__).resolve().parents[2];out=Path(__file__).resolve().parent/"previews";out.mkdir(exist_ok=True)
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert h(root/"source/compose_fell_motion.py")=="72ea89afcc151fea4556ed236b7f53e66a7b6dfb70337d72b849d8ccc0cb14ba"
assert h(raw/"native-states.json")=="ee53efd367e5e1abc6ce98f8d670f35fd5f4c628c83a5a1167fb0962ed0ac007"
d=json.loads((raw/"native-states.json").read_text());m=json.loads((raw/"native-morphs.json").read_text());ctx=json.loads((raw/"native-context.json").read_text())
bel=json.loads((root/"evidence/source-receiver-index.json").read_text())
assert m["readback"]==[True,True,True] and ctx["inputs"]==bel["inputs"] and all({k:v for k,v in ctx["witness_poses"][c].items() if k!="original_EXR_sha256"}=={k:v for k,v in bel["witness_poses"][c].items() if k!="original_EXR_sha256"} for c in ["eye","rake"]) and ctx["native_dump_sha256"]==h(raw/"native-states.json")
geo=d["meshes"];targetP=[[np.array(s["p"])for s in pp] for pp in m["targets"]];targetN=[[np.array(s["n"])for s in pp]for pp in m["targets"]];baseN=np.array(m["native_R2_base_normals"])
atlas=lambda p:np.asarray(Image.open(p).convert("RGBA"),dtype=float)[:,:,3]/255
a1=atlas(root/"production/TEX_URB_FellCondensation_Opacity.png");a2=atlas(root/"r2/production/TEX_URB_FellRolledUpper_002.png");tex=a1
assert len(m["frames"])==len(d["frames"])==101
assert max(abs(x["at_s"]-y["at_s"]) for x,y in zip(d["frames"],m["frames"]))<1e-8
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
def render(plate,pars,parts,weights=None):
 img=plate.copy();hh,ww=img.shape[:2];proj=np.array(pars['projection']);cam=np.array(pars['camera_at']);built=[]
 for i,(on,tf,amp) in enumerate(parts):
  if not on or amp<=0.:continue
  kind=[0,1,2,0,1][i];v,n,uv,tri=G[kind]
  if weights is not None:
   aa,bb=weights[i]; assert -1.e-5<=min(aa,bb) and aa+bb<1.00002
   v=v*(1-aa-bb)+targetP[kind][0]*aa+targetP[kind][1]*bb
   n=baseN[kind]*(1-aa-bb)+targetN[kind][0]*aa+targetN[kind][1]*bb
   n=n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)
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
def matched(view,index):
 global tex
 fx=d["frames"][index];w=m["frames"][index]["weights"];tex=a1
 orig=srgb(render(plates[view],ctx["witness_poses"][view],fx["parts"]))
 tex=a2
 cand=srgb(render(plates[view],ctx["witness_poses"][view],fx["parts"],w))
 return orig,cand
def font(s,b=False):return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold"if b else"")+".ttf",s)
plates={n:np.load(raw/(n+"-linear.npy")).astype(float) for n in ["rake","eye"]}; saved={};metrics={}
# EXR file bytes are different on reopening. Pin actual displayed receiver output
# instead of claiming old EXR identity (no historical linear buffer was retained).
import io
archive_off={"eye":"aefd7e5a422a400ef32a7eebc73d85c74566febc50b1fe53eb7030e3efaa8347","rake":"a11265fa4417ae0a57b5aa6a279387bc858d84f7d4f6bd0b944228a28a84ef6d"}
for c,a0 in plates.items():
 buf=io.BytesIO();Image.fromarray(srgb(a0)).save(buf,"WEBP",quality=91,method=6);assert hashlib.sha256(buf.getvalue()).hexdigest()==archive_off[c]
for cam in plates:
 for k in [27,64]:
  before,after=matched(cam,k);old=np.asarray(before).astype("int16");new=np.asarray(after).astype("int16");off=srgb(plates[cam]).astype("int16")
  key=cam+"-"+str(k);coords=np.where(np.max(np.abs(new-old),axis=2)>1)
  met={"time_s":d["frames"][k]["at_s"],"changed_gt1":len(coords[0]),"max_R1_R2_code_delta":int(np.abs(new-old).max()),"R2_footprint_gt1":int((np.abs(new-off).max(axis=2)>1).sum()),"R1_footprint_gt1":int((np.abs(old-off).max(axis=2)>1).sum())}
  assert met["changed_gt1"]>12 and met["R2_footprint_gt1"]>90
  metrics[key]=met
  for rev,im in [("r1",before),("r2",after)]:saved[cam,k,rev]=Image.fromarray(im);saved[cam,k,rev].save(out/(key+"-"+rev+".webp"),quality=87,method=6)
card=Image.new("RGB",(920,730),"#20292b");dr=ImageDraw.Draw(card);dr.text((15,10),"FELL  /  FROST AIR THROUGH A CAST GRATE",font=font(23,True),fill="white");dr.text((15,43),"Left: original R1   |   Right: re-opened R2, unchanged camera, light and particle opacity",font=font(15),fill="#d7e4db")
for row,(cam,k) in enumerate([("eye",27),("rake",27)]):
 y=75+row*322;dr.text((15,y),("Player-height view" if cam=="eye" else "Low grazing view")+"   /   2.72 s",font=font(16,True),fill="#d6d9c5")
 for col,rev in enumerate(["r1","r2"]):card.paste(saved[cam,k,rev].resize((439,293),Image.Resampling.LANCZOS),(15+453*col,y+24))
dr.text((15,712),"Actual native mesh data + reconstructed Cycles CPU receiver; not an in-engine screenshot or a GPU performance test.",font=font(12),fill="#c5d2d4")
card.save(out/"Fell-R2-Registered-Optics.webp",quality=84,method=6)
movie=out/"Fell-R2-Registered-Motion.mp4";hh,ww=plates["rake"].shape[:2]
q=subprocess.Popen(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pixel_format","rgb24","-video_size",str(ww*2)+"x"+str(hh),"-framerate","10","-i","-","-an","-threads","1","-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",str(movie)],stdin=subprocess.PIPE)
changes=[]
for k in range(101):
 x,y=matched("rake",k);diff=np.abs(x.astype("int16")-y.astype("int16")).max(2);changes.append(int((diff>1).sum()))
 q.stdin.write(np.concatenate([x,y],axis=1).tobytes())
 if k%25==0:print("native frame",k,changes[-1],flush=True)
q.stdin.close();assert q.wait()==0
ff=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(movie)]));assert len(ff["streams"])==1 and int(ff["streams"][0]["nb_frames"])==101
rec={"asset":"M-STEAM-002 R2","scope":"Fresh post-reset matched R1/R2 source inspection; not claiming the missing old R2 clip file restored. Two native effects, all original opacity/transforms; actual decoded native normalized blend targets and live weights. Receiver is Cycles CPU; approximate two-sided optical reference drawn with same function, not native game pixels, GPU performance or an independent quality score.","R1_poses_sha256":h(raw/"native-states.json"),"R2_morphs_sha256":h(raw/"native-morphs.json"),"actual_native_readback":m["readback"],"scene_input_paths":ctx["inputs"],"matched_views":metrics,"R1_R2_changed_gt1_range_over_all_101_states":[min(changes),max(changes)],"fresh_backgrounds_roundtrip_archived_two_screen_references":archive_off,"old_exr_file_bytes_not_recovered":True,"source_context_sha256":h(raw/"native-context.json"),"scene_linear_plates_sha256":{q:h(raw/(q+"-linear.npy"))for q in plates},"movie":{"frames":101,"fps":10,"width":ww*2,"height":hh,"sha256":h(movie),"sound":False},"primary":{"rel":"previews/Fell-R2-Registered-Optics.webp","sha256":h(out/"Fell-R2-Registered-Optics.webp")}}
(out.parent/"registered-optics.json").write_text(json.dumps(rec,indent=2)+"\n");print(json.dumps(metrics),flush=True)
