"""Blender CPU textureless fit inspection of actual originally published near meshes; no invented site or game-rendered-pixel claim. CLI: blender -b -P script.py -- GODOT_FIXTURE_DIR CONTACT_JSON OUTPUT_PNG"""
from pathlib import Path
import bpy,sys,json,math
from mathutils import Matrix,Vector
host,inp,out=map(Path,sys.argv[sys.argv.index('--')+1:]);data=json.loads(inp.read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)));Cv=C.to_3x3()
def mat(n,v):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(v,v,v,1.);b.inputs['Roughness'].default_value=.74;return m
art=mat('Textureless inspection clay',.42);floor=mat('Contrasting slab inspection clay',.21);base=mat('Studio background; excluded from asset inventory',.105)
def tr(v):
 m=Matrix(v['rotation_columns']).transposed().to_4x4();m.translation=Vector(v['translation_m']);return C@m@C.inverted()
def obj(f,tx):
 old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(f.resolve()),forward_axis='NEGATIVE_Z',up_axis='Y')
 found=[o for o in set(bpy.data.objects)-old if o.type=='MESH'];assert found
 for o in found:
  o.matrix_world=tx@o.matrix_world;o.data.materials.clear();o.data.materials.append(art)
 return sum(len(o.data.polygons) for o in found)
by={r['asset']:r for r in data['results']};parts={}
for n,fs in [('Ostra',['B-PLANTER-003/meshes/SM_OstraBasinAndSaucer_Near.obj']),('Silvo',['B-BENCH-003/meshes/SM_Silvo_wood_Near.obj','B-BENCH-003/meshes/SM_Silvo_steel_Near.obj'])]:
 parts[n]=sum(obj(host/'Map001/Props'/f,tr(by[n]))for f in fs)
assert parts=={'Ostra':18720,'Silvo':23560},parts
old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str((host/'D-SIDEWALK-001-Near.glb').resolve()))
for o in set(bpy.data.objects)-old:
 if o.type=='MESH':o.data.materials.clear();o.data.materials.append(floor)
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.034));bpy.context.active_object.data.materials.append(base)
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,gpos,power,size):
 b=bpy.data.lights.new(n,'AREA');b.energy=power;b.shape='DISK';b.size=size;o=bpy.data.objects.new(n,b);bpy.context.collection.objects.link(o);o.location=Cv@Vector(gpos);aim(o,Cv@Vector((1.32,.22,-1.71)))
area('Long raking key',(-.5,3.9,-1.5),550,2.4);area('Soft open shade',(4.2,2.6,.5),115,3.5)
s=bpy.context.scene;s.world=bpy.data.worlds.new('Neutral studio');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.63,.68,.73,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.35
c=bpy.data.cameras.new('Eye-height inspection');o=bpy.data.objects.new('Eye-height inspection',c);bpy.context.collection.objects.link(o);s.camera=o;o.location=Cv@Vector((4.3,1.62,.72));aim(o,Cv@Vector((1.32,.33,-1.56)));c.lens=45
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=128;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.012;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=960;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX';s.render.film_transparent=False;s.render.filepath=str(out.resolve())
bpy.ops.render.render(write_still=True);print('SOURCE_MESH_RENDER',parts)
