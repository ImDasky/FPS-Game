"""True R2, native retained-resource arrays, incl full exact recovered roadway and adjoining objects. Offline Blender CPU renders only."""
from pathlib import Path
import hashlib,json,struct,sys,math
import bpy,numpy as np
from mathutils import Vector
r=Path(__file__).resolve().parents[1];E=r/'evidence';H=r.parent/'sources/street-host';P=r/'previews';P.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=48;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
sc.render.resolution_x=790;sc.render.resolution_y=520;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Exterior sky fill');sc.world.use_nodes=True;b=sc.world.node_tree.nodes.get('Background');b.inputs['Color'].default_value=(.72,.8,.89,1.);b.inputs['Strength'].default_value=.52
def simple(name,c,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough;return m
def pbr(name,stem,channels,scale,fac):
 m=simple(name,(.45,.45,.45),.8);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');n=[]
 for ch,space in zip(channels,['sRGB','Non-Color','Non-Color']):
  node=nt.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(H/'textures'/(stem+ch+'.png')),check_existing=True);node.image.colorspace_settings.name=space;n.append(node)
 if fac!=1:
  mult=nt.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1;mult.inputs[2].default_value=(fac,fac*.98,fac*.95,1.);nt.links.new(n[0].outputs[0],mult.inputs[1]);nt.links.new(mult.outputs[0],bs.inputs['Base Color'])
 else:nt.links.new(n[0].outputs[0],bs.inputs['Base Color'])
 nt.links.new(n[2].outputs[0],bs.inputs['Roughness']);a=nt.nodes.new('ShaderNodeNormalMap');a.inputs['Strength'].default_value=scale;nt.links.new(n[1].outputs[0],a.inputs['Color']);nt.links.new(a.outputs['Normal'],bs.inputs['Normal']);return m
