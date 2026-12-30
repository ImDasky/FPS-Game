"""Actual original production OBJ, exact receiver mesh from the verified native sidewalk export and actual owned shared texture data. Offline reference source optics, not Godot GPU image. No generated concept image or paint-over."""
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import bpy,math,json,hashlib,os,sys
P=Path(__file__).resolve().parents[1];S=Path(os.environ['ORMS_SHARED']);R=Path(os.environ['ORMS_RECEIVER_DIR']);X=Path(os.environ['ORMS_RECEIVER_EXPORT']);out=P/'proof/visual';out.mkdir(exist_ok=True)
pins=json.load(open(P/'author/shared-source-pins.json'))['files'];paths={}
for r in pins:
 f=R/'donors/textures'/Path(r['path']).name if 'Concrete_Cast' in r['path']else S/r['path'];assert len(f.read_bytes())==r['bytes'] and hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256'];paths[f.name]=f
# Original native exported D-SIDEWALK-003 receiver arrays from resolved exact canonical support test source.
for r in json.load(open(P/'author/receiver-pins.json'))['files']:
 f=R/r['fixture'];assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
rx=json.load(open(X));rx_sha=hashlib.sha256(X.read_bytes()).hexdigest();assert rx_sha==json.load(open(P/'author/receiver-pins.json'))['exact_native_triangle_array_export_sha256'];assert [(x['surface'],len(x['v']),len(x['idx']))for x in rx]==[(0,4815,8868),(1,2526,4656),(2,456,576)]
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.seed=335;s.cycles.samples=96;s.cycles.max_bounces=5;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=24;s.cycles.adaptive_threshold=.015;s.render.resolution_x=780;s.render.resolution_y=550;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.05
w=bpy.data.worlds.new('overhead outdoor sky');w.use_nodes=True;s.world=w;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.73,.83,.95,1);bg.inputs[1].default_value=.52
def simple(name,c,r=.7):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
def assign(o,m):o.data.materials.clear();o.data.materials.append(m)
def gd(v):return Vector((v[0],-v[2],v[1]))
def tex(t,p,linear=False,repeat=True):
 n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(p),check_existing=True);n.image.colorspace_settings.name='Non-Color'if linear else'sRGB';n.extension='REPEAT'if repeat else'EXTEND';return n
def mathnode(t,op,a,b=None):
 n=t.nodes.new('ShaderNodeMath');n.operation=op
 for i,x in enumerate([a,b]):
  if x is None:continue
  if isinstance(x,(int,float)):n.inputs[i].default_value=x
  else:t.links.new(x,n.inputs[i])
 return n.outputs[0]
def mul(t,a,b):return mathnode(t,'MULTIPLY',a,b)
def add(t,a,b):return mathnode(t,'ADD',a,b)
def sub(t,a,b):return mathnode(t,'SUBTRACT',a,b)
def scale(t,a,b):
 n=t.nodes.new('ShaderNodeVectorMath');n.operation='MULTIPLY';t.links.new(a,n.inputs[0]);n.inputs[1].default_value=b;return n.outputs['Vector']
def ss(t,val,lo,hi):
 n=t.nodes.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';n.inputs['From Min'].default_value=lo;n.inputs['From Max'].default_value=hi;t.links.new(val,n.inputs['Value']);return n.outputs['Result']
