"""Actual Karswell native source meshes, real registered shared donor paint/scratched aluminum reference materials and original native receiver. Cycles CPU. No generated concept evidence or native GPU claim."""
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import bpy,math,json,hashlib,os,sys
P=Path(__file__).resolve().parents[1];S=Path(os.environ['KARSWELL_STOCK_ROOT']);R=Path(os.environ['KARSWELL_RECEIVER_DIR']);X=Path(os.environ['KARSWELL_RECEIVER_EXPORT']);out=P/'proof/visual';out.mkdir(exist_ok=True);paths={}
for r in json.load(open(P/'author/source-pins.json'))['shared_files']:
 f=R/'donors/textures'/Path(r['path']).name if r.get('materialized_from_exact_existing_receiver')else S/r['path'];assert f.stat().st_size==r['bytes'] and hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256'];paths[f.name]=f
# Original native exported D-SIDEWALK-003 receiver arrays from resolved exact canonical support test source.
for r in json.load(open(P/'author/receiver-pins.json'))['files']:
 f=R/r['fixture'];assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
rx=json.load(open(X));rx_sha=hashlib.sha256(X.read_bytes()).hexdigest();assert rx_sha==json.load(open(P/'author/receiver-pins.json'))['mesh_export_sha256'];assert [(x['surface'],len(x['v']),len(x['idx']))for x in rx]==[(0,4815,8868),(1,2526,4656),(2,456,576)]
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.seed=614;s.cycles.samples=100;s.cycles.max_bounces=5;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=24;s.cycles.adaptive_threshold=.015;s.render.resolution_x=780;s.render.resolution_y=550;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.05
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
mat=simple('Original worn sage-gray paint; genuine licensed existing Metal050C donor and real ground color',(.10,.15,.12),.65);t=mat.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Specular IOR Level'].default_value=.38;c=t.nodes.new('ShaderNodeTexCoord');uv=c.outputs['UV'];sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(uv,sp.inputs[0]);u=sp.outputs['X'];v=sp.outputs['Y'];rear=mathnode(t,'GREATER_THAN',u,.33);side=mathnode(t,'GREATER_THAN',u,.68);lo=add(t,.025,add(t,mul(t,rear,.34),mul(t,side,.34)));ux=mathnode(t,'MINIMUM',mathnode(t,'MAXIMUM',mathnode(t,'DIVIDE',sub(t,u,lo),.27),0.),1.);q=t.nodes.new('ShaderNodeCombineXYZ');t.links.new(ux,q.inputs[0]);t.links.new(v,q.inputs[1]);qv=q.outputs[0];dx=mul(t,sub(t,ux,.5),.22);dz=mul(t,sub(t,v,.5),.15);abx=mathnode(t,'ABSOLUTE',dx);abz=mathnode(t,'ABSOLUTE',dz);row=mathnode(t,'MINIMUM',mathnode(t,'MAXIMUM',mathnode(t,'FLOOR',mathnode(t,'DIVIDE',add(t,dz,.075),.03)),0),4)
# Exact per-opening geometry parameters used in the native color/wear mask, material evaluated from original UV chart.
def eq(val,k):return sub(t,1.,mathnode(t,'GREATER_THAN',mathnode(t,'ABSOLUTE',sub(t,val,k)),.25))
a=sub(t,.069,add(t,add(t,mul(t,.003,eq(row,1)),mul(t,.008,eq(row,2))),mul(t,.014,eq(row,4))));rad=sub(t,.0064,add(t,add(t,mul(t,.0004,eq(row,1)),mul(t,.0006,eq(row,3))),mul(t,.0009,eq(row,4))));delz=mathnode(t,'ABSOLUTE',sub(t,dz,mul(t,sub(t,row,2),.03)));delx=mathnode(t,'MAXIMUM',sub(t,abx,a),0.);slit=mathnode(t,'MAXIMUM',sub(t,mathnode(t,'SQRT',add(t,mul(t,delx,delx),mul(t,delz,delz))),rad),0.)
def tx(name,linear):
 a=tex(t,paths[name],linear,False);t.links.new(qv,a.inputs[0]);return a.outputs[0]
