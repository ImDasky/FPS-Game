"""Original depot witness. Run using Blender 4.3.2 background mode with -- INPUTS OUT WIDTH SAMPLES views..."""
import bpy,sys,json,math,numpy as np
from mathutils import Vector
from pathlib import Path
A=sys.argv[sys.argv.index('--')+1:]
folder=Path(A[0]).resolve();out=Path(A[1]).resolve();out.mkdir(parents=True,exist_ok=True)
P=Path(__file__).resolve().parent
site=json.loads((P/'site.json').read_text());report=json.loads((folder/'report.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.render.resolution_x=int(A[2]);s.render.resolution_y=round(int(A[2])*.532)
s.render.resolution_percentage=100;s.cycles.samples=int(A[3]);s.cycles.max_bounces=3
s.cycles.seed=33;s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.world=bpy.data.worlds.new('Cloud fill');s.world.color=(.164,.221,.303)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.44
def obj(n,d,loc):
    o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=loc;return o
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,pos,power,w,h,color):
    d=bpy.data.lights.new(n,'AREA');d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=color;d.energy=power
    o=obj(n,d,pos);aim(o,(1.5,0,.71));return o
sun=light('Slant',(-1.83,-.92,3.38),487,.49,.36,(1,.81,.6))
light('Open sky',(1.18,-2,2.95),72,3.0,1.1,(.71,.855,1))
light('Alley',(1.25,-2,.48),39,.43,1.8,(.78,.94,1))
s.camera=obj('Rig',bpy.data.cameras.new('Inspection'),(0,0,0));s.camera.data.clip_start=.011
def material(n,color,r=.7,metal=0,noise=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal
    b.inputs[0].default_value=(*color,1)
    if noise:
        tc=t.nodes.new('ShaderNodeTexCoord');nn=t.nodes.new('ShaderNodeTexNoise');nn.inputs['Scale'].default_value=noise
        nn.inputs['Detail'].default_value=6;nn.inputs['Roughness'].default_value=.71
        t.links.new(tc.outputs['Object'],nn.inputs[0])
        bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.47;bump.inputs['Distance'].default_value=.0017
        t.links.new(nn.outputs['Fac'],bump.inputs['Height']);t.links.new(bump.outputs[0],b.inputs['Normal'])
        cr=t.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.24;cr.color_ramp.elements[1].position=.69
        cr.color_ramp.elements[0].color=(*[v*.18 for v in color],1);cr.color_ramp.elements[1].color=(*[v*1.56 for v in color],1)
        t.links.new(nn.outputs['Fac'],cr.inputs[0]);t.links.new(cr.outputs[0],b.inputs[0])
    return m
def look(key):
    m=material(key,(.5,.5,.5));t=m.node_tree;bs=t.nodes['Principled BSDF'];link=t.links.new
    def tex(name,y,color=False):
        image=bpy.data.images.load(str(folder/(name+'.png')),check_existing=True)
        image.colorspace_settings.name='sRGB' if color else 'Non-Color'
        node=t.nodes.new('ShaderNodeTexImage');node.image=image;node.extension='EXTEND';node.location=(-940,y)
        return node.outputs[0]
    link(tex(key,450,True),bs.inputs[0])
    sep=t.nodes.new('ShaderNodeSeparateColor');sep.location=(-540,100);link(tex(key+'-pack',100),sep.inputs[0])
    for i,n in enumerate(('Coat Weight','Roughness','Metallic')):link(sep.outputs[i],bs.inputs[n])
    for y,filename,name in [(-220,'normal','Normal'),(-565,'coat','Coat Normal')]:
        n=t.nodes.new('ShaderNodeNormalMap');n.location=(-530,y);link(tex(filename,y),n.inputs['Color']);link(n.outputs[0],bs.inputs[name])
    bs.inputs['Coat IOR'].default_value=1.333;bs.inputs['Coat Roughness'].default_value=.128
    return m
clay=material('Neutral clay',(.34,.31,.27),.8)
looks={k:look(k) for k in ('bypass','dry','rain')};looks['clay']=clay
pieces=[]
with np.load(folder/'proof.npz') as data:
    form=data['form'];exit_flow=data['outlet']
    dz,dx=np.gradient(form,2)
for i in range(4):
    depth=np.load(folder/f'part{i}.npy')
    h,w=depth.shape;z,x=np.indices(depth.shape)
    z+=(i//2)*(h-1);x+=(i%2)*(w-1)
    assert np.array_equal(depth,form[z,x])
    pos=np.stack([x*2,-depth,z*2],axis=2).astype('f')*.001
    a=np.arange(h*w,dtype='i').reshape(h,w)[:-1,:-1].ravel();ix=(a[:,None]+np.array([0,1,w+1,w],dtype='i')).ravel()
    m=bpy.data.meshes.new(f'Tile {i} • 2mm');m.vertices.add(depth.size);m.vertices.foreach_set('co',pos.ravel())
    m.loops.add(ix.size);m.loops.foreach_set('vertex_index',ix)
    m.polygons.add(a.size);m.polygons.foreach_set('loop_start',np.arange(a.size,dtype='i')*4)
    m.polygons.foreach_set('use_smooth',np.ones(a.size,dtype=bool));m.update(calc_edges=True)
    uv=np.stack((x/1500,z/700),axis=2).astype('f').reshape(-1,2)
    m.uv_layers.new(name='Assembly').data.foreach_set('uv',uv[ix].ravel())
    # Common normals across chip and tile boundaries, based on the shared source gradient.
    norms=np.stack([-dx[z,x],-np.ones_like(depth),-dz[z,x]],axis=2).reshape(-1,3)
    norms/=np.linalg.norm(norms,axis=1)[:,None]
    m.normals_split_custom_set_from_vertices(norms.tolist())
    m.update();o=obj('West / '+str(i),m,(0,0,0));m.materials.append(clay);pieces.append(o)
teal=material('Old enamel',(.023,.104,.105),.41,.09,41)
edge=material('Galvanised',(.195,.185,.149),.42,.72,26)
iron=material('Iron oxide',(.137,.042,.018),.63,.21,49)
rail=material('Dark grey',(.046,.052,.048),.56,.4,34)
red=material('Cored clay',(.334,.118,.059),.82,0,290)
crete=material('Apron',(.122,.116,.104),.78,0,47)
def setup(o,m,n,bevel):
    o.name=n;o.data.materials.append(m)
    if bevel:
        b=o.modifiers.new('Edge','BEVEL');b.width=bevel;b.segments=3;b.harden_normals=True
    return o
def box(n,p,size,m,r=.002):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object
    for v in o.data.vertices:v.co=tuple(a*b for a,b in zip(v.co,size))
    return setup(o,m,n,r)
def tube(n,p,r,h,m,front=False,segments=40):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segments,radius=r,depth=h,location=p,rotation=(math.pi/2 if front else 0,0,0))
    return setup(bpy.context.object,m,n,min(r*.1,.0016))
box('Backing',(1.5,.13,.86),(3.5,.21,2),rail)
box('Upper wall',(1.5,.054,1.52),(3.6,.13,.32),teal)
box('Head flashing',(1.5,-.014,1.397),(3.6,.09,.114),teal,.004)
box('Folded edge',(1.5,-.04,1.344),(3.6,.051,.013),rail)
source=site['events'][2]['x']/1000
box('Lap / source',(source,-.062,1.39),(.16,.01,.144),iron)
for x in np.arange(.145,3,.23):
    tube('Lock',(x,-.062,1.37),.008,.009,edge,True,6)
for x in [source-.055,source+.055]:
    tube('Lap stud',(x,-.073,1.364),.011,.012,edge,True,6)
for x,r,mat in [(2.63,.054,teal),(2.784,.017,edge)]:
    tube('Riser',(x,-.094,.76),r,1.66,mat)
    for z in (.193,1.121):
        box('Anchor',(x,-.021,z),(.214,.029,.094),rail)
        for sign in (-1,1):tube('Nut',(x+.086*sign,-.04,z),.012,.019,edge,True,6)
        tube('Collar',(x,-.094,z),r+.007,.071,iron)
        tube('Strap',(x,-.094,z),r+.009,.04,edge)
    if r>.04:
        for z in (.53,.591):tube('Ferrule',(x,-.094,z),r+.009,.019,rail)
        tube('Union',(x,-.094,.559),r+.006,.049,teal)
# Apron receives the outlet in one dimension, then spreads in its own tangent frame.
floor=box('Apron',(1.5,-.65,-.064),(4,1.5,.144),crete,.001)
t=crete.node_tree;b=t.nodes['Principled BSDF'];link=t.links.new
im=bpy.data.images.new('Apron trace',768,256,float_buffer=True)
u,v=np.meshgrid(np.linspace(-.5,3.5,768),np.linspace(-1.4,.1,256))
q=np.interp(u.ravel(),np.arange(len(exit_flow))*.002,exit_flow,left=0,right=0).reshape(u.shape)
for _ in range(22):q=.5*q+.25*(np.roll(q,1,1)+np.roll(q,-1,1))
wet=np.clip(q*5.6,0,1)*np.exp(-(v/.26)**2)
im.pixels.foreach_set(np.stack([wet,wet,wet,wet*0+1],axis=2).astype('f').ravel())
tc=t.nodes.new('ShaderNodeTexCoord');tex=t.nodes.new('ShaderNodeTexImage');tex.image=im;link(tc.outputs['Generated'],tex.inputs[0])
amp=t.nodes.new('ShaderNodeMath');amp.operation='MULTIPLY';link(tex.outputs[0],amp.inputs[0]);link(amp.outputs[0],b.inputs['Coat Weight'])
b.inputs['Coat Roughness'].default_value=.16
mix=t.nodes.new('ShaderNodeMixRGB');link(amp.outputs[0],mix.inputs[0]);link(b.inputs[0].links[0].from_socket,mix.inputs[1]);mix.inputs[2].default_value=(.039,.032,.022,1);link(mix.outputs[0],b.inputs[0])
rng=np.random.default_rng(33)
for f in report['fragments']:
    r=f['radius']*.001
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=r,location=(f['x']*.001,-f['y']*.001,.008))
    o=bpy.context.object
    for p in o.data.vertices:p.co.z*=rng.uniform(.31,.81)
    o.location.z-=min(p.co.z for p in o.data.vertices)
    setup(o,red,f['id'],.00027)
for view in A[4:]:
    key,cam=view.split('.')
    for piece in pieces:piece.data.materials[0]=looks[key]
    amp.inputs[1].default_value=float(key=='rain')
    pos,target,lens={
        'wide':((1.89,-4.51,1.175),(1.5,0,.687),58.7),
        'near':((1.834,-1.08,1.053),(1.538,0,.847),53),
        'foot':((2.29,-1.68,.628),(1.953,0,.251),49)
    }[cam]
    s.camera.location=pos;s.camera.data.lens=lens;aim(s.camera,target)
    s.render.filepath=str(out/(key+'-'+cam+'.png'))
    bpy.ops.render.render(write_still=True)
