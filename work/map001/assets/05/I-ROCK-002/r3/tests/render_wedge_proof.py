# Exact native geometry in a small detached exterior test fixture.
import pathlib, json, os, math, bpy
from mathutils import Vector
r=pathlib.Path(__file__).resolve().parents[1];e=r/'evidence'
native=json.loads((r/'runtime/native-meshes.json').read_text())
tex=pathlib.Path(os.environ['IROCK_PROOF_TEXTURES']).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=48;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.018;s.cycles.seed=44;s.cycles.max_bounces=4
s.render.resolution_x=790;s.render.resolution_y=540;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.35
def pb(label,color,rough):
 m=bpy.data.materials.new(label);m.use_nodes=True;n=m.node_tree.nodes;bs=n['Principled BSDF'];bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough
 return m,bs,n,m.node_tree.links
rock,bs,n,l=pb('Original mineral lamina source',(.15,.17,.165),.83)
def op(name,x,y):
 v=n.new('ShaderNodeMath');v.operation=name
 for i,a in enumerate([x,y]):
  if hasattr(a,'is_output'):l.new(a,v.inputs[i])
  else:v.inputs[i].default_value=a
 return v.outputs[0]
def mix(f,a,b):
 v=n.new('ShaderNodeMixRGB');v.blend_type='MIX';l.new(f,v.inputs[0])
 for i,k in [(1,a),(2,b)]:
  if hasattr(k,'is_output'):l.new(k,v.inputs[i])
  else:v.inputs[i].default_value=(*k,1)
 return v.outputs[0]
attr=n.new('ShaderNodeAttribute');attr.attribute_name='MineralMasks';sep=n.new('ShaderNodeSeparateColor');l.new(attr.outputs['Color'],sep.inputs['Color']);face,ox,seam=(sep.outputs[k] for k in ['Red','Green','Blue'])
img=n.new('ShaderNodeTexImage');img.image=bpy.data.images.load(str(r/'source/SlateSkin_80mm.png'));img.image.colorspace_settings.name='Non-Color';img.extension='REPEAT'
uv=n.new('ShaderNodeTexCoord');scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=7.0;l.new(uv.outputs['UV'],scale.inputs[0]);l.new(scale.outputs['Vector'],img.inputs['Vector']);sk=n.new('ShaderNodeSeparateColor');l.new(img.outputs['Color'],sk.inputs[0]);h,rr,mt=(sk.outputs[k] for k in ['Red','Green','Blue'])
c=mix(face,(.068,.079,.079),(.185,.194,.180));c=mix(op('MULTIPLY',.84,op('MULTIPLY',ox,mt)),c,(.157,.111,.074))
lum=op('SUBTRACT',op('ADD',.62,op('MULTIPLY',.67,mt)),op('MULTIPLY',.13,seam))
ss=n.new('ShaderNodeVectorMath');ss.operation='SCALE';l.new(c,ss.inputs[0]);l.new(lum,ss.inputs['Scale']);l.new(ss.outputs[0],bs.inputs['Base Color'])
l.new(op('SUBTRACT',op('ADD',.79,op('MULTIPLY',.33,op('SUBTRACT',rr,.5))),op('MULTIPLY',.07,seam)),bs.inputs['Roughness'])
bs.inputs['Specular IOR Level'].default_value=.33
bum=n.new('ShaderNodeBump');bum.inputs['Distance'].default_value=.00048;bum.inputs['Strength'].default_value=1.;l.new(h,bum.inputs['Height']);l.new(bum.outputs[0],bs.inputs['Normal'])
def road_material():
 mat,b,nodes,links=pb('Detached Asphalt033 original PBR, recovered CC0',(.095,.082,.061),.85)
 def x(fn,cs):
  im=nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(tex/fn),check_existing=True);im.image.colorspace_settings.name=cs;im.extension='REPEAT';return im.outputs['Color']
 col=x('Asphalt033_2K-PNG_Color.png','sRGB');rough=x('Asphalt033_2K-PNG_Roughness.png','Non-Color');normal=x('Asphalt033_2K-PNG_NormalGL.png','Non-Color');ao=x('Asphalt033_2K-PNG_AmbientOcclusion.png','Non-Color')
 mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.25;links.new(col,mix.inputs[1]);links.new(ao,mix.inputs[2]);links.new(mix.outputs[0],b.inputs['Base Color']);links.new(rough,b.inputs['Roughness'])
 norm=nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.75;links.new(normal,norm.inputs['Color']);links.new(norm.outputs[0],b.inputs['Normal']);return mat
