"""Independent neutral transmission calibration for the volume node actually authored for Comber's internal Cycles reference. This is a production shader comparison, not a measured physical bottle. Produces real CPU renderer pixels: no display or native Godot frames. Uses metric slabs of differing thickness seen normal to the rays, a uniform white emission backing and an IOR=1 boundary to isolate volume loss from specular/lighting. Dark frame zero, vacuum and no-density controls share the same image."""
import bpy,os,math,sys,json,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
p=Path(__file__).resolve().parents[1];out=Path(os.environ.get('COMBER_BENCH_OUT',p/'proof')).resolve();out.mkdir(exist_ok=True,parents=True)
src=Path(os.environ.get('COMBER_R4',p.parent/'r4')).resolve();refs=src/'optical-study/render_reference.py';content=refs.read_text()
assert "ab.inputs['Color'].default_value=(*face,1);ab.inputs['Density'].default_value=285 if k in ('Amber','Olive')" in content
matdefs=json.loads((src/'proof/material-spec.json').read_text())['.authored_display_tints']
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.max_bounces=16;scene.cycles.transmission_bounces=8;scene.cycles.transparent_max_bounces=6;scene.cycles.volume_bounces=0;scene.cycles.use_denoising=False;scene.world=bpy.data.worlds.new('black enclosure');scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=0
scene.render.resolution_x=640;scene.render.resolution_y=168;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='OPEN_EXR';scene.render.image_settings.color_depth='32';scene.render.image_settings.exr_codec='ZIP';scene.view_settings.view_transform='Raw'
# 13 cells, 1 vacuum, 1 zero-volume negative control, 11 calibrated metric depths. Held-out per-cell (not compounded estimates) saved in separate gate.
depths=[0,14,2,3,4,6,8,10,12,16,20,24,30];xc=np.linspace(-.51,.51,len(depths));ys=[.065,-.065]
def obj(name,pt,dim):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pt);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return o
def volume(name,colour,density):
 m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputMaterial');refr=t.nodes.new('ShaderNodeBsdfRefraction');refr.inputs['Color'].default_value=(1,1,1,1);refr.inputs['Roughness'].default_value=0;refr.inputs['IOR'].default_value=1.0;nt=t.nodes.new('ShaderNodeVolumeAbsorption');nt.inputs['Color'].default_value=(*colour,1);nt.inputs['Density'].default_value=density;t.links.new(refr.outputs[0],out.inputs['Surface']);t.links.new(nt.outputs[0],out.inputs['Volume']);return m
for j,key in enumerate(['Amber','Olive']):
 true=volume(key+' original direct volume',matdefs[key][0],285.0);zero=volume(key+' density=0',matdefs[key][0],0.)
 for i,d in enumerate(depths):
  if i==0:continue
  thick=d/1000;ob=obj(key+str(d), (xc[i],ys[j],-thick/2),(.066,.107,thick));ob.data.materials.append(zero if i==1 else true)
# Quads with white emission keep source independent of custom illumination/tone map. A black slit between columns verifies true dark baseline.
def card(name,dims,coord,value):
 bpy.ops.mesh.primitive_plane_add(size=1,location=coord);o=bpy.context.object;o.name=name;o.dimensions=(*dims,0);mt=bpy.data.materials.new(name);mt.use_nodes=True;n=mt.node_tree;n.nodes.clear();ot=n.nodes.new('ShaderNodeOutputMaterial');em=n.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(1,1,1,1);em.inputs['Strength'].default_value=value;n.links.new(em.outputs['Emission'],ot.inputs['Surface']);o.data.materials.append(mt)
card('white reference',(1.16,.25),(0,0,-.045),1.)
bpy.ops.object.camera_add(location=(0,0,.5),rotation=(0,0,0));cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=1.16;cam.data.clip_start=.0001;scene.camera=cam
scene.render.filepath=str(out/'measured-room-linear.exr');bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(scene.render.filepath,check_existing=False);w,h=im.size;pixels=np.array(im.pixels[:],dtype='float64').reshape(h,w,4)[:,:,:3]
def sample(x,y,r=5):
 a=int(round((x/1.16+.5)*w-.5));b=int(round((y/1.16*w+h/2)-.5));return np.median(pixels[b-r:b+r+1,a-r:a+r+1],axis=(0,1))
read={};results={}
for j,key in enumerate(['Amber','Olive']):
 vac=sample(xc[0],ys[j]);d0=sample(xc[1],ys[j]);read[key]=[]
 for i,th in enumerate(depths[2:],2):
  val=sample(xc[i],ys[j]);T=val/vac;read[key].append({'depth_mm':th,'T':T.tolist(),'mean_linear':val.tolist(),'is_fit':th in (2,4,6,8,10,16,20,30)})
 g=read[key];fit=[r for r in g if r['is_fit']];D=np.array([r['depth_mm']/1000 for r in fit]);Ts=np.array([r['T']for r in fit]);mu=-(np.log(np.maximum(1e-10,Ts))*D[:,None]).sum(0)/(D@D);val=[r for r in g if not r['is_fit']];obs=np.array([r['T']for r in val]);pred=np.exp(-np.array([r['depth_mm']/1000 for r in val])[:,None]*mu)
 results[key]={'source_volume_node_color':matdefs[key][0],'density_per_m_setting':285.,'vacuum':vac.tolist(),'negative_zero_density_14mm':d0.tolist(),'fitted_absorption_per_m':mu.tolist(),'withheld_mm':[r['depth_mm']for r in val],'withheld_rgb_max_abs_difference':abs(obs-pred).max(0).tolist(),'r4_counterpart_absorption_per_m':([43,170,430]if key=='Amber'else[124,65,265])}
assert max(abs(pixels[3,w//2]))<1e-5
for result in results.values():assert max(abs(np.array(result['vacuum'])-1))<1e-5 and max(abs(np.array(result['negative_zero_density_14mm'])-1))<1e-5 and max(result['withheld_rgb_max_abs_difference'])<.012
report={'scope':'Actual bounce-transport/volume CPU measurement from the authored reference; isolated direct throughput, not real bottle spectrophotometry or target GPU output. IOR=1 boundary, no surface Fresnel. Scene-space RGB, not light-meter wavelengths.','engine':bpy.app.version_string,'width_height':[w,h],'source_reference_sha256':hashlib.sha256(refs.read_bytes()).hexdigest(),'authored_material_spec_sha256':hashlib.sha256((src/'proof/material-spec.json').read_bytes()).hexdigest(),'samples_per_pixel':16,'independent_dark_control':pixels[3,w//2].tolist(),'results':results,'measured_patches':read}
(out/'measured-authored-volume.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');print('COMBER_PHYSICAL_BENCH',json.dumps(results,sort_keys=True))
