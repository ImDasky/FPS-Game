"""Photograph the unchanged arrays of a freshly reopened Godot receiver in CPU Blender Cycles. Usage: blender -b --python render_cairnwell.py -- DRIVER NATIVE_ARRAY_DIR RECEIVER OUT_DIR. Exact camera/transform and scanned images, no hand-painted proof. Clay removes all textures. Game GPU/shadow/performance fidelity is not asserted."""
from pathlib import Path
import sys,json,hashlib,math
import bpy
D=Path(__file__).resolve().parents[1];driver,data,host,out=map(lambda v:Path(v).resolve(),sys.argv[sys.argv.index('--')+1:]);lk=json.loads((D/'source/existing-dependency-lock.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(driver)==lk['renderer']['sha256'];out.mkdir(parents=True,exist_ok=True)
for k in ['materials','receivers']:
 for n,v in lk['existing_stock_lock'][k].items():assert sha(host/n)==v['sha256']
marker="world=bpy.data.worlds.new('Outdoor horizon, no studio cards')";raw=driver.read_text();assert raw.count(marker)==1;prefix=raw.split(marker)[0];arg0=sys.argv[:]
rig=[([-.8,-1.05,.4],[1.72,0,2.18],310.,.97,[1,.94,.86]),([3.82,-2.0,3.52],[2.38,0,2.3],76.,1.46,[.87,.94,1]),([4.92,-1.84,2.4],[4.37,0,1.84],40.,1.63,[.92,.95,1])]
views={'beauty':[('RoomEye','beauty'),('JointEye','beauty'),('BeamEye','beauty'),('ContinuationEye','beauty'),('AssemblyEye','beauty')],'clay':[('RoomEye','clay'),('JointEye','clay'),('JointEye','clay-reverse'),('BeamEye','clay'),('BeamEye','clay-flat-control'),('AssemblyEye','topology')]}
for group,jobs in views.items():
 sys.argv=['blender','--',str(data),str(host),str(out),'RoomEye','144',group];ctx={};exec(compile(prefix,str(driver),'exec'),ctx);sys.argv=arg0
 scene=ctx['scene'];co=ctx['co'];cam=ctx['camera'];J=ctx['j'];scene.render.threads_mode='FIXED';scene.render.threads=3;scene.cycles.use_denoising=False;scene.cycles.adaptive_threshold=.01;scene.cycles.adaptive_min_samples=20;scene.render.resolution_x=768;scene.render.resolution_y=486;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=87
 w=bpy.data.worlds.new('Neutral inspection room fill');scene.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.51,.57,.65,1);bg.inputs[1].default_value=.165
 lights=[]
 for i,(pos,tgt,energy,size,rgb) in enumerate(rig):
  L=bpy.data.lights.new('Cairnwell diagnostic area '+str(i),'AREA');L.energy=energy;L.size=size;L.color=rgb;L.shape='DISK';o=bpy.data.objects.new(L.name,L);scene.collection.objects.link(o);ctx['aimed'](o,pos,tgt);lights.append(o)
 for view,mode in jobs:
  ci=J['cameras'][view];co.matrix_world=ctx['B']@ctx['G'](ci['transform']);cam.lens=36/(2.*(768/486)*math.tan(math.radians(ci['vertical_fov'])/2));cam.clip_start=ci['near'];cam.clip_end=ci['far'];scene.camera=co
  if mode=='clay-reverse':ctx['aimed'](lights[0],[4.8,-1.05,3.6],[2.28,0,1.82])
  else:ctx['aimed'](lights[0],rig[0][0],rig[0][1])
  # Explicitly labelled negative control: hide only the two new donor beam *placements*; slab backing, other placements, material, lights and camera unchanged. This is not a production revision.
  beams=[o for o in scene.objects if o.type=='MESH' and o.name.endswith('·Near·Beam')];assert len(beams)==2
  for o in beams:o.hide_render=(mode=='clay-flat-control')
  if mode=='topology':
   for m in bpy.data.materials:
    if not(m.use_nodes and m.node_tree):continue
    nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
    if not p:continue
    wire=nt.nodes.new('ShaderNodeWireframe');wire.use_pixel_size=True;wire.inputs['Size'].default_value=.62
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.43,.47,.49,1);mix.inputs[2].default_value=(.016,.025,.029,1);nt.links.new(wire.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],p.inputs['Base Color'])
  dest=out/(view+'-'+mode+'.jpg');scene.render.filepath=str(dest);bpy.ops.render.render(write_still=True)
  rec={'asset':'A-CEILING-004 Cairnwell R1','method':'Native loaded and decoded Godot arrays, materials, camera and placements photographed in Blender CPU Cycles; not an in-game or GPU capture. Indirect contact is Cycles illumination not separate multiplied AO. Actual imported concrete maps; matched gray clay no maps. Reversed key / wire and deliberately removed new beam controls explicitly labeled. Fixed native eye-selected LOD across images. Exterior space outside module is unlit diagnostic space, not game environment.','source_lock_sha256':sha(data/'native-geometry-manifest.json'),'native_visible_placements':len(J['objects']),'native_surfaces':len(J['meshes']),'actual_rendered_placements':ctx['drawn']-(2 if mode=='clay-flat-control' else 0),'camera':ci,'view':view,'mode':mode,'rig':rig,'reversed_key':mode=='clay-reverse','raster':[768,486],'max_samples':144,'cpu_denoise':False,'tone_mapping':'AgX','blender':bpy.app.version_string,'sha256':sha(dest)}
  dest.with_suffix('.json').write_text(json.dumps(rec,indent=1)+'\n');print('CAIRNWELL_ACTUAL',view,mode,rec['sha256'],flush=True)
