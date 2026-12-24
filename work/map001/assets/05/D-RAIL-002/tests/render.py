# Original native actual arrays with licensed original stone PBR proof.
import bpy,json,pathlib,math
from mathutils import Vector
r=pathlib.Path(__file__).resolve().parents[1];h=r/'host';e=r/'evidence';d=json.loads((h/'runtime/native-meshes.json').read_text());tex=h/'textures'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=40;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.021;s.cycles.seed=12;s.cycles.max_bounces=4
s.render.resolution_x=800;s.render.resolution_y=500;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.55
def pb(name,col,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough
 return m,bs,n,l
def original(name,files,world=False,tint=None):
 mat,bs,n,l=pb(name,(.20,.18,.14),.78)
 def im(fn,cs):
  a=n.new('ShaderNodeTexImage');a.image=bpy.data.images.load(str(tex/fn),check_existing=True);a.image.colorspace_settings.name=cs;a.extension='REPEAT' if world else 'EXTEND'
  if world:
   p=n.new('ShaderNodeNewGeometry');sc=n.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=1/1.4;l.new(p.outputs['Position'],sc.inputs[0]);l.new(sc.outputs[0],a.inputs['Vector']);a.projection='BOX';a.projection_blend=.23
  return a.outputs['Color']
 color=im(files[0],'sRGB');normal=im(files[1],'Non-Color');rough=im(files[2],'Non-Color');ao=im(files[3],'Non-Color')
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.20;l.new(color,mix.inputs[1]);l.new(ao,mix.inputs[2]);c=mix.outputs[0]
 if tint:
  m=n.new('ShaderNodeMixRGB');m.blend_type='MULTIPLY';m.inputs[0].default_value=1;m.inputs[2].default_value=(*tint,1);l.new(c,m.inputs[1]);c=m.outputs[0]
 l.new(c,bs.inputs['Base Color']);l.new(rough,bs.inputs['Roughness'])
 nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.65;l.new(normal,nm.inputs['Color']);l.new(nm.outputs[0],bs.inputs['Normal']);return mat
stone=original('Exact original dressed limestone atlas',['TEX_URB_Curb_Limestone_001_'+x+'.png' for x in ['Base','NormalGL','Roughness','AO']])
files=['TEX_URB_Concrete_Cast_001_'+x+'.png' for x in ['BaseColor','NormalGL','Roughness','AO']]
bed=original('Recovered recessed bedding',files,True,(.76,.70,.64));floor=original('Recovered original cast concrete coupon fixture',files,True)
clay,_,_,_=pb('Uniform no-texture clay',(.29,.28,.26),.78)
wire,bs,n,l=pb('Actual geometric triangles',(.30,.31,.30),.75);wf=n.new('ShaderNodeWireframe');wf.use_pixel_size=True;wf.inputs[0].default_value=.75;mx=n.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.4,.43,.42,1);mx.inputs[2].default_value=(.016,.025,.023,1);l.new(wf.outputs[0],mx.inputs[0]);l.new(mx.outputs[0],bs.inputs['Base Color'])
def make(g,role,label):
 cv=lambda p:(p[0],-p[2],p[1]);q=d[g][role];pos=[cv(p) for p in q['p']];ix=q['ix'];faces=[(ix[i],ix[i+2],ix[i+1]) for i in range(0,len(ix),3)]
 m=bpy.data.meshes.new(label);m.from_pydata(pos,[],faces);m.update();ob=bpy.data.objects.new(label,m);s.collection.objects.link(ob);m.materials.append(stone if role==0 else bed)
 for p in m.polygons:p.use_smooth=True
 m.normals_split_custom_set_from_vertices([cv(p) for p in q['n']])
 uv=m.uv_layers.new(name='Exact native UV')
 for p in m.polygons:
  for j in p.loop_indices:
   a,b=q['u'][m.loops[j].vertex_index];uv.data[j].uv=(a,1-b)
 return ob
near=[make('near',i,'Native near part '+str(i)) for i in range(2)];far=[make('far',i,'Native far part '+str(i)) for i in range(2)]
second=[]
for o in near:
 a=o.copy();a.data=o.data;s.collection.objects.link(a);a.location.y+=2;second.append(a)
