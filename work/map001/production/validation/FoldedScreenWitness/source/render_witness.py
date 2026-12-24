"""Blender actual Godot-exported mesh UV/normals and frozen GLSL-baked materials; no fabrication of engine pixels.
blender -b -t 4 -P render_witness.py -- native_obj_dir paint_bake_dir screen_eval_dir views_json out_dir [names,...]"""
import bpy,math,sys,hashlib,json
from pathlib import Path
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index('--')+1:];native,bake,scb,views,out=map(lambda x:Path(x).resolve(),a[:5]);out.mkdir(parents=True,exist_ok=True);sel=set(a[5].split(',')) if len(a)>5 else None
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
geo=json.loads((native/'native-witness.json').read_text());expected={x['obj']:x['sha256'] for x in geo['native_mesh_transfer']};vs=json.loads(views.read_text());scbrec=json.loads((scb/'view-evaluator.json').read_text());assert geo['pass']
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=144;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.012;s.cycles.use_denoising=False;s.cycles.seed=419;s.cycles.max_bounces=4;s.cycles.transparent_max_bounces=8
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.film_transparent=False;s.view_settings.view_transform='AgX';s.view_settings.look='None'
w=bpy.data.worlds.new('neutral controlled laboratory surround');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.44,.46,.48,1);w.node_tree.nodes['Background'].inputs[1].default_value=.28
def mmat(n,col,rv):
 m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rv;p.inputs['IOR'].default_value=1.5;return m,p
def image_node(m,path,data=False):
 nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(path));t.image.colorspace_settings.name='Non-Color' if data else 'sRGB';t.interpolation='Linear';t.extension='REPEAT';return t
paint,p=mmat('unchanged original K-PAINTED_SURFACE-003 frozen GLES output',(.09,.12,.1),.38);p.inputs['Metallic'].default_value=0;nt=paint.node_tree
for role,fn in [('Base Color','basecolor.png'),('Roughness','roughness.png'),('Normal','normalgl.png')]:
 tex=image_node(paint,bake/fn,role!='Base Color')
 if role=='Normal':
  n=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(tex.outputs['Color'],n.inputs['Color']);nt.links.new(n.outputs['Normal'],p.inputs[role])
 else:nt.links.new(tex.outputs['Color'],p.inputs[role])
clay,_=mmat('negative/neutral clay geometry control',(.32,.34,.34),.71)
def obj(name,fn,mat,front_only=False):
 path=native/fn;assert sha(path)==expected[fn];v=[];n=[];uv=[];faces=[]
 for ln in path.read_text().splitlines():
  a=ln.split()
  if a[0]=='v':v.append(tuple(map(float,a[1:])))
  elif a[0]=='vn':n.append(tuple(map(float,a[1:])))
  elif a[0]=='vt':uv.append(tuple(map(float,a[1:])))
  elif a[0]=='f':
   k=[int(z.split('/')[0])-1 for z in a[1:]];assert all(len(set(z.split('/')))==1 for z in a[1:])
   if front_only and not all(v[id][2]>.000598 for id in k):continue
   faces.append(k)
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],faces);me.update()
 for f in me.polygons:f.use_smooth=True
 me.normals_split_custom_set_from_vertices(n)
 layer=me.uv_layers.new(name='original Godot UV0')
 for l in me.loops:layer.data[l.index].uv=uv[l.vertex_index]
 o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.data.materials.append(mat);return o
