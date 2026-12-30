"""Actual supplemental paired original native-source visual fixture. No new assets counted. Real archived source meshes and four PBR maps per original source, original native receiving sidewalk. Blender Cycles CPU, not a Godot framebuffer or new art certification."""
from pathlib import Path
from mathutils import Vector,Matrix
import bpy,os,sys,math,json,hashlib,zipfile,re
P=Path(__file__).resolve().parents[1];checkout=Path(os.environ['MASONRY_EXACT_CHECKOUT']);archive=Path(os.environ['MASONRY_ORIGINAL_ARCHIVES']);R=Path(os.environ['MASONRY_RECEIVER']);X=Path(os.environ['MASONRY_RECEIVER_EXPORT']);out=P/'proof/visual';out.mkdir(exist_ok=True);j=json.load(open(P/'author/original-runtime-closure-pins.json'));cfg=json.load(open(P/'author/layout.json'));sourcep={x['path']:x for x in j['files']};zs={}
for q in j['archive_ids']:
 path=archive/q['name'];assert hashlib.file_digest(open(path,'rb'),'sha256').hexdigest()==q['whole_sha256'];zs[q['name']]=zipfile.ZipFile(path)
for r in j['files']:
 f=checkout/r['path'];v=f.read_bytes();assert hashlib.sha256(v).hexdigest()==r['sha256']and v==zs[r['source_archive']].read(r['path'])
for q in zs.values():q.close()
# Original native exported D-SIDEWALK-003 receiver arrays from resolved exact canonical support test source.
for r in json.load(open(P/'author/receiver-pins.json'))['files']:
 f=R/r['fixture'];assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
rx=json.load(open(X));rx_sha=hashlib.sha256(X.read_bytes()).hexdigest();assert rx_sha==json.load(open(P/'author/receiver-pins.json'))['mesh_export_sha256'];assert [(x['surface'],len(x['v']),len(x['idx']))for x in rx]==[(0,4815,8868),(1,2526,4656),(2,456,576)]
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.seed=1204;s.cycles.samples=100;s.cycles.max_bounces=5;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=24;s.cycles.adaptive_threshold=.015;s.render.resolution_x=740;s.render.resolution_y=510;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.05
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
clay=simple('actual gray surfaces no image or bump',(.38,.38,.38),.78);wire=simple('real triangles',(.4,.4,.4));t=wire.node_tree;ww=t.nodes.new('ShaderNodeWireframe');ww.use_pixel_size=True;ww.inputs[0].default_value=.55;mx=t.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.43,.44,.45,1);mx.inputs[2].default_value=(.022,.032,.041,1);t.links.new(ww.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
objs={};mats={};witness={}
concept=(P/'production/PF_Map001_SupplementaryMasonryPair_001.tscn').read_text();trs=[list(map(float,x.split(',')))for x in re.findall(r'transform = Transform3D\(([^)]+)\)',concept)];assert len(trs)==2
B=Matrix(((1,0,0),(0,0,-1),(0,1,0)));C=B.inverted()
for i,r in enumerate(cfg['components']):
 title=r['name'];root=checkout/'work/map001/assets'/Path(r['source_scene']).parent;mesh=root/'meshes'/(r['mesh_prefix']+'Near.obj');bpy.ops.wm.obj_import(filepath=str(mesh),forward_axis='NEGATIVE_Z',up_axis='Y');o=bpy.context.selected_objects[0];o.name=title;objs[title]=o;assert len(o.data.polygons)==r['triangles'][0]
 tr=trs[i];basis=Matrix(((tr[0],tr[3],tr[6]),(tr[1],tr[4],tr[7]),(tr[2],tr[5],tr[8])));rot=(B@basis@C).to_4x4();translate=Matrix.Translation(B@Vector(tr[9:12]));old=o.matrix_world.copy();o.matrix_world=translate@rot@old;bpy.context.view_layer.update()
 # Direct independent transform check uses ten actual OBJ source vertices rather than guessed rotation sign; transformed mesh bounds registered.
 raw=[Vector(tuple(map(float,l.split()[1:])))for l in mesh.read_text().splitlines()if l.startswith('v ')];expected=[B@(basis@v+Vector(tr[9:12]))for v in raw];actual=[o.matrix_world@v.co for v in o.data.vertices];lo=lambda pts:[min(v[i]for v in pts)for i in range(3)];hi=lambda pts:[max(v[i]for v in pts)for i in range(3)];L,U=lo(expected),hi(expected);l,u=lo(actual),hi(actual);diff=max(abs(p-q)for p,q in zip(L+U,l+u));assert diff<.00005,(title,L,U,l,u);witness[title]={'original_source_obj_sha256':hashlib.sha256(mesh.read_bytes()).hexdigest(),'source_godot_basis_columns':tr[:9],'local_godot_translation_m':tr[9:],'actual_Blender_converted_bounds_m':[l,u],'independent_analytic_source_transform_bounds_m':[L,U],'max_bound_error_m':diff,'source_near_triangles':len(o.data.polygons)}
 mat=simple('Original exact '+title+' PBR atlas',(.32,.30,.28),.78);mats[title]=mat;t=mat.node_tree;bs=t.nodes['Principled BSDF'];bs.inputs['Metallic'].default_value=0.;bs.inputs['Specular IOR Level'].default_value=.35
 for ch,key in [('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal'),('AO','AO')]:
  q=tex(t,root/'maps'/(r['map_prefix']+ch+'.png'),key!='Base Color',False)
  if key=='Normal':nn=t.nodes.new('ShaderNodeNormalMap');nn.inputs[0].default_value=.73;t.links.new(q.outputs[0],nn.inputs[1]);t.links.new(nn.outputs[0],bs.inputs[key])
  elif key=='AO':pass
  else:t.links.new(q.outputs[0],bs.inputs[key])
 assign(o,mat)
(P/'proof/actual-source-transform-render-witness.json').write_text(json.dumps(witness,indent=2)+'\n')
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
views={'beauty':((.31,.36,.29),(.009,-.015,.014),43),'clay':((.31,.36,.29),(.009,-.015,.014),43)}
for label,(pos,target,lens)in views.items():
 if '--'in sys.argv and label not in sys.argv[sys.argv.index('--')+1:]:continue
 gray=label=='clay';cam.location=pos;cam.data.lens=lens;look(cam,target);s.cycles.samples=90 if not gray else 52;sun.location=(-.75,.21,.17)if gray else(-.62,-.4,.30);look(sun,(0,0,0));sun.data.energy=1.9;sun.data.color=(1,1,1)if gray else(1,.91,.8);key.hide_render=gray;rim.hide_render=gray;bg.inputs[1].default_value=.28 if gray else .48
 for k,o in objs.items():assign(o,clay if gray else mats[k]);o.hide_render=False
 for i,o in enumerate(groundobj):assign(o,clay if gray else gmats[i])
 f=out/(label+'.jpg');s.render.filepath=str(f);bpy.ops.render.render(write_still=True);ledger=P/'proof/render-ledger.json';q=json.load(open(ledger))if ledger.exists()else{};q[label]={'file':f.name,'image_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'actual_archived_source_geometry_and_transforms_verified':True,'native_receiver_export_sha256':rx_sha,'samples_max':s.cycles.samples,'camera_m_blender_z_up':pos,'target':target,'lens_mm':lens,'resolution':[740,510],'actual_source_blender_only':True};ledger.write_text(json.dumps(q,indent=2)+'\n');print('MASONRY_ACTUAL_FRAME',label,flush=True)
