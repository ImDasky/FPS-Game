"""Farthill actual physical cove-tile render. Real licensed original registered quarry-surface PBR, actual native mesh and original native sidewalk; Blender Cycles CPU, not native graphics. The fracture finish is explicitly authored from analogous licensed ceramic, not a fracture scan."""
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import bpy,math,json,hashlib,os,sys
P=Path(__file__).resolve().parents[1];S=Path(os.environ['FARTHILL_STOCK_DIR']);R=Path(os.environ['FARTHILL_RECEIVER_DIR']);X=Path(os.environ['FARTHILL_RECEIVER_EXPORT']);out=P/'proof/visual';out.mkdir(exist_ok=True)
paths={}
for r in json.load(open(P/'author/source-pins.json'))['shared_files']:
 f=S/Path(r['path']).name;assert f.stat().st_size==r['bytes'] and hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256'];paths[f.name]=f
# Original native exported D-SIDEWALK-003 receiver arrays from resolved exact canonical support test source.
for r in json.load(open(P/'author/receiver-pins.json'))['files']:
 f=R/r['fixture'];assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
rx=json.load(open(X));rx_sha=hashlib.sha256(X.read_bytes()).hexdigest();assert rx_sha==json.load(open(P/'author/receiver-pins.json'))['mesh_export_sha256'];assert [(x['surface'],len(x['v']),len(x['idx']))for x in rx]==[(0,4815,8868),(1,2526,4656),(2,456,576)]
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.seed=583;s.cycles.samples=100;s.cycles.max_bounces=5;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=24;s.cycles.adaptive_threshold=.015;s.render.resolution_x=780;s.render.resolution_y=550;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.05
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
mat=simple('Original quarry ceramic PBR and authored separate broken-body interpretation',(.18,.06,.03),.66);t=mat.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Specular IOR Level'].default_value=.34;c=t.nodes.new('ShaderNodeTexCoord');uv=c.outputs['UV'];se=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(uv,se.inputs[0]);u=se.outputs['X'];v=se.outputs['Y'];rear=mathnode(t,'GREATER_THAN',u,.33);edge=mathnode(t,'GREATER_THAN',u,.68);left=add(t,.025,add(t,mul(t,rear,.34),mul(t,edge,.34)));uu=mathnode(t,'MINIMUM',mathnode(t,'MAXIMUM',mathnode(t,'DIVIDE',sub(t,u,left),.27),0.),1.);px=add(t,625.5/2048,mul(t,uu,164/2048));py=sub(t,1.,add(t,995.5/2048,mul(t,sub(t,1.,v),164/2048)));vec=t.nodes.new('ShaderNodeCombineXYZ');t.links.new(px,vec.inputs[0]);t.links.new(py,vec.inputs[1]);coord=vec.outputs[0]
base=tex(t,paths['dirty_tiles_diff_2k.jpg'],False,False);t.links.new(coord,base.inputs[0]);arm=tex(t,paths['dirty_tiles_arm_2k.jpg'],True,False);t.links.new(coord,arm.inputs[0]);n=tex(t,paths['dirty_tiles_nor_gl_2k.jpg'],True,False);t.links.new(coord,n.inputs[0]);sep=t.nodes.new('ShaderNodeSeparateColor');t.links.new(arm.outputs[0],sep.inputs[0]);
def mix(a,c,f):
 q=t.nodes.new('ShaderNodeMixRGB');
 for i,x in enumerate((f,a,c)):
  if isinstance(x,(int,float,tuple)):q.inputs[i].default_value=x
  else:t.links.new(x,q.inputs[i])
 return q.outputs[0]
