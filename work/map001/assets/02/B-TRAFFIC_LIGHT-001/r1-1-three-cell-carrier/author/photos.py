"""Editable Blender master and actual matched source photographs from Briar Court native Near geometry. Godot test is separate; no generated concept image."""
from pathlib import Path
from mathutils import Vector
import bpy,json,sys
args=sys.argv[sys.argv.index('--')+1:];r=Path(args[0]).resolve();p=r/'production';a=p/'Map001/Props/B-TRAFFIC_LIGHT-001'
roles=json.loads((r/'proof/finishes.json').read_text())['roles'];stats=json.loads((r/'proof/geometry.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,color,rough=.52,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m,b,nt
def tx(nt,file,cs):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(p/file),check_existing=True);n.image.colorspace_settings.name=cs;n.extension='REPEAT';return n
obs={};mats={};tri=0;em=None
for role,q in roles.items():
 m,b,nt=mat('Briar Court: '+role,(.22,.23,.21),metal=q['metal']);mats[role]=m
 n=tx(nt,q['base'],'sRGB');nt.links.new(n.outputs[0],b.inputs['Base Color'])
 n=tx(nt,q['rough'],'Non-Color');mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=q['roughscale'];nt.links.new(n.outputs[0],mul.inputs[0]);nt.links.new(mul.outputs[0],b.inputs['Roughness'])
 n=tx(nt,q['normal'],'Non-Color');nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=q['normalscale'];nt.links.new(n.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
 if 'metalmap' in q:
  n=tx(nt,q['metalmap'],'Non-Color');nt.links.new(n.outputs[0],b.inputs['Metallic'])
 if 'emissionmap' in q:
  n=tx(nt,q['emissionmap'],'sRGB');nt.links.new(n.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=q['emission'];em=b.inputs['Emission Strength']
 old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(a/'meshes'/f'SM_BriarCourt_{role}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y');obs[role]=[o for o in set(bpy.data.objects)-old if o.type=='MESH']
 for o in obs[role]:o.data.materials.clear();o.data.materials.append(m);tri+=len(o.data.polygons)
assert tri==sum(x['triangles']for x in stats['Near'])
s=bpy.context.scene;s.unit_settings.system='METRIC';s['scope']='Original decorative passive civic game mesh; static appearances only.'
if 'pack'in args:
 bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(r/'Briar_Court_Three_Cell_Carrier_R1-1.blend'),compress=True);print('BRIAR_SOURCE_PACK',tri,sum(map(len,obs.values())),sum(i.packed_file is not None for i in bpy.data.images),flush=True)
if not set(args[1:])-{'pack'}:sys.exit()
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,xyz,w,size,sizey,col,target):
 d=bpy.data.lights.new(name,'AREA');d.shape='RECTANGLE';d.size=size;d.size_y=sizey;d.energy=w;d.color=col;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=xyz;aim(o,target)
world=bpy.data.worlds.new('Overcast day in an original city');s.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.72,.77,.80,1);world.node_tree.nodes['Background'].inputs[1].default_value=.32
floor,_,_=mat('Diagnostic stage not part of asset',(.20,.215,.22),.75);bpy.ops.mesh.primitive_plane_add(size=150,location=(0,0,-.0001));bpy.context.object.data.materials.append(floor)
area('Soft building reflection',(1.6,-1.3,3.95),295,1.50,2.,(1,.94,.84),(0,0,2.2));area('Cool masonry wall',(-1.9,-.15,2.7),160,1.5,2.6,(.84,.94,1),(-.10,0,1.85));area('High overcast edge',(-.4,.95,3.9),220,.75,2.2,(.91,.96,1),(0,0,2.4))
clay,_,_=mat('Textureless physical only',(.32,.35,.36),.66);cam=bpy.data.cameras.new('Briar image witness');co=bpy.data.objects.new('Actual asset camera',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.008
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=70;s.cycles.adaptive_threshold=.015;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
poses={'beauty':((.54,-1.23,2.60),(-.07,-.015,2.37),46,545,590),'full':((1.76,-4.05,1.64),(-.13,0.,1.50),44,440,600),'under-hood':((.19,-.56,2.30),(0,-.08,2.38),48,460,390),'alternate':((-.79,.98,2.82),(-.10,0.,2.35),49,450,510),'carrier':((-.48,.71,2.56),(-.041,.117,2.381),47,510,540),'clay':((.54,-1.23,2.60),(-.07,-.015,2.37),46,455,500),'unlit':((.54,-1.23,2.60),(-.07,-.015,2.37),46,455,500)}
for k in args[1:]:
 if k=='pack':continue
 for name,objects in obs.items():
  for o in objects:o.data.materials[0]=clay if k=='clay' else mats[name]
 em.default_value=0 if k in ('unlit','clay') else roles['red']['emission'];pos,t,l,w,h=poses[k];co.location=pos;aim(co,t);cam.lens=l;s.render.resolution_x=w;s.render.resolution_y=h;(r/'previews').mkdir(exist_ok=True);s.render.filepath=str(r/'previews'/(k+'.png'));bpy.ops.render.render(write_still=True);print('BRIAR_ACTUAL_PHOTO',k,tri,flush=True)
