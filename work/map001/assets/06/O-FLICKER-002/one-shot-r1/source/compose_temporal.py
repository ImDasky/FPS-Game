"""Produce silent native-clock motion proof from three actual linear render bases on the frozen shelf. The independently rendered all-source frame checks bounded linear reconstruction. No Godot GPU video claim."""
from pathlib import Path
import bpy,json,hashlib,numpy as np
r=Path(__file__).resolve().parents[1];ev=r/'evidence';pr=r/'previews';host=json.loads((ev/'primary-engine-loop.json').read_text());assert not host['failed'];source=json.loads((ev/'source-render-bases.json').read_text());work=r/'fixture'/'basis';w,h=source['full_png_equivalent_output'];tmp=r/'fixture'/'frames';tmp.mkdir(parents=True,exist_ok=True)
sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):
 f=work/(name+'.exr');assert sh(f)==next(i['sha256'] for i in source['pass_bytes'] if i['source']==name)
 im=bpy.data.images.load(str(f));assert tuple(im.size)==(w,h);z=np.empty(w*h*4,'f4');im.pixels.foreach_get(z);z=z.reshape(h,w,4)[:,:,:3];bpy.data.images.remove(im);return z
a,l,o,control=map(read,['ambient','actual-area','actual-opal','all-source-control']);v=np.array([.2126,.7152,.0722]);baseline=a+l+o;yl=control@v;err=(baseline-control)@v
# Distinct reference regions selected by measured source dominance over the independently rendered original background, not by the motion itself.
active=((l@v)>np.quantile(l@v,.70)) & (yl>.035);neutral=((l@v)<np.quantile(l@v,.2)) & ((o@v)<np.quantile(o@v,.6)) & (yl>.025)
assert np.sum(active)>128 and np.sum(neutral)>128
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8'
im=bpy.data.images.new('matched native factors on measured source bases',width=w,height=h,float_buffer=True,alpha=True);rgba=np.ones((h,w,4),np.float32)
def save(frame,path):
 rgba[:,:,:3]=frame;im.pixels.foreach_set(rgba.ravel());im.save_render(str(path),scene=scene)
strongest=host['samples_t_source_opal'][np.array(host['samples_t_source_opal'])[:,1].argmin()]
frames=host['samples_t_source_opal'];assert len(frames)==241 and frames[-1][0]==20 and frames[0]==[0,1,1]
st=[];index={}; anchor=[0,round(strongest[0]*12),52,95,127,190,224,240];memo={}
for i,(t,g,e) in enumerate(frames):
 u=a+g*l+e*o;tag=(round(g,7),round(e,7));f=tmp/('fr%04d.png'%i)
 if tag in memo:
  import shutil;shutil.copyfile(memo[tag],f)
 else:save(u,f);memo[tag]=f
 if i in anchor:
  dst=pr/('actual-shelf-%03d.png'%i);import shutil;shutil.copyfile(f,dst)
  d=(u-baseline)@v;index[i]={'t_s':t,'source':g,'opal':e,'file':str(dst.relative_to(r)),'sha256':sh(dst),'bytes':dst.stat().st_size,'median_source_dominated_linear_delta':float(np.median(d[active])),'median_ambient_region_linear_delta':float(np.median(d[neutral]))}
f=pr/'separately-rendered-all-sources.png';save(control,f);f0=pr/'measured-ambient-only-control.png';save(a,f0);f1=pr/'measured-area-only-control.png';save(l,f1);f2=pr/'measured-opal-only-control.png';save(o,f2)
sums={'median_absolute_full_control_error_linear_luma':float(np.median(abs(err))),'mean_absolute_full_control_error_linear_luma':float(abs(err).mean()),'median_independent_all_source_linear_luma':float(np.median(yl)),'median_signed_full_control_error_in_source_dominated':float(np.median(err[active])),'reference_pixels_source_dominated':int(active.sum()),'reference_pixels_ambient_dominated':int(neutral.sum()),'native_clock_condition':host['native_clock'],'renderer':'Blender Cycles CPU true additive-radiance source basis and fixed no-invented-pixels evaluation; not Godot framebuffer.'}
proof={'asset':'O-FLICKER-002','native_loop_sha256':sh(ev/'primary-engine-loop.json'),'render_basis_sha256':sh(ev/'source-render-bases.json'),'native_timing':'0..20s real 60hz fixed-frame native scene time, every fifth native tick for the silent 12fps demonstration. No accelerated or intensified animation.','source_authored_duration_s':18.65,'actual_recorded_anchors':index,'linear_reconstruction_gate':sums,'separate_control_pngs':[{'file':str(f.relative_to(r)),'sha256':sh(f),'bytes':f.stat().st_size} for f in [f,f0,f1,f2]],'status':'Visual source comparator, not in-game runtime or device assessment'}
(ev/'temporal-frames.json').write_text(json.dumps(proof,indent=2)+'\n');print('SAG_SOURCE_FRAMES',sums,flush=True)