asphalt=road_material()
clay,_,_,_=pb('Neutral single clay material',(.28,.282,.272),.78)
wire,b,nw,lw=pb('Exact mesh topology',(.3,.33,.30),.72)
q=nw.new('ShaderNodeWireframe');q.use_pixel_size=True;q.inputs[0].default_value=.60
m=nw.new('ShaderNodeMixRGB');m.inputs[1].default_value=(.43,.45,.43,1);m.inputs[2].default_value=(.012,.021,.021,1);lw.new(q.outputs[0],m.inputs[0]);lw.new(m.outputs[0],b.inputs['Base Color'])
def geom(label,g):
 cv=lambda p:(p[0],-p[2],p[1]);vs=[cv(p) for p in g['p']];ii=g['idx'];fs=[(ii[i],ii[i+2],ii[i+1]) for i in range(0,len(ii),3)]
 me=bpy.data.meshes.new(label);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new(label,me);s.collection.objects.link(ob);me.materials.append(rock)
 for p in me.polygons:p.use_smooth=True
 me.normals_split_custom_set_from_vertices([cv(p) for p in g['n']])
 ac=me.color_attributes.new(name='MineralMasks',type='FLOAT_COLOR',domain='POINT')
 for i,row in enumerate(g['c']):ac.data[i].color=(*row,1)
 uv=me.uv_layers.new(name='Exact native UV')
 for p in me.polygons:
  for j in p.loop_indices:uv.data[j].uv=g['u'][me.loops[j].vertex_index]
 return ob
a=geom('Near native three fracture pieces',native['near']);b=geom('Far native three fracture pieces',native['far']);b.hide_render=True
# Level host is for controlled grade proof, not a new environment asset.
bpy.ops.mesh.primitive_plane_add(size=4,location=(0,0,0));host=bpy.context.object;host.name='Detached original asphalt contact';host.data.materials.append(asphalt)
uv=host.data.uv_layers.active
for p in host.data.polygons:
 for j in p.loop_indices:
  pt=host.data.vertices[host.data.loops[j].vertex_index].co
  uv.data[j].uv=(pt.x/2.5+.28,pt.y/2.5+.43)
world=bpy.data.worlds.new('Cool sky ambient');world.use_nodes=True;bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.65,.75,.83,1);bg.inputs[1].default_value=.25;s.world=world
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,p,energy,size,color):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=p;aim(o,(0,0,.015));return o
key=area('Low broad directional daylight',(-.83,-.56,.47),19,.37,(1.,.882,.74))
fill=area('Sky reflected',(.41,.85,.92),27,.86,(.75,.88,1))
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.clip_start=.005;cam.data.clip_end=20
def pbr_box(name,p,dims,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);ob=bpy.context.object;ob.name=name;ob.dimensions=dims;ob.data.materials.append(mat);return ob
dark,_,_,_=pb('Viewer scale charcoal',(.045,.046,.042),.80);cream,_,_,_=pb('Viewer scale cream',(.76,.73,.68),.8)
markers=[pbr_box('Actual 0.1m scale block',(-.17+.1*k,-.25,.003),(.10,.021,.005),dark if k%2 else cream) for k in range(5)]
for o in markers:o.hide_render=True
def shot(name,xyz,target,scale,mat='pbr',lift=0.,lod=False,marker=False,persp=False):
 a.hide_render=lod;b.hide_render=not lod
 for k in [a,b]:
  k.location.z=lift;k.active_material=clay if mat=='clay' else wire if mat=='wire' else rock
 host.active_material=clay if mat=='clay' else asphalt
 for m in markers:m.hide_render=not marker
 cam.location=xyz;aim(cam,target);cam.data.type='PERSP' if persp else 'ORTHO';cam.data.ortho_scale=scale;cam.data.lens=50 if persp else 38
 s.render.filepath=str(e/(name+'.png'));bpy.ops.render.render(write_still=True)
shots=[
('01-beauty',(.48,-.52,.48),(.013,-.025,.02),.62,'pbr',0.,False,False,False),
('02-alternate',(-.36,.58,.32),(.02,-.02,.026),.61,'pbr',0.,False,False,False),
('03-neutral-clay',(.38,-.45,.21),(.006,-.012,.022),.62,'clay',0.,False,False,False),
('04-identical-raised-clay',(.38,-.45,.21),(.006,-.012,.022),.62,'clay',.052,False,False,False),
('05-topology',(.30,-.25,.67),(.015,-.015,.025),.63,'wire',0.,False,False,False),
('06-lod-matched',(.48,-.52,.48),(.013,-.025,.02),.62,'pbr',0.,True,False,False),
('07-scale',(.06,-.31,.76),(.020,-.015,.02),.70,'pbr',0.,False,True,False),
('08-first-person',(.31,-.75,1.55),(.017,-.016,.029),.68,'pbr',0.,False,False,True),
('09-fracture-grazing',(.08,-.34,.112),(-.035,.004,.044),.20,'pbr',0.,False,False,False)
]
shots=[shots[0],shots[2]]
for a0 in shots:shot(*a0)
(e/'renderer.json').write_text(json.dumps({'asset':'I-ROCK-002 R3 narrow wedge candidate','renderer':'Blender Cycles CPU, 48 samples actual exported Godot ArrayMesh vertices, normals, UV, material mask; translated native PBR, no Godot pixel or target-hardware claim','pictures':[t[0] for t in shots],'image_size':[790,540],'material':'Original authored packed slate microheight/roughness/tone; photo-free mineral interpretation, not photogrammetric evidence. AmbientCG Asphalt033 CC0 detached contact test only, not part of new production files.','clay_control':'Identical geometry and camera moved vertically by .052 m; original clay physical fragment detail otherwise exact','native_lod_pair':True,'native_first_person_height_m':1.55},indent=2)+'\n')