stock=tx('aluminum_0_Color.png',False);rough=tx('aluminum_0_Roughness.png',True);metal=tx('aluminum_0_Metalness.png',True);normal=tx('aluminum_0_NormalGL.png',True);
width=add(t,.00035,mul(t,mul(t,.0009,ss(t,rough,.14,.55)),add(t,.35,mul(t,.65,ss(t,abx,.038,.085)))));rr=t.nodes.new('ShaderNodeMapRange');rr.interpolation_type='SMOOTHSTEP';t.links.new(slit,rr.inputs['Value']);t.links.new(mul(t,width,.45),rr.inputs['From Min']);t.links.new(width,rr.inputs['From Max']);slot=sub(t,1,rr.outputs[0]);outerdist=mathnode(t,'MINIMUM',sub(t,.11,abx),sub(t,.075,abz));outer=mul(t,sub(t,1,ss(t,outerdist,.0003,.0011)),add(t,.28,mul(t,.66,ss(t,dx,.055,.105))));fold=mul(t,mul(t,ss(t,dx,.038,.090),ss(t,dz,.014,.069)),mul(t,sub(t,1,ss(t,rough,.21,.48)),.50));metal_mix=mathnode(t,'MAXIMUM',mul(t,side,.80),mathnode(t,'MINIMUM',mathnode(t,'MAXIMUM',mathnode(t,'MAXIMUM',mul(t,slot,.78),outer),fold),1.))
def mix(a,c,f):
 q=t.nodes.new('ShaderNodeMixRGB');
 for i,x in enumerate((f,a,c)):
  if isinstance(x,(int,float,tuple)):q.inputs[i].default_value=x
  else:t.links.new(x,q.inputs[i])
 return q.outputs[0]
