"""Actual detached receiver plate for the optional Fell source visual study.
Invocation in Blender: -- native-states.json retained-D-GRATE-002-source original-Asphalt033-directory output-directory.
Godot-evaluated R2 near mesh, original per-vertex finish and actual 51.2 mm
skin; original Asphalt033 CC0 scan on a hole-bearing test surround. No map or
Godot framebuffer. The optional constant walk proxy is intentionally not drawn.
"""
import bpy,sys,hashlib,json,math,numpy as np
from mathutils import Vector
from pathlib import Path
vals=sys.argv[sys.argv.index('--')+1:];state,gr,road,out=map(lambda q:Path(q).resolve(),vals[:4]);d=json.loads(state.read_text());out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=80;sc.cycles.adaptive_min_samples=26;sc.cycles.adaptive_threshold=.018;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.cycles.seed=831;sc.render.resolution_x=576;sc.render.resolution_y=384;sc.render.resolution_percentage=100;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='32';sc.render.image_settings.color_mode='RGB';sc.view_settings.view_transform='Standard'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();conv=lambda a:(a[0],-a[2],a[1])
sc.world=bpy.data.worlds.new('Outdoor cool shade');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.53,.65,.80,1);bg.inputs[1].default_value=.49
sun=bpy.data.lights.new('Open winter daylight','SUN');sun.energy=2.1;sun.color=(1.,.935,.82);sun.angle=math.radians(4.5);su=bpy.data.objects.new('Detached sky sun',sun);sc.collection.objects.link(su);direction=Vector((-.47,-.64,.60)).normalized();su.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
def mat(name):
 m=bpy.data.materials.new(name);m.use_nodes=True;return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
def tex(nodes,links,p,uv,role):
 n=nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(str(p),check_existing=True);im.colorspace_settings.name=role;n.image=im;n.extension='REPEAT';links.new(uv,n.inputs['Vector']);return n
def mesh(name,verts,faces,uv,normals=None):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();ob=bpy.data.objects.new(name,m);sc.collection.objects.link(ob)
 layer=m.uv_layers.new(name='NativeUV')
 for poly in m.polygons:
  for loop in poly.loop_indices:layer.data[loop].uv=uv[m.loops[loop].vertex_index]
 if normals:
  for p in m.polygons:p.use_smooth=True
  m.normals_split_custom_set_from_vertices(normals)
 return ob,m
g=d['grate'];ix=np.array(g['idx']).reshape((-1,3))[:,[0,2,1]].tolist();ob,me=mesh('Original Godot-evaluated D-GRATE-002 Near',[conv(x)for x in g['p']],ix,g['uv'],[conv(x)for x in g['n']])
vc=me.color_attributes.new(name='NativeFinish',type='FLOAT_COLOR',domain='POINT')
for i,c in enumerate(g['col']):vc.data[i].color=(*c,1)
m,no,ln,bs=mat('Cast iron exact original finish graph / Blender adapter');ob.data.materials.append(m)
attr=no.new('ShaderNodeVertexColor');attr.layer_name='NativeFinish';t=no.new('ShaderNodeSeparateColor');ln.new(attr.outputs[0],t.inputs[0]);pol,oxide,lt=t.outputs[0],t.outputs[1],t.outputs[2]
uv=no.new('ShaderNodeTexCoord').outputs['UV'];scale=no.new('ShaderNodeVectorMath');scale.operation='SCALE';ln.new(uv,scale.inputs[0]);scale.inputs['Scale'].default_value=10.546875
skin=tex(no,ln,gr/'CastSkin_51mm.png',scale.outputs[0],'Non-Color');ch=no.new('ShaderNodeSeparateColor');ln.new(skin.outputs[0],ch.inputs[0]);H,R,O=ch.outputs[:3]
def mathn(mode,a,b):
 n=no.new('ShaderNodeMath');n.operation=mode
 for j,in_ in enumerate((a,b)):
  if isinstance(in_,(int,float)):n.inputs[j].default_value=in_
  else:ln.new(in_,n.inputs[j])
 return n.outputs[0]
def mix(f,a,b,mode='MIX'):
 n=no.new('ShaderNodeMixRGB');n.blend_type=mode
 for j,val in enumerate((f,a,b)):
  if isinstance(val,(list,tuple,int,float)):n.inputs[j].default_value=val
  else:ln.new(val,n.inputs[j])
 return n.outputs[0]
ox=mathn('MINIMUM',mathn('MULTIPLY',oxide,mathn('ADD',.61,mathn('MULTIPLY',.87,O))),.94)
color=mix(pol,(.037,.049,.049,1),(.131,.151,.150,1));color=mix(ox,color,(.104,.052,.029,1))
color=mix(1.,color,mathn('ADD',.84,mathn('MULTIPLY',.28,lt)),'MULTIPLY');ln.new(color,bs.inputs['Base Color']);rgh=mathn('ADD',mathn('SUBTRACT',.757,mathn('MULTIPLY',.292,pol)),mathn('ADD',mathn('MULTIPLY',.155,ox),mathn('MULTIPLY',.33,mathn('SUBTRACT',R,.52))));ln.new(mathn('MINIMUM',.93,mathn('MAXIMUM',.38,rgh)),bs.inputs['Roughness']);ln.new(mathn('MAXIMUM',.24,mathn('SUBTRACT',.86,mathn('MULTIPLY',.64,ox))),bs.inputs['Metallic'])
b=no.new('ShaderNodeBump');b.inputs['Distance'].default_value=.000170;b.inputs['Strength'].default_value=1.;ln.new(H,b.inputs['Height']);ln.new(b.outputs[0],bs.inputs['Normal'])
# Thin ring around the real edge. The test surface does not cover any aperture.
v=[];f=[];uvs=[]
def face(points):
 start=len(v);v.extend(points);f.append(tuple(range(start,start+len(points))));uvs.extend([(a/1.2+.15,b/1.2+.20) for a,b,c in points])
