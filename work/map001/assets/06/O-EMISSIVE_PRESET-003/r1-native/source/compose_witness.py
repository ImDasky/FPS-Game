"""Reference evaluator: sample actual Cycles opaque plates with actual OBJ face/UV AOVs. Uses an explicit area-average image pyramid; native hardware mip filtering / SCREEN_UV remain unverified."""
from pathlib import Path
import bpy,sys,os,json,hashlib
import numpy as np
r=Path(__file__).resolve().parents[1];ev=r/'evidence';pr=r/'previews';tag=os.environ.get('ETCH_TAG','study-front');src=r/'fixture'/('render-'+tag);rec=json.loads((src/'pass-receipt.json').read_text());w,h=rec['size'];scene=bpy.context.scene;sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):
 p=src/(name+'.exr');im=bpy.data.images.load(str(p));assert tuple(im.size)==(w,h)
 z=np.empty(w*h*4,np.float32);im.pixels.foreach_get(z);z=z.reshape(h,w,4);bpy.data.images.remove(im);return z
def up2(a,fw,fh):
 # Sample a mip from its own texel-center grid, clamp to edge. All arrays stored lower-left as in Blender.
 H,W=a.shape[:2];rows=(np.arange(fh,dtype='f')+.5)*H/fh-.5;cols=(np.arange(fw,dtype='f')+.5)*W/fw-.5
 yi=np.floor(rows).astype('i4');xi=np.floor(cols).astype('i4');ty=(rows-yi)[:,None,None];tx=(cols-xi)[None,:,None]
 y0=np.clip(yi,0,H-1);y1=np.clip(yi+1,0,H-1);x0=np.clip(xi,0,W-1);x1=np.clip(xi+1,0,W-1)
 return (((1-ty)*a[y0[:,None],x0]+ty*a[y1[:,None],x0])*(1-tx)+((1-ty)*a[y0[:,None],x1]+ty*a[y1[:,None],x1])*tx).astype('f4')
def through(background,lod):
 rgb=background[:,:,:3];acc=np.zeros_like(rgb)
 for k in range(5):
  full=rgb if k==0 else up2(rgb,w,h)
  weight=(1.-np.minimum(1.,abs(lod-float(k))))[:,:,None];acc+=weight*full;
  if k!=4:
   bh,bw=rgb.shape[:2]
   if bh%2 or bw%2:rgb=np.pad(rgb,((0,bh%2),(0,bw%2),(0,0)),mode='edge')
   rgb=(rgb[0::2,0::2]+rgb[0::2,1::2]+rgb[1::2,0::2]+rgb[1::2,1::2])*.25
 return acc
def tint(x):return ((x+.055)/1.055)**2.4 if x>.04045 else x/12.92
ivory=np.array([tint(v) for v in [.960,.952,.905]],np.float32)
chart=read('chart');uv_raw=read('UV');body=read('body');cover=chart[:,:,3];safe=np.clip(cover,1.e-5,1.)[:,:,None]
# Blender's isolated EXR combined pass has associated colors. Unassociate the transmitted controls.
rgb=np.clip(chart[:,:,:3]/safe,0.,1.);uv=uv_raw[:,:,:2]/np.clip(uv_raw[:,:,3,None],1.e-5,1.)
surface=uv*np.array([.256,.128],np.float32);dy,dx=np.gradient(surface,axis=(0,1));mpp=np.maximum(.000002,np.maximum(np.linalg.norm(dy,axis=2),np.linalg.norm(dx,axis=2)))
lod=np.clip(np.log2(1.+.0028*rgb[:,:,1]/mpp),0.,3.6)
pr.mkdir(exist_ok=True);scene.view_settings.view_transform='AgX';scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8'
def save_rgb(a,p):
 rgba=np.ones((h,w,4),np.float32);rgba[:,:,:3]=np.maximum(a,0.);im=bpy.data.images.new('real full optical pass '+p.stem,width=w,height=h,alpha=True,float_buffer=True);im.pixels.foreach_set(rgba.ravel());im.save_render(str(p),scene=scene);bpy.data.images.remove(im)
idx=[];metrics={}
cases={'front':[('A','active',.27,True),('A','off',0.,True),('A','overbright',2.2,True),('B','active',.27,True),('A','wrong-clear',.27,False),('A','opaque-only',None,False),('B','opaque-only',None,False)],'return':[('A','active',.27,True),('A','off',0.,True)],'macro':[('A','active',.27,True),('A','wrong-clear',.27,False)],'service':[('C','active',.27,True),('C','off',0.,True),('C','opaque-only',None,False)]}[tag.split('-')[-1]]
back={l:read('back'+l) for l in sorted(set(x[0] for x in cases))};fg=rgb[:,:,1]>.70;clear=(rgb[:,:,0]==0)&(rgb[:,:,2]>.65);rim=(rgb.max(2)<.0001)&(cover>.998)
for L in back:
 image=back[L][:,:,:3];opt=through(back[L],lod);delta=np.abs(opt-image)@np.array([.2126,.7152,.0722]);et={'opaque_frost_zone_sample_count':int(fg.sum()),'reference_blur_linear_luma_mean_abs_in_actual_frost':round(float(delta[fg].mean()),6),'clear_region_mean_abs_luma_change':round(float(delta[clear].mean()),6)};metrics[L]=et
 for lab,name,gain,mode in [i for i in cases if i[0]==L]:
  transmitted=opt if mode else image
  final=image if gain is None else (1.-cover[:,:,None])*image+body[:,:,:3]+cover[:,:,None]*(transmitted*rgb[:,:,2,None]+ivory*rgb[:,:,0,None]*gain)
  if not np.isfinite(final).all():raise RuntimeError('non-finite actual visual result')
  p=pr/(tag+'-back'+lab+'-'+name+'.png');save_rgb(final,p);idx.append({'file':str(p.relative_to(r)),'bytes':p.stat().st_size,'sha256':sh(p),'backing':lab,'mode':name,'gain':gain,'metric_blur':mode,'camera':tag,'physical_obj_and_opaque_pass':True})
metrics['projected']={'absolute_rim_count':int(rim.sum()),'median_etched_lod':float(np.median(lod[fg])),'median_clear_lod':float(np.median(lod[clear])),'gain_does_not_affect_rim':bool((rgb[rim,0]==0).all()),'emission_delta_theoretical_linear_luma_median_frost':round(float(np.median(rgb[fg,0])*.27*(ivory@np.array([.2126,.7152,.0722]))),6)}
en={'asset':'O-EMISSIVE_PRESET-003','capture_type':'Actual original source geometry Cycles CPU body/opaque/UV/control passes plus CPU reference evaluation of the original Godot material. Ordinary area-average reference mips, fixed exposure multiplier 1.0. Not native Godot GPU/refraction/photometry.','raw_layer_index_sha':sh(src/'pass-receipt.json'),'raw_layer_index':rec,'reference_measurements':metrics,'original_png':idx}
p=ev/('optical-'+tag+'.json');p.write_text(json.dumps(en,indent=2)+'\n');print('ETCH_OPTICAL',tag,json.dumps(metrics),len(idx))
