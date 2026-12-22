"""Blender 4.3 background process. Coordinates from the signal grid in mm."""
import bpy, numpy as np,math,sys
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.world=bpy.data.worlds.new('Overcast');s.world.color=(.39,.46,.59)
def mat(name,color):
    m=bpy.data.materials.new(name);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=.84
    return m
def surf(name):
    m=mat(name,(.22,.22,.22));N=m.node_tree.nodes;L=m.node_tree.links.new;bs=N.get('Principled BSDF')
    def tex(key,y):
        t=N.new('ShaderNodeTexImage');t.location=(-810,y)
        t.image=bpy.data.images.load(str(P/'swatches'/name/(key+'.png')))
        if key!='color':t.image.colorspace_settings.name='Non-Color'
        t.image.pack();t.extension='EXTEND';return t.outputs[0]
    L(tex('color',400),bs.inputs['Base Color'])
    u=N.new('ShaderNodeSeparateColor');u.location=(-375,0);L(tex('response',30),u.inputs[0])
    L(u.outputs[1],bs.inputs['Roughness']);L(u.outputs[2],bs.inputs['Metallic'])
    b=N.new('ShaderNodeBump');b.location=(-373,-240);b.inputs['Distance'].default_value=.002;b.inputs['Strength'].default_value=.78
    L(tex('fine',-382),b.inputs['Height']);L(b.outputs[0],bs.inputs['Normal'])
    return m
dark=mat('Backdrop',(.012,.015,.019));clay=mat('Neutral • no maps',(.31,.31,.31));clay.use_fake_user=True
def labelmat(name,rgb):
    m=mat(name,rgb);N=m.node_tree.nodes;em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(*rgb,1)
    em.inputs[1].default_value=1.3
    m.node_tree.links.new(em.outputs[0],N.get('Material Output').inputs[0]);return m
paper=labelmat('Type',(.86,.89,.91));gold=labelmat('Index',(.92,.51,.21))
def text(t,x,z,size,m):
    f=bpy.data.curves.new(t,'FONT');f.body=t;f.size=size
    o=bpy.data.objects.new(t,f);s.collection.objects.link(o);o.location=(x,-.008,z)
    o.rotation_euler[0]=math.pi/2;f.materials.append(m)
def patch(name,x,z):
    d=np.load(P/'swatches'/name/'form.npy');h,w=d.shape
    a,b=np.meshgrid(np.arange(w),np.arange(h))
    pos=np.c_[a.ravel(),-d.ravel(),b.ravel()].astype('f')*.001
    q=np.arange(d.size,dtype='i').reshape(h,w)[:-1,:-1].ravel()
    idx=(q[:,None]+np.array([0,1,w+1,w],dtype='i')).ravel()
    mesh=bpy.data.meshes.new(name)
    mesh.vertices.add(d.size);mesh.vertices.foreach_set('co',pos.ravel())
    mesh.loops.add(idx.size);mesh.loops.foreach_set('vertex_index',idx)
    mesh.polygons.add(q.size);mesh.polygons.foreach_set('loop_start',np.arange(q.size,dtype='i')*4)
    mesh.polygons.foreach_set('use_smooth',np.ones(q.size,dtype=bool))
    mesh.update(calc_edges=True)
    uv=mesh.uv_layers.new(name='Front')
    coords=np.c_[(3*a.ravel()+.5)/(3*w-2),(3*b.ravel()+.5)/(3*h-2)].astype('f')
    uv.data.foreach_set('uv',coords[idx].ravel())
    o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o);o.location=(x,0,z);mesh.materials.append(surf(name))
    return o
items=['brick','concrete','plaster','asphalt','timber','metal','stone','polymer']
labels=['Fired brick','Board-formed concrete','Layered plaster','Asphalt','Sawn timber','Coated steel','Bedded sandstone','Molded polymer']
pieces=[]
for i,name in enumerate(items):
    x=-.764+.389*(i%4);z=.03-(i//4)*.309
    pieces.append(patch(name,x,z))
    text('%02d'%(i+1),x,z-.041,.023,gold);text(labels[i],x+.047,z-.041,.029,paper)
bpy.ops.mesh.primitive_plane_add(size=6,location=(0,.024,0),rotation=(math.pi/2,0,0))
bpy.context.object.data.materials.append(dark)
bpy.ops.object.camera_add(location=(0,-3,-.026),rotation=(math.pi/2,0,0))
s.camera=bpy.context.object;s.camera.data.type='ORTHO';s.camera.data.ortho_scale=1.62
bpy.ops.object.light_add(type='SUN');key=bpy.context.object;key.data.energy=7.2;key.data.color=(1,.925,.83);key.data.angle=.14
def light(sign):key.rotation_euler=Vector((1.44*sign,.88,-1.61)).to_track_quat('-Z','Y').to_euler()
light(1)
s.render.engine='CYCLES';s.cycles.samples=int(args[0]);s.cycles.max_bounces=2;s.cycles.use_denoising=False
s.render.resolution_x=2240;s.render.resolution_y=944;s.render.resolution_percentage=100
s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.filepath='//Surfaces.png'
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(P/'Surface-Studies.blend'),compress=True)
live=[o.data.materials[0] for o in pieces]
for job in args[1:]:
    assert job in ('Surfaces','Neutral','Reverse')
    for o,material in zip(pieces,live):o.data.materials[0]=material if job=='Surfaces' else clay
    light(-1 if job=='Reverse' else 1)
    s.render.filepath=str(P/(job+'.png'))
    bpy.ops.render.render(write_still=True)