main=base.outputs[0];back=mix(main,(.24,.097,.048,1),.46);clipped=mix(main,(.37,.146,.066,1),.54);finish=mix(mix(main,back,rear),clipped,edge);t.links.new(finish,b.inputs['Base Color']);normal=t.nodes.new('ShaderNodeNormalMap');t.links.new(n.outputs[0],normal.inputs[1]);t.links.new(sub(t,.41,add(t,mul(t,rear,.19),mul(t,edge,.06))),normal.inputs[0]);t.links.new(normal.outputs[0],b.inputs['Normal']);rr=mix(mix(sep.outputs['Green'],add(t,.83,mul(t,.13,sep.outputs['Green'])),rear),add(t,.86,mul(t,.10,sep.outputs['Green'])),edge);t.links.new(rr,b.inputs['Roughness'])
clay=simple('actual gray surfaces no image or bump',(.38,.38,.38),.78);wire=simple('real triangles',(.4,.4,.4));t=wire.node_tree;ww=t.nodes.new('ShaderNodeWireframe');ww.use_pixel_size=True;ww.inputs[0].default_value=.55;mx=t.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.43,.44,.45,1);mx.inputs[2].default_value=(.022,.032,.041,1);t.links.new(ww.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
objs={}
for tier in ['Near','Far']:
 p=P/'production/meshes'/f'SM_URB_Farthill_{tier}.obj';assert hashlib.sha256(p.read_bytes()).hexdigest()==json.load(open(P/'proof/source-geometry.json'))[tier]['mesh_sha256'];bpy.ops.wm.obj_import(filepath=str(p),forward_axis='NEGATIVE_Z',up_axis='Y');o=bpy.context.selected_objects[0];o.name='actual original '+tier;objs[tier]=o;assign(o,mat);assert len(o.data.polygons)==[4832,1536][tier=='Far']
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
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.066+(i+.5)*.010,-.060,.001));o=bpy.context.object;o.name='actual scale cube '+str(i);o.dimensions=(.010,.007,.002);assign(o,dark if i%2 else white);bars.append(o)
views={'beauty':((.17,.24,.155),(0,.025,.036),51),'alternate':((-.155,-.175,.109),(0,.018,.035),42),'neutral':((.17,.24,.155),(0,.025,.036),51),'clay':((.17,.24,.155),(0,.025,.036),51),'wire':((.10,.17,.25),(0,.020,.035),45),'scale':((.0003,-.003,.62),(0,-.003,0),42),'far':((.17,.24,.155),(0,.025,.036),51),'eye-height':((.21,.47,1.60),(0,.025,.036),40)}
for label,(pos,aim,lens)in views.items():
 if '--'in sys.argv and label not in sys.argv[sys.argv.index('--')+1:]:continue
 gray=label in('clay','wire','far');cam.location=pos;cam.data.lens=lens;cam.data.type='ORTHO'if label=='scale'else'PERSP';cam.data.ortho_scale=.245;look(cam,aim)
 for k,o in objs.items():o.hide_render=k!=('Far'if label=='far'else'Near');assign(o,wire if label=='wire'else clay if gray else mat)
 for i,o in enumerate(groundobj):assign(o,clay if gray else gmats[i])
 for o in bars:o.hide_render=label!='scale'
 sun.location=(-.72,-.32,.13)if gray else ((.32,.47,.77)if label=='neutral'else(-.62,-.4,.30));look(sun,(0,0,0));sun.data.color=(1,1,1)if gray or label=='neutral'else(1,.91,.8);key.hide_render=gray;rim.hide_render=gray or label=='neutral';bg.inputs[1].default_value=.24 if gray else(.68 if label=='neutral'else .48);s.cycles.samples=100 if not gray else 56
 if label=='scale':
  bpy.context.view_layer.update();vis=[]
  for o in bars+[objs['Near']]:
   frame=[world_to_camera_view(s,cam,o.matrix_world@Vector(q))for q in o.bound_box];assert all(.025<a.x<.975 and .025<a.y<.975 for a in frame),o.name;vis.append(o.name)
  assert len(vis)==11
 f=out/(label+'.jpg');s.render.filepath=str(f);bpy.ops.render.render(write_still=True);h={'image':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'receiver_mesh_digest':rx_sha,'samples':s.cycles.samples,'camera_z_up_m':pos,'target_m':aim,'lens_mm':lens,'orthographic_width_m':.35 if label=='scale'else None,'rule_full_100mm_framed':label=='scale','resolution':[780,550],'tier':'Far'if label=='far'else'Near','actual_source_context':'Blender Cycles CPU original mesh+native receiver arrays; no Godot GPU capture.'};lg=P/'proof/render-ledger.json';j=json.load(open(lg))if lg.exists()else{};j[label]=h;lg.write_text(json.dumps(j,indent=2)+'\n');print('FARTHILL_FRAME',label,flush=True)
