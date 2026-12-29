"""Physical source import and studio photographs of Valwen alone/the real three-chair stack. Same Near OBJ and PBR maps as Godot. Keep the fully editable packed original and interoperable single-chair GLB apart from camera/lighting; stack and studio support are not inventory."""
from pathlib import Path
import bpy,sys,json,math
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];r=Path(args[0]).resolve();p=r/'production';a=p/'Map001/Props/C-CHAIR-005';v=json.loads((r/'proof/finish-roles.json').read_text());g=json.loads((r/'proof/topology.json').read_text())['levels'];bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n,col,rough,met):
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=tuple(col)+(1,);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=met;return m,b,nt
def tx(nt,path,cs):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(p/path),check_existing=True);n.image.colorspace_settings.name=cs;n.extension='REPEAT';return n
mats={};items={};ntri=0
for k,role in v.items():
 m,b,nt=mat('Valwen | '+k,(.52,.44,.31),.5,role['metallic']);mats[k]=m;im=role['maps']
 tc=tx(nt,im['BaseColor'],'sRGB');tint=nt.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.;nt.links.new(tc.outputs['Color'],tint.inputs[1]);tint.inputs[2].default_value=tuple(role['linear_tint'])+(1,);nt.links.new(tint.outputs[0],b.inputs['Base Color']);rn=tx(nt,im['Roughness'],'Non-Color');nt.links.new(rn.outputs['Color'],b.inputs['Roughness']);nc=tx(nt,im['NormalGL'],'Non-Color');nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=role['normal_scale'];nt.links.new(nc.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
 old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(a/'meshes'/f'SM_Valwen_{k}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y');obs=[o for o in (set(bpy.data.objects)-old)if o.type=='MESH']
 for o in obs:o.data.materials.clear();o.data.materials.append(m);ntri+=len(o.data.polygons)
 items[k]=obs
assert ntri==g['Near']['triangles']
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,pos,en,sz,col,t):
 d=bpy.data.lights.new(n,'AREA');d.energy=en;d.shape='RECTANGLE';d.size=sz;d.size_y=sz*.75;d.color=col;o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=pos;aim(o,t)
s=bpy.context.scene;w=bpy.data.worlds.new('Quiet diffuse municipal breakroom witness');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.72,.77,.80,1);w.node_tree.nodes['Background'].inputs[1].default_value=.27;floor,_,_=mat('Studio only, not inventory',(.20,.222,.224),.73,0.);clay,_,_=mat('Texture-free molded-ply geometry control',(.38,.405,.412),.66,0.)
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.00012));bpy.context.object.name='Preview floor ONLY';bpy.context.object.data.materials.append(floor)
area('North room daylight',(-1.20,1.55,1.96),132,1.31,(.92,.96,1),(0,0,.48));area('Opposite warm floor bounce',(1.25,-.68,1.82),99,1.05,(1,.94,.82),(0,0,.53));area('Slender vertical reflected glazing',(-.88,-1.19,.89),35,.46,(.93,.98,1),(0,0,.40))
cam=bpy.data.cameras.new('Real asset inspection camera');cam.clip_start=.007;co=bpy.data.objects.new('Valwen inspection camera',cam);bpy.context.collection.objects.link(co);s.camera=co;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.max_bounces=5;s.cycles.seed=2961;s.cycles.use_denoising=False;s.cycles.samples=94;s.cycles.adaptive_threshold=.012;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=700;s.render.resolution_y=735;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
stack=[];poses={'beauty':((.85,1.27,.94),(0,0,.423),53),'alternate':((-.94,-1.03,.89),(0,-.015,.423),49),'neutral':((.19,1.50,.80),(0,0,.415),50),'clay':((.85,1.27,.94),(0,0,.423),53),'lamination':((.18,.62,.64),(.127,.09,.46),62),'handhole':((-.23,.56,.86),(-.010,-.215,.747),68),'stack':((1.11,1.33,.90),(0,.032,.46),51),'first-person':((-.82,1.05,1.61),(0,-.01,.46),46)}
for k in args[1:]:
 if k=='pack':
  co.location=poses['beauty'][0];aim(co,poses['beauty'][1]);cam.lens=53;bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(r/'Valwen_Works_Editable_Stacking_Chair_R1.blend'),compress=True);continue
 if k=='stack':
  for ct in range(1,4):
   for obs in items.values():
    for o in obs:
     clone=o.copy();clone.data=o.data;bpy.context.collection.objects.link(clone);clone.location=Vector((0,.044*ct,.054*ct));stack.append(clone)
 else:
  for ob in stack:bpy.data.objects.remove(ob,do_unlink=True)
  stack=[]
 for role,obs in items.items():
  for ob in obs:ob.data.materials[0]=clay if k=='clay' else mats[role]
 c,t,ln=poses[k];co.location=c;aim(co,t);cam.lens=ln
 if k in ['alternate','clay','neutral','handhole','lamination','first-person','stack']:s.render.resolution_x=600;s.render.resolution_y=610;s.cycles.samples=61;s.cycles.adaptive_threshold=.018
 s.render.filepath=str(r/'previews'/(k+'.png'));bpy.ops.render.render(write_still=True);print('VALWEN_AUTHENTIC_SOURCE_PHOTO',k,ntri,flush=True)