paint=mix((.0897,.12246,.09906,1),(.14145,.19311,.15621,1),stock);paint=mix(paint,(.105,.119,.111,1),mul(t,.42,mul(t,rear,sub(t,1.,side))));metalcolor=mix(stock,(.39,.41,.40,1),.27);geo=t.nodes.new('ShaderNodeNewGeometry');sep=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(geo.outputs['Position'],sep.inputs[0]);contact=mul(t,sub(t,1.,ss(t,sep.outputs['Z'],.001,.015)),add(t,.09,mul(t,.14,sub(t,1.,ss(t,rough,.2,.55)))));du=tex(t,paths['TEX_URB_Concrete_Cast_001_BaseColor.png']);vv=t.nodes.new('ShaderNodeVectorMath');vv.operation='ADD';t.links.new(scale(t,geo.outputs['Position'],(1/1.4,1/1.4,1)),vv.inputs[0]);vv.inputs[1].default_value=(.16,.32,0);t.links.new(vv.outputs[0],du.inputs[0]);color=mix(mix(paint,metalcolor,metal_mix),du.outputs[0],contact);t.links.new(color,b.inputs['Base Color']);rq=add(t,mix(add(t,.48,mul(t,.34,rough)),add(t,.31,mul(t,.42,rough)),metal_mix),mul(t,.25,contact));t.links.new(rq,b.inputs['Roughness']);t.links.new(mul(t,mul(t,metal,metal_mix),sub(t,1,mul(t,.65,contact))),b.inputs['Metallic']);nn=t.nodes.new('ShaderNodeNormalMap');t.links.new(add(t,.24,mul(t,.24,metal_mix)),nn.inputs[0]);t.links.new(normal,nn.inputs[1]);t.links.new(nn.outputs[0],b.inputs['Normal'])
clay=simple('actual gray surfaces no image or bump',(.38,.38,.38),.78);wire=simple('real triangles',(.4,.4,.4));t=wire.node_tree;ww=t.nodes.new('ShaderNodeWireframe');ww.use_pixel_size=True;ww.inputs[0].default_value=.55;mx=t.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.43,.44,.45,1);mx.inputs[2].default_value=(.022,.032,.041,1);t.links.new(ww.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
objs={}
for tier in ['Near','Far']:
 p=P/'production/meshes'/f'SM_URB_Karswell_{tier}.obj';assert hashlib.sha256(p.read_bytes()).hexdigest()==json.load(open(P/'proof/source-geometry.json'))[tier]['mesh_sha256'];bpy.ops.wm.obj_import(filepath=str(p),forward_axis='NEGATIVE_Z',up_axis='Y');o=bpy.context.selected_objects[0];o.name='actual original '+tier;objs[tier]=o;assign(o,mat);assert len(o.data.polygons)==[6432,2688][tier=='Far']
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
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.085+(i+.5)*.010,-.112,.001));o=bpy.context.object;o.name='actual scale cube '+str(i);o.dimensions=(.010,.007,.002);assign(o,dark if i%2 else white);bars.append(o)
views={'beauty':((.28,.30,.25),(0,0,.014),48),'alternate':((-.30,-.23,.145),(0,0,.014),42),'neutral':((.28,.30,.25),(0,0,.014),48),'clay':((.28,.30,.25),(0,0,.014),48),'wire':((.012,-.014,.49),(0,0,.014),45),'scale':((.0003,-.035,.64),(0,-.035,0),42),'far':((.28,.30,.25),(0,0,.014),48),'eye-height':((.21,.47,1.60),(0,0,.014),40)}
for label,(pos,aim,lens)in views.items():
 if '--'in sys.argv and label not in sys.argv[sys.argv.index('--')+1:]:continue
 gray=label in('clay','wire','far');cam.location=pos;cam.data.lens=lens;cam.data.type='ORTHO'if label=='scale'else'PERSP';cam.data.ortho_scale=.40;look(cam,aim)
 for k,o in objs.items():o.hide_render=k!=('Far'if label=='far'else'Near');assign(o,wire if label=='wire'else clay if gray else mat)
 for i,o in enumerate(groundobj):assign(o,clay if gray else gmats[i])
 for o in bars:o.hide_render=label!='scale'
 sun.location=(-.72,-.32,.13)if gray else ((.32,.47,.77)if label=='neutral'else(-.62,-.4,.30));look(sun,(0,0,0));sun.data.color=(1,1,1)if gray or label=='neutral'else(1,.91,.8);key.hide_render=gray;rim.hide_render=gray or label=='neutral';bg.inputs[1].default_value=.24 if gray else(.68 if label=='neutral'else .48);s.cycles.samples=100 if not gray else 56
 if label=='scale':
  bpy.context.view_layer.update();vis=[]
  for o in bars+[objs['Near']]:
   frame=[world_to_camera_view(s,cam,o.matrix_world@Vector(q))for q in o.bound_box];assert all(.025<a.x<.975 and .025<a.y<.975 for a in frame),o.name;vis.append(o.name)
  assert len(vis)==11
 f=out/(label+'.jpg');s.render.filepath=str(f);bpy.ops.render.render(write_still=True);h={'image':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'receiver_mesh_digest':rx_sha,'samples':s.cycles.samples,'camera_z_up_m':pos,'target_m':aim,'lens_mm':lens,'orthographic_width_m':.35 if label=='scale'else None,'rule_full_100mm_framed':label=='scale','resolution':[780,550],'tier':'Far'if label=='far'else'Near','actual_source_context':'Blender Cycles CPU original mesh+native receiver arrays; no Godot GPU capture.'};lg=P/'proof/render-ledger.json';j=json.load(open(lg))if lg.exists()else{};j[label]=h;lg.write_text(json.dumps(j,indent=2)+'\n');print('KARSWELL_FRAME',label,flush=True)