stone=pbr('Original dressed limestone four-band', 'TEX_URB_Curb_Limestone_001_',['Base','NormalGL','Roughness'],.65,1.)
conc=pbr('Original hardened cast slab','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],.55,1.)
bed=pbr('Original recessed joint bedding','TEX_URB_Concrete_Cast_001_',['BaseColor','NormalGL','Roughness'],.68,.75)
asphalt=pbr('Original road closed foreground','Asphalt033_2K-PNG_',['Color','NormalGL','Roughness'],.75,1.)
gray=simple('Flat gray all materials, no normal maps',(.42,.41,.395),.84)
def glb(k):
 p=H/(k+'-Near.glb');binary=p.read_bytes();l=struct.unpack_from('<I',binary,12)[0];j=json.loads(binary[20:20+l]);off=28+l
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];type0={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];arity={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']];return np.frombuffer(binary,dtype=type0,count=a['count']*arity,offset=off+v['byteOffset']+a.get('byteOffset',0)).reshape(-1,arity)
 s=[]
 for m in j['meshes'][0]['primitives']:
  a=m['attributes'];s.append({'p':acc(a['POSITION']),'n':acc(a['NORMAL']),'uv':acc(a['TEXCOORD_0']),'i':acc(m['indices']).reshape(-1,3)[:,[0,2,1]].reshape(-1)}) # normalize to Godot's clockwise fronts
 return s
def objects(name,data,materials,pos=(0.,0.,0.),road=False):
 out=[]
 for idx,s in enumerate(data):
  vg=np.asarray(s['p']);ng=np.asarray(s['n']);vr=vg[:,[0,2,1]].copy();vr[:,1]*=-1;nr=ng[:,[0,2,1]].copy();nr[:,1]*=-1;ix=np.asarray(s['i'],int).reshape(-1,3)[:,[0,2,1]]
  mesh=bpy.data.meshes.new(name+str(idx));mesh.from_pydata(vr.tolist(),[],ix.tolist());mesh.update()
  ids=np.empty(len(mesh.loops),dtype=np.int32);mesh.loops.foreach_get('vertex_index',ids)
  uv=np.asarray(s['uv']).copy()
  if road:uv=np.column_stack(((vr[:,0]+pos[0])*.4,(-vr[:,1]-pos[1])*.4))
  uv[:,1]=1-uv[:,1];mesh.uv_layers.new(name='Original native UV').data.foreach_set('uv',uv[ids].astype('float32').reshape(-1))
  for p in mesh.polygons:p.use_smooth=True
  mesh.normals_split_custom_set([tuple(v) for v in nr[ids]])
  o=bpy.data.objects.new(name+str(idx),mesh);sc.collection.objects.link(o);o.location=pos;mesh.materials.append(materials[idx]);out.append(o)
 return out
def soil_material(root,label):
    m=simple(label,(.22,.18,.095),.85);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
    def tex(n,space):
        t=nt.nodes.new('ShaderNodeTexImage');t.extension='EXTEND';t.image=bpy.data.images.load(str(root/'source/maps'/(n+'.png')),check_existing=True);t.image.colorspace_settings.name=space;return t
    tx=tex('soil_color','sRGB');n=tex('soil_normal_gl','Non-Color');orm=tex('soil_orm','Non-Color');split=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(orm.outputs[0],split.inputs[0]);nt.links.new(split.outputs['Green'],bs.inputs['Roughness']);nt.links.new(tx.outputs[0],bs.inputs['Base Color']);nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.78;nt.links.new(n.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal']);return m
soil=soil_material(r,'Registered, upright single contiguous R3 bed');old=r.parent/'sidewalk005';oldsoil=soil_material(old,'Known repeated twig, held R1 genuine registered source')
fam={}
for kind,root0,filename,m in [('native',r,'Near-native.json',soil),('flat',r,'Near-flat-soil-physical-control.json',soil),('old',old,'Near-native.json',oldsoil)]:
    fam[kind]=objects('Real bench '+kind,json.loads((root0/'evidence'/filename).read_text()),[conc,stone,bed,m])
oldroad=glb('D-ROAD-001');cs=glb('D-CURB-001');ss=glb('D-SIDEWALK-001')
for t in [-4.,0.,4.]:
    objects('Original street '+str(t),oldroad,[asphalt,asphalt],(-8,t,0),True);objects('Curb '+str(t),cs,[stone,bed],(0,t,0));objects('Original rear panel '+str(t),ss,[conc,bed],(1.8,t,0))
for t in [-4.,2.]:objects('Matched control original adjacent bays '+str(t),ss,[conc,bed],(0,t,0))
base=simple('Neutral studio plinth is not part of asset',(.185,.192,.20),.87);bpy.ops.mesh.primitive_plane_add(size=150.,location=(0,1,-.175));bpy.context.object.data.materials.append(base)
sun=bpy.data.lights.new('Low daylight','SUN');sun.energy=2.2;sun.angle=.067;sun.color=(1.,.95,.84);key=bpy.data.objects.new('Inspection key',sun);sc.collection.objects.link(key)
cam=bpy.data.cameras.new('Native walk-by geometry with recovered street connections');cam.clip_start=.015;cam.clip_end=180;obj=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(obj);sc.camera=obj
standing=(2.07,-.29,1.48);target=(.74,.96,.065);edge=(1.30,.34,.255);edge_at=(.66,.85,.075);top=(1.39,.31,.92);top_at=(.72,1.01,.063)
jobs=[
('01-walking-past-actual-planting-bay',standing,target,44,'native',False),
('02-stone-and-solid-soil-close',edge,edge_at,49,'native',False),
('03-actual-matched-clay',edge,edge_at,49,'native',True),
('04-macro-only-soil-reject',edge,edge_at,49,'flat',True),
('05-R1-soil-composite-held',top,top_at,39,'old',False),
('06-R3-current-bounded-soil',top,top_at,39,'native',False),
('07-approach-opposite',(-.31,1.85,.41),(.72,1.07,.075),40,'native',False)]
opts=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
for name,loc,at,lens,k,cl in jobs:
    if opts and name[:2] not in opts:continue
    for gn,group in fam.items():
        for ob in group:ob.hide_render=gn!=k
    key.rotation_euler=Vector((-.61,.72,-.31)).to_track_quat('-Z','Y').to_euler();sc.view_layers[0].material_override=gray if cl else None
    obj.location=loc;obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens;sc.render.filepath=str(P/(name+'.png'));bpy.ops.render.render(write_still=True);print('ACTUAL_SOURCE_RENDER',name,flush=True)
