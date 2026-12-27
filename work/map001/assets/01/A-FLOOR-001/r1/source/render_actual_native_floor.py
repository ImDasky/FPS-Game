"""Photograph actual exported Godot runtime positions, winding, resolved primary UVs and vertex normals.
No recreated timber shapes, synthetic stock maps or generated concept art. Optional evidence ground has no game role."""
import sys,math,json,hashlib
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
ix=sys.argv.index('--');r=Path(sys.argv[ix+1]).resolve();mode=sys.argv[ix+2];out=Path(sys.argv[ix+3]).resolve();ss=int(sys.argv[ix+4]);walls=Path(sys.argv[ix+5]).resolve() if len(sys.argv)>ix+5 else None
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=ss;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.010
sc.render.resolution_x=816;sc.render.resolution_y=545;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.world=bpy.data.worlds.new('Neutral actual floor inspection sky');sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.80,.87,1,1);sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.26;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
def pose(p):return (p[0],-p[2],p[1])
def mat(name,col,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;return m,b,m.node_tree
def tx(nt,path,space):
 q=nt.nodes.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(path),check_existing=True);q.image.colorspace_settings.name=space;return q
clay,cs,_=mat('Matte untextured clay, no normal or height shading',(.48,.48,.48),.86)
wood,bs,nt=mat('Actual registered 2K CC0 Poly Haven varnished parquet',(.25,.18,.08),.52);p=r/'stock';col=tx(nt,next(p.glob('*diff*2k.jpg')),'sRGB');arm=tx(nt,next(p.glob('*arm*2k.jpg')),'Non-Color');normal=tx(nt,next(p.glob('*nor_gl*2k.png')),'Non-Color');g=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(arm.outputs['Color'],g.inputs[0]);nt.links.new(g.outputs['Green'],bs.inputs['Roughness']);nt.links.new(col.outputs['Color'],bs.inputs['Base Color']);nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.62;nt.links.new(normal.outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
bond,_,_=mat('Recessed existing 14mm bonded bearing',(.16,.115,.076),.91);slab,_,_=mat('Neutral cut face under dressed walking cover',(.19,.18,.16),.85)
raw=r/'checks/native-arrays';tier='Far' if mode=='far' else 'Near';native_hash={}
def read(n,dims,typ):
 f=raw/(tier+'.'+n);native_hash[n]=hashlib.sha256(f.read_bytes()).hexdigest();return np.fromfile(f,typ).reshape((-1,dims))
v=read('xyz',3,'<f4');t=read('indices',3,'<i4')[:,[0,2,1]];N=read('norm',3,'<f4');uv=read('uv0',2,'<f4');v=np.column_stack([v[:,0],-v[:,2],v[:,1]]);N=np.column_stack([N[:,0],-N[:,2],N[:,1]]);uv[:,1]=1-uv[:,1];me=bpy.data.meshes.new('Actual native Godot face/corner array '+tier)
# Negative-control geometry only: identical registered photographic colour/roughness/GL normal and grain orientation,
# but every real timber joint is closed exactly in one geometrically planar skin. Four corners per full sawn footprint.
if mode=='photo-flat':
 Vv=[];Uu=[];Ii=[]
 for board in json.loads((r/'native/rowan_authored_fingers.json').read_text())['staves']:
  x0,x1,z0,z1=np.array(board['sawn_bounds_mm'])*.001;cx,cz=np.array(board['square_xz_mm'])*.001;sx,ex,sz,ez=np.array(board['scanned_box_px'])/2048.;ni=len(Vv)
  for x,z,uu,vv in ((x0,z0,sx,sz),(x1,z0,ex,sz),(x1,z1,ex,ez),(x0,z1,sx,ez)):
   if board['clockwise_quarter_turn']:x,z=.5-z,x
   Vv.append([cx+x,-(cz+z),0]);Uu.append([uu,1-vv])
  Ii.extend([[ni,ni+2,ni+1],[ni,ni+3,ni+2]])
 v=np.array(Vv,dtype='f');N=np.tile(np.array([0,0,1],dtype='f'),(len(v),1));t=np.array(Ii,dtype='i4');uv=np.asarray(Uu,dtype='f')
me.from_pydata(v.tolist(),[],t.tolist());me.update();me.polygons.foreach_set('use_smooth',[True]*len(t));me.normals_split_custom_set_from_vertices(N.tolist());layer=me.uv_layers.new(name='Original native floor UV0');layer.data.foreach_set('uv',uv[t.reshape(-1)].astype('f').reshape(-1));me.update()
if mode=='wire':
 tracer=nt.nodes.new('ShaderNodeWireframe');tracer.use_pixel_size=True;tracer.inputs['Size'].default_value=.7;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[2].default_value=(.055,.075,.09,1);nt.links.new(col.outputs['Color'],mix.inputs[1]);nt.links.new(tracer.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
me.materials.append(clay if mode in ('clay','flat') else wood)
def box(name,p,size,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pose(p));o=bpy.context.object;o.name=name;o.dimensions=(size[0],size[2],size[1]);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(material);return o
single=mode in ('quarter','wire','section')
transforms=[((0,0,0),0)] if single else [((0,0,0),0),((2,0,2),math.pi/2),((2,0,4),math.pi),((4,0,2),1.5*math.pi)]
for k,(offset,angle) in enumerate(transforms):
 if mode=='flat':
  continue
 ob=bpy.data.objects.new('Actual Rowan registered floor bay '+str(k+1),me);sc.collection.objects.link(ob);ob.location=pose(offset);ob.rotation_euler.z=angle
 center=[(1,1),(3,1),(1,3),(3,3)][k]
 box('Real continuous bonded bed '+str(k+1),(center[0],-.0155,center[1]),(2,.003,2),clay if mode=='clay' else bond);box('Datum-matched structural subfloor '+str(k+1),(center[0],-.0835,center[1]),(2,.133,2),clay if mode=='clay' else slab)
if mode=='flat':box('Intentional flat filled-floor control, no finger relief',(2,-.075,2),(4,.15,4),clay)
# The authentic wall receiver is deliberately not introduced here; a collaborating loop exercises the real furniture and plaster at its correct signed pose.
if single:
 stand,_,_=mat('Non-asset neutral studio ground',(.12,.13,.145),.92);box('Photography datum beneath physical floor, not installed game content',(1,-.16,1),(12,.018,12),stand)
def aim(ob,p):ob.rotation_euler=(Vector(pose(p))-ob.location).to_track_quat('-Z','Y').to_euler()
def area(name,p,look,energy,size,col):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=col;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=pose(p);aim(o,look);return o
if mode=='neutral':
 sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.52;area('Diffuse room window behind viewpoint',(.48,2.85,.65),(1.9,0,1.8),190,3.1,(.98,.965,.945));area('Soft blue window bounce',(3.8,1.9,1.3),(2.0,0,1.8),34,1.7,(.85,.91,1))
elif mode in ('clay','flat','close','wire','photo-flat'): 
 area('Broad controlled return',(0.3,1.5,2.70),(.75,0,1.1),44,1.6,(.83,.90,1));sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.17
 sun=bpy.data.lights.new('Raking sunlight, seven degrees','SUN');sun.energy=2.5;sun.angle=math.radians(1.7);o=bpy.data.objects.new('Seven degree sun',sun);sc.collection.objects.link(o);o.location=pose((-3,.56,-1.45));aim(o,(.8,0,.9))
else:
 area('Window daylight key',(-1.5,2.40,-.8),(1.0,0,1.15),365,3.4,(.93,.96,1));area('Room bounce',(3.9,1.15,2.5),(1.1,0,1.45),82,2.5,(1,.87,.73))
 sun=bpy.data.lights.new('Late ambient daylight','SUN');sun.energy=1.1;sun.angle=math.radians(6);o=bpy.data.objects.new('Low room daylight',sun);sc.collection.objects.link(o);o.location=pose((-3,1.9,-2));aim(o,(.65,0,1.5))
c=bpy.data.objects.new('Actual metric source camera',bpy.data.cameras.new('Player or physical detail view'));sc.collection.objects.link(c);sc.camera=c;c.data.clip_start=.004
view={'neutral':((1.10,1.55,1.12),(1.93,0,1.86),47),'photo-flat':((.665,.115,.44),(1.008,0,.758),58),'eye':((.52,1.55,.24),(1.81,0,1.77),39),'far':((.52,1.55,.24),(1.81,0,1.77),39),'top':((1,2.30,1.00),(1,0,1.001),39),'quarter':((-.78,1.43,-.68),(1,.0,1.03),42),'section':((.23,.073,-.36),(.91,-.035,.13),53),'close':((.665,.115,.44),(1.008,0,.758),58),'wire':((.665,.115,.44),(1.008,0,.758),58),'clay':((.665,.115,.44),(1.008,0,.758),58),'flat':((.665,.115,.44),(1.008,0,.758),58)}[mode]
c.location=pose(view[0]);aim(c,view[1]);c.data.lens=view[2]
if mode=='top':c.data.type='ORTHO';c.data.ortho_scale=2.18
sc.render.filepath=str(out);bpy.ops.render.render(write_still=True)
out.with_suffix('.json').write_text(json.dumps({'asset':'A-FLOOR-001 Rowan R1','mode':mode,'source':'actual cold-loaded Godot mesh arrays in Blender Cycles CPU, not Godot pixels or gameplay. No generative image or painted substitute for wood relief.','physical_runtime_array_SHA256':native_hash,'is_flattened_photographic_negative_control':mode=='photo-flat','original_native_geometry_not_used_as_negative':mode not in ('flat','photo-flat'),'triangles_in_each_real_wood_bay':len(t),'actual_bay_count':0 if mode=='flat' else len(transforms),'camera_world_godot_m':view[0],'look_world_godot_m':view[1],'focal_mm':view[2],'samples':ss,'stock':'Original registered Poly Haven Rectangular Parquet, actual runtime albedo/roughness/GL normal. Clay and flat intentionally disable textures and normal maps.','sha256':hashlib.sha256(out.read_bytes()).hexdigest()},indent=2)+'\n')
