"""Actual same-camera Cycles renders of two engine-ready far meshes using the archived real finish and lights, no artistic retouch.
The 90-degree 3.8 m view is cropped in-camera at equivalent 1920-wide focal scale; inspection is deliberately closer and not game LOD-selection evidence.
Requires genuine canonical R1 source, generated flat control in postreset project, and Blender 4.x."""
from pathlib import Path
import sys,math,os,runpy,bpy
from mathutils import Vector
P=Path(__file__).resolve().parents[1];O=Path(os.environ.get('HALDEN_ORIGINAL',str(P.parent/('r1' if (P.parent/'r1/production').is_dir() else 'Halden')/'production')))
# The standard rig loads original texture data and a control fixture; no generated illustration.
import tempfile,shutil
fixture=tempfile.TemporaryDirectory(prefix='halden_lod_rig_');T=Path(fixture.name)
for d in ('author','proof/flat-control','production/mesh','production/maps'):(T/d).mkdir(exist_ok=True,parents=True)
# Replay from the real R1 shared dependency, not an undocumented working copy.
shutil.copy2(O.parent/'author/render.py',T/'author/render.py');shutil.copy2(O/'mesh/SM_Halden_Near.obj',T/'production/mesh/SM_Halden_Near.obj')
shutil.copy2(P/'proof/flat-control/SM_Halden_Near.obj',T/'proof/flat-control/SM_Halden_Near.obj')
for tex in sorted((O/'maps').glob('*.png')):shutil.copy2(tex,T/'production/maps'/tex.name)
sys.argv=['rig','--','no_default_render'];g=runpy.run_path(str(T/'author/render.py'));S=g['s'];cam=g['cam'];aim=g['aim'];mt=g['m'];out=P/'proof/lod-evidence';out.mkdir(exist_ok=True)
for ob in g['objs'].values():ob.hide_render=True
F={}
for nm,f in [('original_far',O/'mesh/SM_Halden_Far.obj'),('recovered_far_v1',P/'production/mesh/SM_Halden_Far.obj')]:
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 ob=bpy.context.selected_objects[0];ob.name=nm;ob.data.materials.clear();ob.data.materials.append(mt);F[nm]=ob
S.cycles.seed=28;S.cycles.use_adaptive_sampling=False;S.cycles.samples=36;S.cycles.use_denoising=False
S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
tar=Vector((-.010,0,.016));direction=Vector((.25,-.74,.54)).normalized()
for pose,nx,ny,loc,lens in [('reach_detail',600,350,Vector((.21,-.435,.312)),58.),('3p8m_true_pixel_crop',224,128,tar+direction*3.8,960*36/224)]:
 for nm,active in F.items():
  for ob in F.values():ob.hide_render=ob!=active
  S.render.resolution_x=nx;S.render.resolution_y=ny;cam.location=loc;aim(cam,tar);cam.data.lens=lens;cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36
  S.render.filepath=str(out/(pose+'_'+nm+'.png'));bpy.ops.render.render(write_still=True)
