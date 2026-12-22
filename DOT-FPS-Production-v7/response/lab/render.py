"""Blender Cycles. One scene per stock, frames 1 to 4 are discrete states. PNG and packed project."""
import bpy,math,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
res=int(args[0]);spp=int(args[1]);out=Path(args[2]).resolve()
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
film=json.loads((P/'stock.json').read_text())['film']
def obj(s,n,d,loc=(0,0,0)):
    o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=loc;return o
def point(o,target=(0,0,0)):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def shape(name):
    d=np.load(P/'inputs'/name/'form.npy')
    h,w=d.shape;z,x=np.indices(d.shape,dtype='f')
    pos=np.stack([(x-(w-1)/2)*.001,-d*.001,(z-(h-1)/2)*.001],axis=2)
    a=np.arange(h*w,dtype='i').reshape(h,w)[:-1,:-1].ravel()
    ix=(a[:,None]+np.array([0,1,w+1,w],dtype='i')).ravel()
    m=bpy.data.meshes.new(name+' | 03.1 • 1mm')
    m.vertices.add(d.size);m.vertices.foreach_set('co',pos.ravel())
    m.loops.add(ix.size);m.loops.foreach_set('vertex_index',ix)
    m.polygons.add(a.size);m.polygons.foreach_set('loop_start',np.arange(a.size,dtype='i')*4)
    m.polygons.foreach_set('use_smooth',np.ones(a.size,dtype=bool));m.update(calc_edges=True)
    uv=np.stack([x/(w-1),z/(h-1)],axis=2).reshape(-1,2)
    m.uv_layers.new(name='Projection').data.foreach_set('uv',uv[ix].ravel())
    m.update();return m
def look(name):
    m=bpy.data.materials.new('03.2   /   '+name.upper());m.use_nodes=True
    tree=m.node_tree;n=tree.nodes;l=tree.links.new;bs=n['Principled BSDF']
    bs.location=(330,380);n['Material Output'].location=(710,340)
    def node(kind,x,y,label):
        t=n.new('ShaderNode'+kind);t.location=(x,y);t.label=label;return t
    def tex(k,y,data=True):
        t=node('TexImage',-1450,y,k)
        t.image=bpy.data.images.load(str(P/'inputs'/name/(k+'.png')))
        t.image.name=name+' / '+k
        t.image.colorspace_settings.name='Non-Color' if data else 'sRGB'
        t.image.pack();t.extension='EXTEND'
        return t.outputs[0]
    def state(a,b,cut,x,y,label):
        t=node('MixRGB',x,y,label)
        l(a,t.inputs[1]);l(b,t.inputs[2])
        for frame in range(1,5):
            t.inputs[0].default_value=float(frame>=cut)
            t.inputs[0].keyframe_insert(data_path='default_value',frame=frame)
        return t.outputs[0]
    def normals(im,x,y,label):
        t=node('NormalMap',x,y,label);l(im,t.inputs[1]);return t.outputs[0]
    c=state(tex('color0',1240,False),tex('color1',920,False),2,-1000,1020,'02   /   Service')
    col=state(c,tex('color2',600,False),3,-650,760,'03   /   Pore uptake')
    l(col,bs.inputs['Base Color'])
    p=state(tex('pack0',240),tex('pack1',-80),2,-1000,80,'02   /   Coverage')
    p=state(p,tex('pack3',-400),4,-650,40,'04   /   Surface film')
    sep=node('SeparateColor',-280,10,'Coat   /   Roughness   /   Metal')
    l(p,sep.inputs[0])
    for i,k in enumerate(['Coat Weight','Roughness','Metallic']):l(sep.outputs[i],bs.inputs[k])
    baseN=state(tex('normal0',-760),tex('normal1',-1080),2,-1000,-890,'02   /   Edge detail')
    l(normals(baseN,-270,-710,'Residual slope +Y'),bs.inputs['Normal'])
    l(normals(tex('coatNormal',-1400),-270,-1280,'Water interface +Y'),bs.inputs['Coat Normal'])
    bs.inputs['Coat IOR'].default_value=film['ior'];bs.inputs['Coat Roughness'].default_value=film['roughness']
    return m
def stage(s,name):
    s.name='01  •  Fired clay' if name=='brick' else '02  •  Coated steel'
    s.frame_start=1;s.frame_end=4;s.render.engine='CYCLES'
    s.render.resolution_x=res;s.render.resolution_y=round(res*.59);s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.cycles.samples=spp;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
    s.cycles.seed=32;s.cycles.max_bounces=3;s.cycles.use_animated_seed=False
    s.world=bpy.data.worlds.new(name+'  •  fixed fill');s.world.color=(.172,.20,.251)
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-1.15
    patch=obj(s,name,shape(name));patch.data.materials.append(look(name))
    s.camera=obj(s,name+' / camera',bpy.data.cameras.new('Locked view'),(.25,-.78,.067))
    point(s.camera);s.camera.data.lens=98.5;s.camera.data.clip_start=.01
    if name=='brick':s.camera.data.lens=91
    def area(k,pos,power,sx,sy,col):
        d=bpy.data.lights.new(k,'AREA');d.energy=power;d.shape='RECTANGLE';d.size=sx;d.size_y=sy;d.color=col
        a=obj(s,name+k,d,pos);point(a);return a
    key=area(' / key',(-.59,-.25,.61),21,.18,.14,(1,.811,.66))
    area(' / strip',(-.30,-.80,-.02),3.1,.165,.61,(.76,.89,1))
    area(' / bounce',(.33,-.28,.12),.64,.31,.44,(.85,.89,1))
    for i,n in enumerate(['Stock','Service','Absorbed','Film'],1):s.timeline_markers.new(n,frame=i)
    s.frame_set(4);s.render.filepath='//'+name+'-'
    return key
scenes={'brick':bpy.context.scene,'metal':bpy.data.scenes.new('Steel')}
keys={f:stage(s,f) for f,s in scenes.items()}
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
if 'save' in args:
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Response-Lab.blend'),compress=True)
if 'save' in args or 'reopen' in args:
    bpy.ops.wm.open_mainfile(filepath=str(out/'Response-Lab.blend'))
    scenes={f:next(sc for sc in bpy.data.scenes if f in sc.objects) for f in ('brick','metal')}
    keys={f:sc.objects[f+' / key'] for f,sc in scenes.items()}
for item in args[3:]:
    if item in ('save','reopen'):continue
    f,frames,sides=item.split('.');s=scenes[f];k=keys[f]
    bpy.context.window.scene=s
    s.frame_set(4);bpy.context.view_layer.update()
    for side in sides:
        k.location.x=-.59 if side=='L' else .59;point(k)
        for t in frames:
            s.frame_set(int(t));bpy.context.view_layer.update()
            actual=[u.inputs[0].default_value for u in s.objects[f].data.materials[0].node_tree.nodes if u.type=='MIX_RGB']
            expect=[float(int(t)>=j) for j in (2,3,2,4,2)]
            print('state check',f,side,t,actual,flush=True)
            assert actual==expect,(actual,expect)
            path=out/(f+'-'+side+t+'.png');s.render.filepath=str(path)
            bpy.ops.render.render(write_still=True,scene=s.name)
