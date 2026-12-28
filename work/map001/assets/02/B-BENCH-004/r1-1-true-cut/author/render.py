"""Render real original Nerlow mesh and pinned native maps in a neutral daylight studio. No generative proxy, pasted timber or geometry retouch."""
import bpy,sys,math,os,json
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];r=Path(args[0]).resolve();p=r/'production';a=p/'Map001/Props/B-BENCH-004';s_roles=json.loads((r/'proof/finishes.json').read_text());g=json.loads((r/'proof/real-geometry.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
def m(n,c,rough,metal=0):
 mat=bpy.data.materials.new(n);mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=tuple(c)+(1,);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal;return mat,bs,nt
def tex(nt,q,cs):
 x=nt.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(str(p/q),check_existing=True);x.image.colorspace_settings.name=cs;return x.outputs['Color']
mats={};objs={}
for name,v in s_roles.items():
 mat,bs,nt=m(v['description'],[.3,.3,.28],.63,v['metallic']);bs.inputs['Specular IOR Level'].default_value=v['specular_level']
 for k,entry in [('BaseColor','Base Color'),('Roughness','Roughness')]:nt.links.new(tex(nt,v['maps'][k],'sRGB'if k=='BaseColor'else'Non-Color'),bs.inputs[entry])
 nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=v['normal_strength'];nt.links.new(tex(nt,v['maps']['NormalGL'],'Non-Color'),nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal']);mats[name]=mat
 old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(a/'meshes'/f'SM_Nerlow_{name}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y');trees=[q for q in set(bpy.data.objects)-old if q.type=='MESH'];objs[name]=trees
 for ob in trees:ob.data.materials.clear();ob.data.materials.append(mat)
assert sum(len(o.data.polygons)for oo in objs.values()for o in oo)==g['Near']['triangles']
neutral,_,_=m('Neutral clay No normal map / geometry proof',[.39,.395,.38],.70);fl,_,_=m('Inspection surface only: neutral matte asphalt tone',[.15,.148,.134],.88);bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.00005));bpy.context.object.data.materials.append(fl)
s=bpy.context.scene;s.world=bpy.data.worlds.new('Quiet gray-open daylight');s.world.use_nodes=True;background=s.world.node_tree.nodes['Background'];background.inputs[0].default_value=(.64,.74,.84,1);background.inputs[1].default_value=.42
def look(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,pos,W,size,h,c):
 d=bpy.data.lights.new(n,'AREA');d.energy=W;d.shape='RECTANGLE';d.size=size;d.size_y=h;d.color=c;o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=pos;look(o,(0,0,.24))
area('Late overcast sunny aperture',(-2.4,-1.44,2.55),390,2.4,1.7,(1,.92,.79));area('Open sky from opposite paving',(1.8,1.65,2.42),146,1.9,2.8,(.76,.88,1));area('Warm nearby masonry',(-1.69,1.1,.61),42,1.8,1.1,(1,.82,.67))
c=bpy.data.cameras.new('Nerlow native source photograph');c.clip_start=.018;o=bpy.data.objects.new('Registered source camera',c);bpy.context.collection.objects.link(o);s.camera=o
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=66;s.cycles.adaptive_threshold=.019;s.cycles.max_bounces=4;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.view_settings.view_transform='AgX';s.render.image_settings.file_format='PNG';s.render.resolution_x=790;s.render.resolution_y=545;s.render.resolution_percentage=100;dst=r/'previews';dst.mkdir(exist_ok=True)
poses={'beauty':((1.08,-2.15,1.17),(0,.01,.24),47),'reverse':((-1.31,1.85,.91),(0,.055,.24),45),'neutral':((.10,-2.10,1.34),(0,.04,.30),47),'clay':((1.08,-2.15,1.17),(0,.01,.24),47),'construction':((-.98,-.71,.41),(-.50,.04,.335),57),'first-person':((-.80,-1.55,1.61),(0,.02,.305),40)}
if 'NERLOW_TARGET' in os.environ:
 dst=Path(os.environ['NERLOW_TARGET']);dst.mkdir(exist_ok=True,parents=True)
 s.render.resolution_x=640;s.render.resolution_y=390;s.cycles.samples=97;s.cycles.adaptive_threshold=.013;s.cycles.seed=1508
poses['cut-grain']=((.49,-.76,.61),(.16,-.194,.437),49)
for name in args[1:]:
 if name=='pack':bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(r/'Nerlow_Crescent_TrueOakEnd_R1-1.blend'),compress=True);continue
 loc,target,l=poses[name];o.location=loc;look(o,target);c.lens=l
 for role,oo in objs.items():
  for ob in oo:ob.data.materials[0]=neutral if name=='clay'else mats[role]
 s.render.filepath=str(dst/(name+'.png'));bpy.ops.render.render(write_still=True);print('NERLOW_ACTUAL_SOURCE',name,flush=True)