# Match the source cast outer frame: rounded .269 m half span and .051 m radius.
# A square hole left sky-colored triangles beside rounded corners in the first
# optical test. Here every original aperture remains entirely untouched.
closer=[];outer=[]
for k in range(4):
 for j in range(6):
  theta=k*math.pi*.5+j*math.pi/10.
  cx=.218 if k in (0,3) else -.218;cy=.218 if k<2 else -.218
  x=cx+.0514*math.cos(theta);y=cy+.0514*math.sin(theta)
  closer.append((x,y,-.0002));q=14./max(abs(x),abs(y));outer.append((q*x,q*y,-.0002))
for i in range(len(closer)):
 j=(i+1)%len(closer);face([closer[i],outer[i],outer[j],closer[j]])
floor,meshfloor=mesh('Detached hole-bearing pavement witness',v,f,uvs);ma,no,ln,bs=mat('Original Asphalt033 CC0 at 1.2 metre witness tile');floor.data.materials.append(ma);uv=no.new('ShaderNodeTexCoord').outputs['UV']
inputs={k:next(road.glob('Asphalt033*_'+s+'.png')) for k,s in [('col','Color'),('rough','Roughness'),('nrm','NormalGL'),('ao','AmbientOcclusion')]}
col=tex(no,ln,inputs['col'],uv,'sRGB');rough=tex(no,ln,inputs['rough'],uv,'Non-Color');nr=tex(no,ln,inputs['nrm'],uv,'Non-Color');ao=tex(no,ln,inputs['ao'],uv,'Non-Color');mul=no.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.45;ln.new(col.outputs[0],mul.inputs[1]);ln.new(ao.outputs[0],mul.inputs[2]);ln.new(mul.outputs[0],bs.inputs['Base Color']);ln.new(rough.outputs[0],bs.inputs['Roughness']);nm=no.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.62;ln.new(nr.outputs[0],nm.inputs[1]);ln.new(nm.outputs[0],bs.inputs['Normal']);bs.inputs['Specular IOR Level'].default_value=.34
# Back and vertical liner never cover the open slots, but exclude unphysical
# direct sky gaps at a low angle (the earlier isolated bottom did not).
inner=[(x,y,-.17)for x,y,z in closer];liner=[];fq=[]
for i in range(len(inner)):
 j=(i+1)%len(inner);st=len(liner);liner.extend([closer[j],closer[i],inner[i],inner[j]]);fq.append(tuple(range(st,st+4)))
db,_,_,b=mat('Matte witness recess below original grate');b.inputs['Base Color'].default_value=(.012,.015,.016,1);b.inputs['Roughness'].default_value=.90
lining,_=mesh('Inspection cutout recessed sides',liner,fq,[(0,0)]*len(liner));lining.data.materials.append(db)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-.187));bottom=bpy.context.object;bottom.scale=(1.4,1.4,.036);bottom.data.materials.append(db)
camera=bpy.data.objects.new('First person source camera',bpy.data.cameras.new('Player and diagnostic'));sc.collection.objects.link(camera);sc.camera=camera;camera.data.sensor_width=36;camera.data.clip_start=.004
poses={}
for label,at,target,lens in [('eye',(.47,-.73,1.55),(0,0,.075),49),('rake',(.41,-.63,.35),(.005,0,.085),43)]:
 camera.location=at;camera.rotation_euler=(Vector(target)-Vector(at)).to_track_quat('-Z','Y').to_euler();camera.data.lens=lens;bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();q=camera.calc_matrix_camera(deps,x=sc.render.resolution_x,y=sc.render.resolution_y)@camera.matrix_world.inverted()
 dest=out/(label+'-base.exr');sc.render.filepath=str(dest);bpy.ops.render.render(write_still=True);i=bpy.data.images.load(str(dest),check_existing=False);w,h=i.size;buf=np.empty(w*h*4,dtype=np.float32);i.pixels.foreach_get(buf);buf=buf.reshape(h,w,4)[::-1,:,:3].copy();np.save(out/(label+'-linear.npy'),buf)
 poses[label]={'projection':np.asarray(q,dtype=float).tolist(),'camera_at':list(at),'look':list(target),'lens_mm':lens,'original_EXR_sha256':sha(dest),'size':[w,h]}
(out/'native-context.json').write_text(json.dumps({'asset':'M-STEAM-002','base_proof':'Cycles CPU actual R2 mesh + original native cast parameters/skin in translated graph, original CC0 Asphalt033 on separate opt-in fixture. Not Godot pixels or an approved grate finish.','inputs':{p.name:sha(p)for p in [gr/'CastSkin_51mm.png',gr/'cast_iron.gdshader',*inputs.values()]},'native_dump_sha256':sha(state),'witness_poses':poses,'sun_direction_world_blender_from_surface':list(direction),'CPU_reference_world_linear':list(bg.inputs[0].default_value)[:3],'CPU_reference_world_strength':bg.inputs[1].default_value,'sun_strength':sun.energy,'sun_linear_rgb':list(sun.color),'spp_max':sc.cycles.samples},indent=2)+'\n')
