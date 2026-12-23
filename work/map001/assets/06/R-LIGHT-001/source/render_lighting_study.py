"""Concept-only actual matched Blender study on exact G161 A07 master. No real game/lighting hardware claim."""
from pathlib import Path
import hashlib,json,sys,bpy
p=Path(__file__).resolve().parents[1];ws=p.parents[2];ref=ws/'godot-plan/g161';master=ref/'native/RelayTaskPendantA07-Master.blend';expected='3c0962a4d53cb7fadc5ed6b9aca3d73729013f0b1493c2c921f72db449337b70';assert hashlib.sha256(master.read_bytes()).hexdigest()==expected
sys.path.insert(0,str(ref));import fixture
bpy.ops.wm.open_mainfile(filepath=str(master));sc=bpy.context.scene
# Exact archived master already contains original pendant. Add original detached demonstration stage, not old Relay scene.
asset=[o for o in sc.objects if o.type=='MESH'];assert asset
fingerprint=[{'name':o.name,'matrix':[[float(v) for v in row] for row in o.matrix_world],'vertices':len(o.data.vertices),'materials':[m.name for m in o.data.materials]} for o in asset]
sc,ceiling,_=fixture.stage_build();cam=fixture.camera(sc,'Eye exact archive',fixture.CAM['eye']);rev=fixture.camera(sc,'Reverse exact archive',fixture.CAM['reverse']);sc.camera=cam
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012;sc.cycles.seed=61;sc.cycles.max_bounces=4;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=960;sc.render.resolution_y=640;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.36
key=next(o for o in sc.objects if o.type=='LIGHT' and 'Bay skylight' in o.name);fill=next(o for o in sc.objects if o.type=='LIGHT' and 'opposite workshop' in o.name);practical=next(o for o in sc.objects if o.type=='LIGHT' and 'practical photometric' in o.name);bg=sc.world.node_tree.nodes['Background'];assert abs(key.data.energy-155)<.001 and abs(fill.data.energy-102)<.001 and abs(practical.data.energy-68)<.001
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(p/'source/R-LIGHT-001-Study-Editable.blend'))
configs=[]
def shot(name,c,key_w,fill_w,world):
 sc.camera=c;key.data.energy=key_w;fill.data.energy=fill_w;bg.inputs['Strength'].default_value=world
 sc.render.filepath=str(p/'previews'/(name+'.png'));bpy.ops.render.render(write_still=True);configs.append({'frame':name,'key_W':key_w,'fill_W':fill_w,'world':world,'practical_W':practical.data.energy,'camera_matrix':[[float(v) for v in row] for row in c.matrix_world],'lens':c.data.lens,'sha256':hashlib.sha256((p/'previews'/(name+'.png')).read_bytes()).hexdigest()});print('READY',name,flush=True)
shot('01-eye-neutral',cam,155.,102.,.36)
shot('02-eye-low-key',cam,105.,36.,.19)
shot('03-eye-underexposed-control',cam,8.,0.,.02)
shot('04-reverse-neutral',rev,155.,102.,.36)
shot('05-reverse-low-key',rev,105.,36.,.19)
assert fingerprint==[{'name':o.name,'matrix':[[float(v) for v in row] for row in o.matrix_world],'vertices':len(o.data.vertices),'materials':[m.name for m in o.data.materials]} for o in asset]
(p/'evidence/study.json').write_text(json.dumps({'source_master_sha256':expected,'exact_asset_before_after_fingerprint':fingerprint,'renderer':'Blender Cycles CPU96 actual, independent source stage, same exposure .36','configs':configs,'scope':'R-LIGHT concept/preproduction study only; original G161 asset and actual renderer not new O-light/real game placement or Godot screenshot'},indent=2))
