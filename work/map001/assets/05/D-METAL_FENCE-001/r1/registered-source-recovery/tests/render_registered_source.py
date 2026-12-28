"""True R2, native retained-resource arrays, incl full exact recovered roadway and adjoining objects. Offline Blender CPU renders only."""
from pathlib import Path
import hashlib,json,struct,sys,math
import bpy,numpy as np
from mathutils import Vector
r=Path(__file__).resolve().parents[1];E=r/'evidence';H=r.parent/'sources/street-host';P=r/'previews';P.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=56;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
sc.render.resolution_x=820;sc.render.resolution_y=545;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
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
def source_mat(typ):
    h=r/'host';m=simple('Original '+typ,(.14,.16,.15),.8);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
    def tex(p,space):
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p),check_existing=True);t.image.colorspace_settings.name=space;return t
    if typ=='court graphite enamel':
        p=h/'assets/map001/architecture/A-DOOR_FRAME-002/material';tx=tex(p/'TEX_Frame_Powder_BaseColor.png','sRGB');nm=tex(p/'TEX_Frame_Powder_NormalGL.png','Non-Color');rr=tex(p/'TEX_Frame_Powder_Roughness.png','Non-Color');mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[2].default_value=(.51,.54,.52,1.);nt.links.new(tx.outputs[0],mix.inputs[1]);nt.links.new(mix.outputs[0],bs.inputs['Base Color']);q=nt.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=.96;nt.links.new(rr.outputs[0],q.inputs[0]);nt.links.new(q.outputs[0],bs.inputs['Roughness']);strength=.085;bs.inputs['Specular IOR Level'].default_value=.52
    else:
        p=h/'textures';stem='TEX_URB_Zinc_Weathered_001_';tx=tex(p/(stem+'BaseColor.png'),'sRGB');nm=tex(p/(stem+'NormalGL.png'),'Non-Color');rr=tex(p/(stem+'Roughness.png'),'Non-Color');mm=tex(p/(stem+'Metallic.png'),'Non-Color');nt.links.new(tx.outputs[0],bs.inputs['Base Color']);nt.links.new(rr.outputs[0],bs.inputs['Roughness']);nt.links.new(mm.outputs[0],bs.inputs['Metallic']);strength=1.
    nn=nt.nodes.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=strength;nt.links.new(nm.outputs[0],nn.inputs['Color']);nt.links.new(nn.outputs[0],bs.inputs['Normal']);return m
coat=source_mat('court graphite enamel');zinc=source_mat('small pin zinc')
def obj_read(p):
    v=[];n=[];uv=[];f=[]
    for line in p.read_text().splitlines():
        t=line.split()
        if not t:continue
        if t[0]=='v':v.append(list(map(float,t[1:4])))
        if t[0]=='vn':n.append(list(map(float,t[1:4])))
        if t[0]=='vt':
            # Native import maps OBJ bottom-origin V to Godot top-origin 1-V.
            # The shared GLB display adapter flips native V back once for Blender.
            # Supply the real native convention here or the coat is silently mirrored.
            uv.append([float(t[1]),1.-float(t[2])])
        if t[0]=='f':
            ar=[int(q.split('/')[0])-1 for q in t[1:4]];f.extend([ar[0],ar[2],ar[1]])
    # Native checker loads every unmodified OBJ. Pre-rotated native x -> -world z; y up retained.
    v=np.array(v);n=np.array(n);pv=v[:,[2,1,0]].copy();pv[:,2]*=-1;pn=n[:,[2,1,0]].copy();pn[:,2]*=-1
    return [{'p':pv,'n':pn,'uv':np.array(uv),'i':f}]
p=r/'production';pp={k:obj_read(p/(k+'-Near.obj'))for k in ['Pickets','PiercedRails','IndependentPost','ShoePins']};wrong=obj_read(r/'tests/controls/FilledReject-Near.obj');seats=json.load((E/'four-real-original-post-seats.json').open())['post_seats'];typical=[];reeds=[];real=[];reject=[];station=[]
for i in range(3):
    beta=.74+2*i
    for name,dst in [('Pickets',reeds),('PiercedRails',real)]:
        dst+=objects(name+str(i),pp[name],[coat],(1.56,beta,.1))
    reject+=objects('INTENTIONAL closed rail rejection '+str(i),wrong,[coat],(1.56,beta,.1))
for i,s in enumerate(seats):
    for k,material in [('IndependentPost',coat),('ShoePins',zinc)]:station+=objects(k+str(i),pp[k],[material],(1.56,.74+2*i,s['seat_y_m']))
oldroad=glb('D-ROAD-001');cs=glb('D-CURB-001');ss=glb('D-SIDEWALK-001')
for t in [-4.,0.,4.,8.]:
    objects('Original local road '+str(t),oldroad,[asphalt,asphalt],(-8,t,0),True);objects('Curb original '+str(t),cs,[stone,bed],(0,t,0));objects('Original exact R4 receiving walk '+str(t),ss,[conc,bed],(0,t,0))
    for xx in [1.8,3.6,5.4]:objects('Background receiving walk '+str((xx,t)),ss,[conc,bed],(xx,t,0))
mat=simple('Dark graphite studio ground only',(.16,.17,.18),.88);bpy.ops.mesh.primitive_plane_add(size=175.,location=(0,3,-.13));bpy.context.object.data.materials.append(mat)
sun=bpy.data.lights.new('Late afternoon exterior daylight','SUN');sun.energy=2.5;sun.angle=.067;sun.color=(1.,.942,.855);key=bpy.data.objects.new('Inspection Sun',sun);sc.collection.objects.link(key)
cam=bpy.data.cameras.new('Matched source inspection and assembly');cam.clip_start=.010;cam.clip_end=150;obj=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(obj);sc.camera=obj
f=(1.56,1.74,.917);macro=(1.625,1.660,.990);focus=(1.56,1.742,.922)
jobs=[('01-burnet-court-actual',(-.35,-.54,1.52),(1.56,2.55,.73),42,'real',False),('02-satin-reed-at-rail',(1.84,1.23,1.29),(1.56,1.77,.975),52,'real',False),('03-real-pierced-web-removed-reeds',macro,focus,58,'open',True),('04-matched-false-solid',macro,focus,58,'reject',True),('05-post-foot-on-original-slab',(1.89,2.38,.361),(1.56,2.74,.175),53,'real',False),('06-opposite-three-span-join',(5.64,5.20,1.62),(1.56,3.38,.705),34,'real',False),('07-cap-and-double-shoulder',(1.84,2.40,1.43),(1.56,2.72,1.12),48,'real',False),('08-full-module-clay',(-.29,.39,1.25),(1.56,1.75,.68),35,'real',True)]
opts=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else []
for name,c,at,lens,which,clay in jobs:
    if opts and name[:2] not in opts:continue
    for o in real:o.hide_render=which=='reject'
    for o in reeds:o.hide_render=which!='real'
    for o in reject:o.hide_render=which!='reject'
    key.rotation_euler=Vector((1.30,.53,-.65)).to_track_quat('-Z','Y').to_euler();sc.view_layers[0].material_override=gray if clay else None
    obj.location=c;obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens;sc.render.filepath=str(P/(name+'.png'));bpy.ops.render.render(write_still=True);print('ACTUAL_FENCE_SOURCE',name,flush=True)
