# Detached purely visual receiving proof, actual exported Godot arrays.
import bpy, json, pathlib, os
from mathutils import Vector
r=pathlib.Path(__file__).resolve().parents[1];h=r/'host';e=r/'evidence';data=json.loads((h/'runtime/native-meshes.json').read_text())
tex=h/'work/map001/assets/01/A-DOOR_FRAME-002/source/native/material'
walltex=pathlib.Path(os.environ['CASING_PLASTER_FIXTURE'])
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=48;s.cycles.use_denoising=False
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.016;s.cycles.seed=61;s.cycles.max_bounces=4
s.render.resolution_x=780;s.render.resolution_y=530;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.40
def pb(name,col,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;return m,bs,n,l
def three(name,path,files,strength,metric_wall=False):
 m,bs,n,l=pb(name,(.16,.20,.18),.67)
 def tx(fn,cs):
  x=n.new('ShaderNodeTexImage');x.image=bpy.data.images.load(str(path/fn),check_existing=True);x.image.colorspace_settings.name=cs;x.extension='REPEAT'
  return x.outputs['Color']
 c=tx(files[0],'sRGB');q=tx(files[1],'Non-Color');v=tx(files[2],'Non-Color')
 l.new(c,bs.inputs['Base Color']);l.new(v,bs.inputs['Roughness']);t=n.new('ShaderNodeNormalMap');t.inputs['Strength'].default_value=strength;l.new(q,t.inputs['Color']);l.new(t.outputs[0],bs.inputs['Normal'])
 if metric_wall:
  a=tx(files[3],'Non-Color');o=n.new('ShaderNodeMixRGB');o.blend_type='MULTIPLY';o.inputs[0].default_value=.2;l.new(c,o.inputs[1]);l.new(a,o.inputs[2]);l.new(o.outputs[0],bs.inputs['Base Color'])
 return m
powder=three('Exact original K004 source, held validating powder',tex,['TEX_Frame_Powder_BaseColor.png','TEX_Frame_Powder_NormalGL.png','TEX_Frame_Powder_Roughness.png'],.125)
plaster=three('Detached original K-PLASTER-001 wall witness',walltex,['TEX_URB_Plaster_Painted_001_'+q+'.png' for q in ['BaseColor','NormalGL','Roughness','AO']],.65,True)
clay,_,_,_=pb('Solid clay',(.28,.29,.28),.8)
wire,bs,n,l=pb('Exact triangles',(.3,.33,.32),.7);wf=n.new('ShaderNodeWireframe');wf.use_pixel_size=True;wf.inputs[0].default_value=.75;mx=n.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.39,.42,.40,1);mx.inputs[2].default_value=(.015,.026,.023,1);l.new(wf.outputs[0],mx.inputs[0]);l.new(mx.outputs[0],bs.inputs['Base Color'])
def make(lod):
 z=data[lod];cv=lambda p:(p[0],-p[2],p[1]);ix=z['ix'];mesh=bpy.data.meshes.new('Actual native '+lod);mesh.from_pydata([cv(p) for p in z['p']],[],[(ix[j],ix[j+2],ix[j+1]) for j in range(0,len(ix),3)]);mesh.update()
 ob=bpy.data.objects.new('Visible native '+lod,mesh);s.collection.objects.link(ob);ob.data.materials.append(powder)
 for p in mesh.polygons:p.use_smooth=True
 mesh.normals_split_custom_set_from_vertices([cv(p) for p in z['n']]);uv=mesh.uv_layers.new(name='Exact 64mm metric UV0')
 for p in mesh.polygons:
  for j in p.loop_indices:
   a,b=z['u'][mesh.loops[j].vertex_index];uv.data[j].uv=(a,1-b)
 return ob
a=make('near');b=make('far');b.hide_render=True
second=a.copy();second.data=a.data;s.collection.objects.link(second);second.location.y=1;second.hide_render=True
# Real detached wall witness geometry, actual source plaster UV physical pitch.
m=bpy.data.meshes.new('Detached plaster surface');m.from_pydata([(0,-1,-1),(0,3,-1),(0,3,1),(0,-1,1)],[],[(0,1,2,3)]);m.update();wall=bpy.data.objects.new('Actual isolated wall contact plane, no engineering',m);s.collection.objects.link(wall);m.materials.append(plaster)
uv=m.uv_layers.new(name='Registered 2m proof plaster')
for p in m.polygons:
 for j in p.loop_indices:
  q=m.vertices[m.loops[j].vertex_index].co;uv.data[j].uv=(q.y/2+.21,q.z/2+.39)