shell=obj('1.2 mm return folded shell','native-shell.obj',paint);head=obj('four captured painted heads','native-heads.obj',paint)
wrong=obj('negative front faces only, no thickness or hems','native-shell.obj',paint,True);wrong.hide_render=True
screen=obj('exact native 240×132 mm quad, 2 mm frame overlap','native-pane.obj',clay)
# Native view-dependent screen field: true resolved coverage and normal, companion Cycles transmission.
screen_mats={}
def screen_mat(key):
 if key in screen_mats:return screen_mats[key]
 q=lambda x: x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
 m,p=mmat('frozen coating & sampled native coverage / '+key,tuple(q(x) for x in [.18,.20,.19]),.48);nt=m.node_tree;p.inputs['Metallic'].default_value=0.;p.inputs['Specular IOR Level'].default_value=.47
 mul=nt.nodes.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';uv=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(uv.outputs['UV'],mul.inputs[0]);mul.inputs[1].default_value=(.240/(8*.0014),.132/(8*.0016),1)
 cov=image_node(m,scb/key/'coverage.png',True);norm=image_node(m,scb/key/'normal.png',True);nt.links.new(mul.outputs['Vector'],cov.inputs['Vector']);nt.links.new(mul.outputs['Vector'],norm.inputs['Vector'])
 nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(norm.outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],p.inputs['Normal'])
 mix=nt.nodes.new('ShaderNodeMixShader');tr=nt.nodes.new('ShaderNodeBsdfTransparent');nt.links.new(cov.outputs['Color'],mix.inputs[0]);nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(p.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
 screen_mats[key]=m;return m
def plane(name,coords,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(coords,[],[[0,1,2,3]]);o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.data.materials.append(mat);return o
# Matte inspection cards only; not production map inventory. Neutral dark sweep, two quiet colored rectangular gauges behind aperture.
sweep,_=mmat('dark graphite studio card',(.058,.064,.069),.79);gray,_=mmat('off-white witness slip',(.51,.48,.40),.78);aqua,_=mmat('dull cyan witness slip',(.10,.22,.24),.69)
def rect(name,x0,y0,x1,y1,z,mat):return plane(name,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],mat)
bg=rect('wide matte backing',-5,-5,5,5,-.058,sweep);card=rect('pale card behind mesh',-.13,-.083,.131,.085,-.040,gray);strip=rect('offset colored inspection stripe',.043,-.083,.131,.085,-.0399,aqua)
# Reversible studio lights in explicit meter units. Cards and lights are not game assets.
def area(n,loc,target,pow,x,y,col):
 d=bpy.data.lights.new(n,'AREA');d.shape='RECTANGLE';d.energy=pow;d.size=x;d.size_y=y;d.color=col;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
lights=[area('large warm softbox',(-.28,.31,.45),(0,0,-.005),4.2,.42,.31,(1,.94,.86)),area('narrow cool rake',(.36,-.22,.30),(.14,0,-.01),2.6,.046,.29,(.88,.94,1)),area('soft back lip',(.24,.14,-.30),(.14,0,-.018),2.7,.084,.29,(.95,.97,1))]
ca=bpy.data.cameras.new('registered orthographic camera');camera=bpy.data.objects.new('registered camera',ca);s.collection.objects.link(camera);s.camera=camera;ca.clip_start=.001;ca.clip_end=12;ca.type='ORTHO'
def camera_for(k):
 v=vs[k];pos=Vector(v['pos']);tar=Vector(v['target']);back=(pos-tar).normalized();right=Vector((0,1,0)).cross(back).normalized();up=back.cross(right);camera.location=pos;camera.rotation_euler=Matrix((right,up,back)).transposed().to_euler();ca.ortho_scale=v['ortho'];s.render.resolution_x,s.render.resolution_y=v['res'];screen.data.materials[0]=screen_mat(k)
records={}
def render(k,label,flat=False,miss=False,gray=False,mode_back=False):
 if sel and label not in sel:return
 camera_for(k);shell.hide_render=flat;wrong.hide_render=not flat;screen.hide_render=miss;head.hide_render=False
 for ob in [shell,wrong,head]:ob.data.materials[0]=clay if gray else paint
 for ob in [bg,card,strip]:ob.hide_render=mode_back
 s.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True);records[label]={'camera':k,'planar_wrong_control':flat,'pane_omitted':miss,'shell_clay':gray,'back_cards_hidden':mode_back,'samples_max':s.cycles.samples,'view':vs[k],'native_mesh_pins':expected,'screen_aperture':scbrec['views'][k]['screen_open_mean']}
 (out/'render-ledger.json').write_text(json.dumps(records,indent=2)+'\n')
render('wide','01-assembled')
render('aperture','03-aperture-macro')
render('back','05-returned-hem',mode_back=True)
render('back','06-identical-flat-shell',flat=True,mode_back=True)
render('aperture','04-aperture-negative',miss=True)
render('back','07-hem-clay',gray=True,mode_back=True)
render('wide','02-identical-no-mesh',miss=True)
