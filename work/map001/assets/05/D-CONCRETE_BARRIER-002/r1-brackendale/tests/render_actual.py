"""Actual emitted native GLBs, original D-SIDEWALK/CURB/ROAD source and exact shared PBR textures, matched clay and real geometry zero-relief negative control. Blender CPU, not native GPU."""
from pathlib import Path
import math,sys,json,hashlib,struct,ast,bpy,numpy as np
from mathutils import Vector
r,s,g=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);helper=g/'tests/render_actual_glenwick.py';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(helper)=='9c3ef2504724c3f8cda88a52aa17da4f59655f67f31ad9ea2b76a6dfb73eb4b1';m=ast.parse(helper.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)and n.name in ['simple','pbr','read','bl','meshparts','put']],type_ignores=[]),str(helper),'exec'))
dep=json.loads((g/'source/shared-dependency-register.json').read_text());reg=json.loads((r/'production/Brackendale-physical-register.json').read_text());bpy.ops.wm.open_mainfile(filepath=str(r/'source/Brackendale-Editable.blend'));scene=bpy.context.scene;sc=scene
for o in sc.objects:o.hide_render=True
for n,p in reg['original_material_map_pins'].items():assert sha(s/'textures'/n)==p['sha256']
m=bpy.data.objects['BrackendaleNear'].data.materials[0];cast=pbr('Original receiving concrete',s/'textures','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65);joint=pbr('Original slab joint',s/'textures','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],1/1.4,.65,(.76,.70,.64));curb=pbr('Original current curb stone',s/'textures','TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness'],0,.65);road=pbr('Original current asphalt',s/'textures','Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],.4,.75)
tiers={}
for name in ['Near','Far','PhysicalReliefControl']:
 q=r/'production'/('Brackendale-'+name+'.glb');assert sha(q)==reg['actual_native_tiers'][name]['native_sha256'];part=list(read(q).values())[0];geo=meshparts('Actual '+name,part,[m]);tier=[]
 for j in range(3):
  o=put('Actual '+name+str(j),geo,.52,float(j))
  for x in o:x.location.z+=.099
  tier+=o
 tiers[name]=tier
stocks=[]
for i in [-1,0,1]:
 for typ,aid,ms,x in [('Walk','D-SIDEWALK-001',[cast,joint],0.),('Road','D-ROAD-001',[road,road],-8.),('Curb','D-CURB-001',[curb,joint],0.)]:
  f=s/(aid+'-Near.glb');assert sha(f)==dep['actual_stock_existing_retained_source_capsule']['actual_stock_game_members'][f.name]['sha256'];p=meshparts('Exact original '+typ+str(i),list(read(f).values())[0],ms);stocks+=put('Exact adjacent original '+typ,p,x,4.*i)
grey=simple('True neutral clay no maps',(0.35,.35,.35),.82);wire=simple('Actual native triangles',(.38,.38,.38),.88);nt=wire.node_tree;b=nt.nodes['Principled BSDF'];wn=nt.nodes.new('ShaderNodeWireframe');wn.use_pixel_size=True;wn.inputs[0].default_value=.6;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.39,.39,.39,1);mix.inputs[2].default_value=(.025,.025,.025,1);nt.links.new(wn.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],b.inputs['Base Color'])
world=bpy.data.worlds.new('Neutral sky');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.76,.84,.95,1);world.node_tree.nodes['Background'].inputs[1].default_value=.55;sc.world=world
ground=simple('External diagnostic backdrop',(.20,.21,.22),.88);bpy.ops.mesh.primitive_plane_add(size=38,location=(.5,1.3,-.17));bpy.context.object.data.materials.append(ground)
sun=bpy.data.lights.new('Raking key','SUN');sun.energy=3.1;sun.angle=.07;sun.color=(1,.94,.84);so=bpy.data.objects.new('Directional key',sun);sc.collection.objects.link(so)
cam=bpy.data.cameras.new('Matched actual source camera');co=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(co);sc.camera=co;cam.clip_start=.015;cam.sensor_width=36.
sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.device='CPU';sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=83;sc.render.resolution_x=740;sc.render.resolution_y=500;sc.render.resolution_percentage=100;sc.view_settings.look='AgX - Medium High Contrast'
c=(1.53,1.17,.61);aim=(.57,1.53,.322)
views=[('01-actual-three-quarter',c,aim,38,'Near','pbr'),('02-matched-true-gray',c,aim,38,'Near','clay'),('03-actual-zero-height-relief-gray',c,aim,38,'PhysicalReliefControl','clay'),('04-actual-player-eye-assembly',(1.59,-1.91,1.70),(.62,1.24,.245),28,'Near','pbr'),('05-actual-reverse-angle',(1.52,2.87,.68),(.52,1.8,.34),44,'Near','reverse'),('06-actual-wire-topology',(1.47,1.55,.64),(.57,1.50,.31),39,'Near','wire'),('07-actual-far-matched',c,aim,38,'Far','pbr')]
listrec=[]
for name,pos,targ,l,show,kind in views:
 for k,os0 in tiers.items():
  for i,o in enumerate(os0):o.hide_render=k!=show or (kind=='wire'and i!=1)
 for o in stocks:o.hide_render=kind=='wire'
 sc.view_layers[0].material_override=grey if kind=='clay'else(wire if kind=='wire'else None);co.location=pos;co.rotation_euler=(Vector(targ)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=l;cam.type='ORTHO'if kind=='wire'else'PERSP';cam.ortho_scale=1.25;so.rotation_euler=Vector((-.75,-.48,-.33)if kind=='reverse'else(-.66,.59,-.36)).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(r/'previews'/(name+'.jpg'));bpy.ops.render.render(write_still=True)
 listrec.append({'name':name+'.jpg','camera':pos,'aim':targ,'lens':l,'actual_geometry':show,'mode':kind});print('BRACKENDALE ACTUAL',name,flush=True)
(r/'previews/camera-register.json').write_text(json.dumps({'renderer':'Actual exported GLB source, actual original adjacent street stock. Blender 4.3.2 Cycles CPU. No invented visual or native GPU claim. Matched real solid-gray with no maps and physically zero-height source negative.','views':listrec},indent=2)+'\n')