# A flat geometry strip test negative only; it seals the actual local seam.
q=bpy.data.meshes.new('Wrong fill witness');q.from_pydata([(.073,.491,-.055),(.073,.509,-.055),(.073,.509,.055),(.073,.491,.055)],[],[(0,1,2,3)]);q.update();fill=bpy.data.objects.new('Wrong seam fill never part of asset',q);s.collection.objects.link(fill);fill.data.materials.append(clay);fill.hide_render=True
bg=bpy.data.worlds.new('Open skylight');bg.use_nodes=True;n=bg.node_tree.nodes['Background'];n.inputs[0].default_value=(.64,.74,.85,1);n.inputs[1].default_value=.26;s.world=bg
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,pos,target,power,size,c):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=c;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=pos;aim(o,target);return o
area('Grazing warm daylight',(.83,-.45,.7),(.025,.45,0.),40,.45,(1.,.91,.81));area('Broad cool fill',(.9,1.45,-.2),(.02,.5,0.),45,.95,(.78,.87,1))
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.005;cam.data.clip_end=25
def box(n,p,dim,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=dim;o.data.materials.append(m);return o
dark,_,_,_=pb('Scale dark',(.035,.046,.042),.75);white,_,_,_=pb('Scale ivory',(.74,.70,.65),.75)
markers=[box('10cm proof mark',(.004,.29+.10*i,-.136),(.006,.10,.018),dark if i%2 else white) for i in range(5)]
def shot(name,pos,target,span,mode='pbr',fill_on=False,lift=0.,second_on=False,scale=False):
 for ob in [a,b,second]:
  ob.material_slots[0].link='OBJECT';ob.active_material=clay if mode=='clay' else wire if mode=='wire' else powder
 a.location.x=lift;a.hide_render=False;b.hide_render=True;second.hide_render=not second_on
 fill.hide_render=not fill_on;wall.active_material=clay if mode=='clay' else plaster
 for o in markers:o.hide_render=not scale
 cam.location=pos;aim(cam,target);cam.data.ortho_scale=span;s.render.filepath=str(e/(name+'.png'));bpy.ops.render.render(write_still=True)
shots=[
('01-beauty',(.85,.17,.36),(.018,.5,0.),1.11,'pbr',False,0.,False,False),
('02-mated-assembly',(.90,.35,.47),(.025,1.,0.),2.20,'pbr',False,0.,True,False),
('03-neutral-recess',(.29,.31,.145),(.055,.5,.025),.32,'clay',False,0.,False,False),
('04-identical-seam-fill',(.29,.31,.145),(.055,.5,.025),.32,'clay',True,0.,False,False),
('05-contact',(.20,-.26,.09),(.027,.08,0.),.34,'clay',False,0.,False,False),
('06-identical-lift',(.20,-.26,.09),(.027,.08,0.),.34,'clay',False,.020,False,False),
('07-topology',(.80,.28,.39),(.025,.5,0.),1.1,'wire',False,0.,False,False),
('08-scale',(.42,.42,.21),(.03,.5,-.03),.67,'pbr',False,0.,False,True)
]
for q in shots:shot(*q)
(e/'render.json').write_text(json.dumps({'asset':'D-PIPE_CONDUIT-002 inert decorative closed casing','renderer':'Blender CPU Cycles 48 spp actual exported Godot geometry, native 64mm UV and exact original K004 UV0 texture inputs translated. No Godot GPU proof; upstream finish itself VALIDATING.','views':[q[0] for q in shots],'controls':'Actual geo panel and test-only seam fill plane, actual wall-contact pair shifted +20mm, actual repeated 1m decorative casing source. Plaster proof wall exact existing CC0 recovered original K-PLASTER source; not a new production dependency.','scope':'Sealed inert visual geometry only, no internals or real utility, electrical, plumbing or safety design; no gameplay collision/actual map fit.'},indent=2)+'\n')