mat=simple('Exact authored original polymer maps and localized actual contact dust',(.045,.045,.043),.66);t=mat.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Specular IOR Level'].default_value=.37;c=t.nodes.new('ShaderNodeTexCoord');uv=c.outputs['UV'];sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(uv,sp.inputs[0]);u=sp.outputs['X'];g=t.nodes.new('ShaderNodeNewGeometry');xyz=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(g.outputs['Position'],xyz.inputs[0]);ground=sub(t,1,ss(t,xyz.outputs['Z'],.001,.011));angle=mul(t,u,math.tau*20);ridge=mathnode(t,'POWER',add(t,.5,mul(t,.5,mathnode(t,'COSINE',add(t,angle,mul(t,.09,mathnode(t,'SINE',mul(t,15,u))))))),1.35);pocket=add(t,.55,mul(t,.45,mathnode(t,'COSINE',angle)));ex=mul(t,ss(t,u,.3,.9),sub(t,1,ss(t,u,.93,1.)));dust=add(t,mul(t,ground,add(t,.14,mul(t,.12,sub(t,1,pocket)))),mul(t,mul(t,.028,sub(t,1,ridge)),ex));
base=tex(t,paths['TEX_URB_RibbedGraphite_004_BaseColor.png']);t.links.new(scale(t,uv,(3.,1.,1.)),base.inputs[0]);m=t.nodes.new('ShaderNodeMixRGB');t.links.new(dust,m.inputs[0]);t.links.new(base.outputs['Color'],m.inputs[1]);d=tex(t,paths['TEX_URB_Concrete_Cast_001_BaseColor.png']);uvnode=t.nodes.new('ShaderNodeVectorMath');uvnode.operation='ADD';t.links.new(scale(t,g.outputs['Position'],(1/1.4,1/1.4,1.)),uvnode.inputs[0]);uvnode.inputs[1].default_value=(.2,.1,0.);t.links.new(uvnode.outputs[0],d.inputs[0]);t.links.new(d.outputs['Color'],m.inputs[2]);t.links.new(m.outputs[0],b.inputs['Base Color']);r=tex(t,paths['TEX_URB_MouldLay_003_Roughness.png'],True);t.links.new(scale(t,uv,(4.,2.,1.)),r.inputs[0]);rr=add(t,add(t,.39,mul(t,.26,r.outputs['Color'])),add(t,mul(t,.20,ground),sub(t,mul(t,.085,sub(t,1,ridge)),mul(t,.055,ridge))));t.links.new(rr,b.inputs['Roughness']);n=tex(t,paths['TEX_URB_RibbedGraphite_004_NormalGL_Micro.png'],True);t.links.new(scale(t,uv,(5.7,1.5,1.)),n.inputs[0]);nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.18;t.links.new(n.outputs[0],nm.inputs[1]);t.links.new(nm.outputs[0],b.inputs['Normal'])
clay=simple('actual gray surfaces no image or bump',(.38,.38,.38),.78);wire=simple('real triangles',(.4,.4,.4));t=wire.node_tree;ww=t.nodes.new('ShaderNodeWireframe');ww.use_pixel_size=True;ww.inputs[0].default_value=.55;mx=t.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.43,.44,.45,1);mx.inputs[2].default_value=(.022,.032,.041,1);t.links.new(ww.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
objs={}
for tier in ['Near','Far']:
 p=P/'production/meshes'/f'SM_URB_Ormsgate_{tier}.obj';assert hashlib.sha256(p.read_bytes()).hexdigest()==json.load(open(P/'proof/source-geometry.json'))[tier]['mesh_sha256'];bpy.ops.wm.obj_import(filepath=str(p),forward_axis='NEGATIVE_Z',up_axis='Y');o=bpy.context.selected_objects[0];o.name='actual original '+tier;objs[tier]=o;assign(o,mat);assert len(o.data.polygons)==[12880,3888][tier=='Far']
# Actual native sidewalk surface arrays (not a fake flat illustration).
faces=[];gmats=[];groundobj=[];pivot=gd([1.646,.1,-1.563])
for z in rx:
 i=z['surface'];v=[gd(x)-pivot for x in z['v']];ix=z['idx'];f=[(ix[j],ix[j+2],ix[j+1])for j in range(0,len(ix),3)];me=bpy.data.meshes.new('exact native receiver '+str(i));me.from_pydata(v,[],f);me.update();ob=bpy.data.objects.new(me.name,me);s.collection.objects.link(ob);groundobj.append(ob);uvs=me.uv_layers.new().data
 for lp in me.loops:
  a,b=z['uv'][lp.vertex_index];uvs[lp.index].uv=(a,1-b)
 for face in me.polygons:face.use_smooth=True
 me.normals_split_custom_set_from_vertices([gd(n)for n in z['n']]);m=simple('exact shared sidewalk surfaces '+str(i),(.3,.3,.3));gmats.append(m);assign(ob,m);t=m.node_tree;b=t.nodes['Principled BSDF'];prefix='TEX_URB_Curb_Limestone_001_'if i==1 else'TEX_URB_Concrete_Cast_001_';
 for ch,key in [('Base'if i==1 else'BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')]:
  k=tex(t,R/'donors/textures'/(prefix+ch+'.png'),key!='Base Color',i!=1)
  if key=='Normal':q=t.nodes.new('ShaderNodeNormalMap');q.inputs[0].default_value=.65;t.links.new(k.outputs[0],q.inputs[1]);t.links.new(q.outputs[0],b.inputs[key])
  else:t.links.new(k.outputs[0],b.inputs[key])
def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,pos,size,power,color):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.name=name;o.data.shape='RECTANGLE';o.data.size=size[0];o.data.size_y=size[1];o.data.energy=power;o.data.color=color;look(o,(.01,.0,.009));return o
bpy.ops.object.light_add(type='SUN',location=(-.62,-.4,.30));sun=bpy.context.object;sun.data.energy=1.8;sun.data.angle=.11;sun.data.color=(1,.91,.8);look(sun,(0,0,0));key=light('broad reflected light',(-.12,.24,.30),(.24,.3),5.2,(.85,.92,1));rim=light('opposite bounce',(.27,-.12,.25),(.11,.22),1.8,(1,.94,.87));bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.clip_start=.001;cam.data.clip_end=30;cam.data.sensor_width=36
bars=[];dark=simple('metric witness dark',(.025,.028,.03),.7);white=simple('metric witness pale',(.82,.82,.80),.7)
for i in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.10+(i+.5)*.010,-.13,.001));o=bpy.context.object;o.name='actual scale cube '+str(i);o.dimensions=(.010,.007,.002);assign(o,dark if i%2 else white);bars.append(o)
views={'beauty':((-.28,-.34,.27),(.008,.005,.012),47),'alternate':((.19,.265,.13),(.008,.008,.013),40),'neutral':((-.28,-.34,.27),(.008,.005,.012),47),'clay':((-.28,-.34,.27),(.008,.005,.012),47),'wire':((.006,-.015,.44),(.008,.005,.012),42),'scale':((.003,-.029,.7),(.003,-.029,0),42),'far':((-.28,-.34,.27),(.008,.005,.012),47),'eye-height':((-.27,-.42,1.60),(.008,.005,.012),40)}
for label,(pos,aim,lens)in views.items():
 if '--'in sys.argv and label not in sys.argv[sys.argv.index('--')+1:]:continue
 gray=label in('clay','wire','far');cam.location=pos;cam.data.lens=lens;cam.data.type='ORTHO'if label=='scale'else'PERSP';cam.data.ortho_scale=.35;look(cam,aim)
 for k,o in objs.items():o.hide_render=k!=('Far'if label=='far'else'Near');assign(o,wire if label=='wire'else clay if gray else mat)
 for i,o in enumerate(groundobj):assign(o,clay if gray else gmats[i])
 for o in bars:o.hide_render=label!='scale'
 sun.location=(-.72,-.32,.13)if gray else ((.32,.47,.77)if label=='neutral'else(-.62,-.4,.30));look(sun,(0,0,0));sun.data.color=(1,1,1)if gray or label=='neutral'else(1,.91,.8);key.hide_render=gray;rim.hide_render=gray or label=='neutral';bg.inputs[1].default_value=.24 if gray else(.68 if label=='neutral'else .48);s.cycles.samples=96 if not gray else 52
 if label=='scale':
  bpy.context.view_layer.update();vis=[]
  for o in bars+[objs['Near']]:
   frame=[world_to_camera_view(s,cam,o.matrix_world@Vector(q))for q in o.bound_box];assert all(.025<a.x<.975 and .025<a.y<.975 for a in frame),o.name;vis.append(o.name)
  assert len(vis)==11
 f=out/(label+'.jpg');s.render.filepath=str(f);bpy.ops.render.render(write_still=True);h={'image':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'receiver_mesh_digest':rx_sha,'samples':s.cycles.samples,'camera_z_up_m':pos,'target_m':aim,'lens_mm':lens,'orthographic_width_m':.35 if label=='scale'else None,'rule_full_100mm_framed':label=='scale','resolution':[780,550],'tier':'Far'if label=='far'else'Near','actual_source_context':'Blender Cycles CPU original mesh+native receiver arrays; no Godot GPU capture.'};lg=P/'proof/render-ledger.json';j=json.load(open(lg))if lg.exists()else{};j[label]=h;lg.write_text(json.dumps(j,indent=2)+'\n');print('ORMGATE_FRAME',label,flush=True)
