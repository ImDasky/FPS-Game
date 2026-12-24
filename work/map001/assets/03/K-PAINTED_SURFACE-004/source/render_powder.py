"""True Cycles study of original PBR response. The Godot-exported receiver lacks UVs; the primary projection is evaluated offscreen by the exact production GLSL on actual native coordinates. Temporary inspection UVs only transfer those PBR fields to Blender."""
import sys,os,bpy,json,math,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index('--')+1:];native,bakes,out=map(lambda x:Path(x).resolve(),a[:3]);out.mkdir(parents=True,exist_ok=True);sel=set(a[3].split(',')) if len(a)>3 else None
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();r=json.loads((bakes/'native-field-bakes.json').read_text());assert r['pass'] and sha(native/'beam-native.json')==r['beam_stream_sha256'] and sha(native/'sphere-native.json')==r['sphere_stream_sha256'];gui=json.loads((bakes/'diagnostic-uv.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.seed=413;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.008;s.cycles.samples=176;s.cycles.use_denoising=False;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='None';s.view_settings.exposure=0
w=bpy.data.worlds.new('neutral controlled room');s.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.37,.39,.41,1);bg.inputs[1].default_value=.36
def principal(n,c,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['IOR'].default_value=1.5;p.inputs['Specular IOR Level'].default_value=.48;p.inputs['Metallic'].default_value=0.;return m,p
def actual_tex(m,name,path,kind):
 tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.label=name;tex.image=bpy.data.images.load(str(path),check_existing=True);tex.image.colorspace_settings.name=kind;tex.interpolation='Linear';tex.extension='EXTEND';return tex
def field_mat(tag,flat=False):
 key=(tag,flat)
 if key in available:return available[key]
 o=bakes/tag;m,p=principal('Shared powder / '+tag+(' / deliberately smooth same-pigment control' if flat else ' / actual sampled field'),(.08,.09,.08),.443)
 nt=m.node_tree;pc=actual_tex(m,'Pigment',o/'pigment.png','sRGB');nt.links.new(pc.outputs['Color'],p.inputs['Base Color'])
 if not flat:rr=actual_tex(m,'Actual roughness (16-bit companion)',o/'rough.png','Non-Color');nt.links.new(rr.outputs['Color'],p.inputs['Roughness'])
 b=np.load(o/('unperturbed.npy' if flat else 'field-normal.npy'));H,W=b.shape[:2];img=bpy.data.images.new('raw-float native object-metric normal '+str(key),W,H,float_buffer=True,is_data=True);img.colorspace_settings.name='Non-Color';vals=np.ones((H,W,4),np.float32);vals[:,:,:3]=b*.5+.5;img.pixels.foreach_set(vals.ravel());img.update()
 tn=nt.nodes.new('ShaderNodeTexImage');tn.image=img;tn.extension='EXTEND';tn.interpolation='Linear';scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY_ADD';scale.inputs[1].default_value=(2.,2.,2.);scale.inputs[2].default_value=(-1.,-1.,-1.);nt.links.new(tn.outputs['Color'],scale.inputs[0]);vt=nt.nodes.new('ShaderNodeVectorTransform');vt.vector_type='NORMAL';vt.convert_from='OBJECT';vt.convert_to='WORLD';nt.links.new(scale.outputs[0],vt.inputs[0]);norm=nt.nodes.new('ShaderNodeVectorMath');norm.operation='NORMALIZE';nt.links.new(vt.outputs[0],norm.inputs[0]);nt.links.new(norm.outputs[0],p.inputs['Normal'])
 available[key]=m;return m
available={};shapes={}
def receiver(name,data,fs):
 nb=np.array(data);me=bpy.data.meshes.new('actual native '+name);me.from_pydata(nb[:,:3].tolist(),[],[(i[1][0],i[1][2],i[1][1]) for i in fs]);me.update();me.normals_split_custom_set_from_vertices(nb[:,3:6].tolist())
 ly=me.uv_layers.new(name='render-only native sampled field chart; not in runtime beam');tags=list(dict.fromkeys([x[0] for x in fs]));o=bpy.data.objects.new('actual '+name,me);s.collection.objects.link(o)
 for key in tags:me.materials.append(field_mat(key))
 for pol,rec in zip(me.polygons,fs):
  pol.use_smooth=True;pol.material_index=tags.index(rec[0]);uv=rec[2]
  for li,j in zip(pol.loop_indices,[0,2,1]):ly.data[li].uv=uv[j]
 shapes[name]=(o,tags);return o
beamdata=json.loads((native/'beam-native.json').read_text());ball_data=json.loads((native/'sphere-native.json').read_text());beam=receiver('bent-no-UV-trim',beamdata['vertex_position_and_normal'],gui['beam']);sphere=receiver('actual-18mm-native-sphere',ball_data['vertex_position_normal_optional_uv'],gui['sphere'])
flat_data=json.loads((native/'flat-native.json').read_text());assert sha(native/'flat-native.json')==r['flat_stream_sha256'];flat=receiver('actual-128mm-native-flat',flat_data['vertex_position_normal_optional_uv'],gui['flat']);flat.hide_render=True
def switch(o,flat):
 for name,(ob,ts) in shapes.items():
  if ob==o:
   for j,tag in enumerate(ts):ob.data.materials[j]=field_mat(tag,flat)
bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0,-.032));floor=bpy.context.object;floor.name='studio reference floor, not asset';floor.data.materials.append(principal('neutral mid-grey inspection station',(.106,.114,.118),.71)[0])
ca=bpy.data.cameras.new('matched camera');camera=bpy.data.objects.new('matched camera',ca);s.collection.objects.link(camera);s.camera=camera;ca.clip_start=.0001;ca.clip_end=4;ca.type='ORTHO'
def cam(pos,target,scale,res=(700,444)):
 b=Vector(pos)-Vector(target);bk=b.normalized();rt=Vector((0,1,0)).cross(bk).normalized();up=bk.cross(rt);camera.location=pos;camera.rotation_euler=Matrix((rt,up,bk)).transposed().to_euler();ca.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res