for o in far+second:o.hide_render=True
bpy.ops.mesh.primitive_plane_add(size=12,location=(0,1,0));base=bpy.context.object;base.name='Detached Contact fixture original Concrete040';base.data.materials.append(floor)
wrongmat,_,_,_=pb('Wrong filled negative test plane',(.22,.22,.20),.88)
m=bpy.data.meshes.new('Deliberate opening fill negative');m.from_pydata([(0,.10,.10),(0,1.90,.10),(0,1.90,.38),(0,.10,.38)],[],[(0,1,2,3)]);m.update();wrong=bpy.data.objects.new('Wrong fill never part of production mesh',m);s.collection.objects.link(wrong);wrong.data.materials.append(wrongmat);wrong.hide_render=True
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,p,t,power,size,c):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=c;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=p;aim(o,t);return o
area('Detached low-angle daylight',(-2.0,-.3,1.48),(0,1,.2),370,1.2,(1.,.9,.78));area('Cool sky card',(2.2,3.5,2.8),(0,1,.2),300,2.3,(.78,.88,1.0))
w=bpy.data.worlds.new('Ambient sky');w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.65,.76,.87,1);bg.inputs[1].default_value=.28;s.world=w
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.clip_start=.007;cam.data.clip_end=50;cam.data.type='ORTHO'
def marker(name,p,dims,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);ob=bpy.context.object;ob.name=name;ob.dimensions=dims;ob.data.materials.append(mat);return ob
dark,_,_,_=pb('Scale dark',(.035,.041,.039),.8);white,_,_,_=pb('Scale light',(.73,.70,.63),.8)
markers=[marker('0.1m reference',( -.20,.79+.1*i,.006),(.027,.10,.008),dark if i%2 else white) for i in range(5)]
orig={o:o.active_material for o in near+far+second}
def shot(name,pos,target,span,mode='pbr',fill=False,shift=0.,two=False,lod=False,scale=False):
 for o,mat in orig.items():
  o.material_slots[0].link='OBJECT';o.active_material=clay if mode=='clay' else wire if mode=='wire' else mat
 for o in near:o.hide_render=lod;o.location.z=shift
 for o in far:o.hide_render=not lod;o.location.z=shift
 for o in second:o.hide_render=not two
 for ob in markers:ob.hide_render=not scale
 wrong.hide_render=not fill;base.active_material=clay if mode=='clay' else floor
 cam.location=pos;aim(cam,target);cam.data.ortho_scale=span;s.render.filepath=str(e/(name+'.png'));bpy.ops.render.render(write_still=True)
shots=[
('01-beauty',(-2.1,-.45,.95),(0.,1,.22),2.23,'pbr',False,0.,False,False,False),
('02-alternate',(1.85,2.5,.78),(0.,1,.21),2.22,'pbr',False,0.,False,False,False),
('03-clay-open',(-1.85,.32,.43),(0.,.91,.22),1.73,'clay',False,0.,False,False,False),
('04-identical-fill',(-1.85,.32,.43),(0.,.91,.22),1.73,'clay',True,0.,False,False,False),
('05-contact',(-.84,.5,.16),(0,.98,.039),1.23,'clay',False,0.,False,False,False),
('06-identical-lift',(-.84,.5,.16),(0,.98,.039),1.23,'clay',False,.015,False,False,False),
('07-actual-mated',(-2.6,-.85,1.21),(0,2.,.21),4.08,'pbr',False,0.,True,False,False),
('08-native-topology',(-1.54,.15,.95),(0.,1,.22),2.18,'wire',False,0.,False,False,False),
('09-scale',(-.91,.64,.54),(0,1.06,.13),.90,'pbr',False,0.,False,False,True),
]
for row in shots:shot(*row)
(e/'render.json').write_text(json.dumps({'asset':'D-RAIL-002 R2 original decorative stone border','renderer':'CPU Blender Cycles 40 spp; actual native Godot geometry and exact original material UVs. Not GPU in-engine pixels or safety design.','images':[r[0] for r in shots],'comparison':'Actual filled plane negative and +15mm visual raised base at matched cameras; adjoining second actual same-source module at exact 2m end.','scope':'Purely decorative environmental art with no gameplay collision, realistic guardrail function, physical loading or actual map position claimed.'},indent=2)+'\n')