def lamp(n,kind,src,power,x,y,col):
 dat=bpy.data.lights.new(n,kind);ob=bpy.data.objects.new(n,dat);s.collection.objects.link(ob);dat.energy=power;dat.color=col;ob.location=src;ob.rotation_euler=(Vector((0,0,0))-ob.location).to_track_quat('-Z','Y').to_euler()
 if kind=='AREA':dat.shape='RECTANGLE';dat.size=x;dat.size_y=y
 else:dat.angle=x
 return ob
L=[lamp('large softkey','AREA',(-.079,.080,.114),.33,.081,.115,(1,.94,.86)),lamp('narrow return highlight','AREA',(.086,-.076,.070),.15,.012,.083,(.88,.95,1)),lamp('reverse rim','AREA',(.099,.084,-.055),.14,.036,.075,(1,.96,.84))]
S=[lamp('nearly point directional studio strip','SUN',(-.03,.014,.13),2.55,.012,0,(1,.95,.89)),lamp('lower fill','SUN',(-.12,.04,.07),.30,.032,0,(.86,.92,1))]
def mode(fine):
 for q in L:q.hide_render=fine
 for q in S:q.hide_render=not fine
 s.cycles.samples=256 if fine else 144;s.cycles.adaptive_threshold=.0025 if fine else .010
 bg.inputs[1].default_value=.13 if fine else .34
def draw(name,descr):
 if sel and name not in sel:return
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);rec[name]={'sha256':sha(out/(name+'.png')),'scope':descr,'native_beam':r['beam_stream_sha256'],'native_sphere':r['sphere_stream_sha256'],'production_include':r['field_sha256'],'width_m':ca.ortho_scale,'camera':list(camera.location),'rotation_quaternion':list(camera.rotation_euler.to_quaternion()),'max_spp':s.cycles.samples,'denoised':False,'actual_Godot_pixels':False};(out/'render-ledger.json').write_text(json.dumps(rec,indent=2)+'\n')
rec=json.loads((out/'render-ledger.json').read_text()) if (out/'render-ledger.json').is_file() else {};mode(False);beam.location=(-.018,0,-.006);sphere.location=(.022,.001,-.014);cam((.074,-.044,.165),(-.004,0,-.009),.108);draw('01-formed-swatch-and-sphere','Actual native no-UV bend and native sphere under neutral studio light.')
beam.location=(0,0,0);sphere.hide_render=True;floor.hide_render=True;mode(True);cam((.067,-.015,.094),(.0015,0,-.0025),.0295,(680,432));draw('02-actual-grazing-finish','One native unwrapped-free bend. Actual GLSL surface populated from original three fields, no substituted grain.')
switch(beam,True);draw('03-identical-smooth-control','Same native geometry, camera, pigment, lights, seed. Deliberately remove actual surface perturbation and replace roughness by calibrated median .443.');switch(beam,False)
# Neutral flat section of the actual beam, same sampler and original source, optical coverage around 22 mm.
cam((-.013,.009,.110),(-.017,0,.0006),.023,(660,418));draw('04-flat-direct-detail','Original actual 64mm field on real planar part of the same native no-UV strip; 23mm view, direct light.')
cam((.128,.050,.041),(.0065,0,-.006),.024,(660,418));L[0].hide_render=False;L[0].data.energy=.05;draw('05-oblique-return','Side/forward and curved compound direction. Same hue no introduced rust, chipped edge, wet layer or color noise.')
# Same sphere lighting in lower and direct exposures; no changes to PBR fields.
beam.hide_render=True;sphere.hide_render=False;sphere.location=(0,0,0);cam((.09,-.04,.128),(0,0,0),.044,(540,442));mode(False);bg.inputs[1].default_value=.11
for z in L:z.data.energy*=.27
draw('06-sphere-low-light','Native 18mm-radius material sphere. Same physical PBR; lower light only.')

beam.hide_render=sphere.hide_render=True;flat.hide_render=False;flat.location=(0,0,0);mode(True);cam((.012,-.016,.235),(0,0,0),.139,(620,620));draw('07-two-tile-flat','Actual 128 mm square native panel, genuine two 64mm repeats along each edge, original neutral projected field. No arbitrary dirt or secondary recolor.')
