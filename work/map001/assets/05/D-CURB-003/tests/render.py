# Actual neutral/scoped physical proof; no re-modelled hero version.
import bpy, json, pathlib, math
from mathutils import Vector
r=pathlib.Path(__file__).resolve().parents[1]; h=r/'receiver';e=r/'evidence'/'R3';e.mkdir(exist_ok=True);tex=h/'textures'
data=json.loads((h/'runtime/curb-receiving-meshes.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=32;S.cycles.use_denoising=False;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.022;S.cycles.seed=441;S.cycles.max_bounces=4;S.render.resolution_x=780;S.render.resolution_y=480;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.60
def pbr(label,color,rough):
    m=bpy.data.materials.new(label);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;return m,n,l,b
def physical(label,fns,tiling=None,ns=.65,tint=None):
    m,n,l,b=pbr(label,(.18,.17,.15),.75)
    def image(file,cs):
        nd=n.new('ShaderNodeTexImage');nd.image=bpy.data.images.load(str(tex/file),check_existing=True);nd.image.colorspace_settings.name=cs
        nd.extension='REPEAT' if tiling else 'EXTEND'
        if tiling:
            # On this horizontal receiver, the original world triplanar top
            # maps to XY. Rim caps and stone sidewalls use authored mesh UVs.
            pos=n.new('ShaderNodeNewGeometry');se=n.new('ShaderNodeSeparateXYZ');l.new(pos.outputs['Position'],se.inputs[0]);co=n.new('ShaderNodeCombineXYZ');l.new(se.outputs[0],co.inputs[0]);l.new(se.outputs[1],co.inputs[1]);l.new(se.outputs[2],co.inputs[2]);sc=n.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=tiling;l.new(co.outputs[0],sc.inputs[0]);l.new(sc.outputs[0],nd.inputs['Vector']);nd.projection='BOX';nd.projection_blend=.25
        return nd.outputs[0]
    col=image(fns[0],'sRGB');rg=image(fns[1],'Non-Color');normal=image(fns[2],'Non-Color');ao=image(fns[3],'Non-Color')
    ao_mix=n.new('ShaderNodeMixRGB');ao_mix.blend_type='MULTIPLY';ao_mix.inputs[0].default_value=.18;l.new(col,ao_mix.inputs[1]);l.new(ao,ao_mix.inputs[2]);c=ao_mix.outputs[0]
    if tint:
        mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;l.new(c,mul.inputs[1]);mul.inputs[2].default_value=(*tint,1);c=mul.outputs[0]
    l.new(c,b.inputs['Base Color']);l.new(rg,b.inputs['Roughness']);nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=ns;l.new(normal,nm.inputs[1]);l.new(nm.outputs[0],b.inputs['Normal']);return m
stone=physical('Exact D-CURB-001 recovered limestone atlas',['TEX_URB_Curb_Limestone_001_'+s+'.png' for s in ['Base','Roughness','NormalGL','AO']])
cfiles=['TEX_URB_Concrete_Cast_001_'+s+'.png' for s in ['BaseColor','Roughness','NormalGL','AO']]
bed=physical('Shared real D-CURB-001 recessed bedding',cfiles,1/1.4,.65,(.76,.70,.64))
side=physical('Recovered D-SIDEWALK-001 shared cast concrete',cfiles,1/1.4)
road=physical('Actual recovered Asphalt033 R4 common-normal setting',['Asphalt033_2K-PNG_'+s+'.png' for s in ['Color','Roughness','NormalGL','AmbientOcclusion']],.4,.75)
clay,_,_,_=pbr('Solid neutral clay',(.33,.316,.29),.83)
wire,n,l,b=pbr('Actual visual triangles',(.3,.34,.32),.68);wf=n.new('ShaderNodeWireframe');wf.use_pixel_size=True;wf.inputs[0].default_value=.78;mx=n.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.40,.44,.42,1);mx.inputs[2].default_value=(.018,.028,.026,1);l.new(wf.outputs[0],mx.inputs[0]);l.new(mx.outputs[0],b.inputs[0])
cv=lambda p:(p[0],-p[2],p[1])
def create(group,role,description,mat):
    z=data[group][role];ps=[cv(v) for v in z['p']];idx=z['ix'];fs=[(idx[t],idx[t+2],idx[t+1]) for t in range(0,len(idx),3)]
    m=bpy.data.meshes.new(description);m.from_pydata(ps,[],fs);m.update();o=bpy.data.objects.new(description,m);S.collection.objects.link(o);o.data.materials.append(mat)
    for p in m.polygons:p.use_smooth=True
    m.normals_split_custom_set_from_vertices([cv(v) for v in z['n']])
    uv=m.uv_layers.new(name='Exact native UV decoded')
    for p in m.polygons:
        for l in p.loop_indices:
            uu,vv=z['u'][m.loops[l].vertex_index];uv.data[l].uv=(uu,1-vv)
    return o
groups={}
for name,materials in [('candidate',[stone,bed]),('straightA',[stone,bed]),('straightB',[stone,bed]),('road',[road,road]),('sidewalk',[side,bed])]:
    groups[name]=[create(name,i,f'{name}: native {i}',m) for i,m in enumerate(materials)]
def clone(o,dy):
    dup=o.copy();dup.data=o.data;S.collection.objects.link(dup);dup.location.y+=dy;return dup
for grp in ['road','sidewalk']:
    ob=groups[grp];groups[grp]=ob+[clone(o,off) for off in [-4,4] for o in ob]
wrong=[clone(o,4) for o in groups['straightA']]
for o in wrong:o.hide_render=True
# A blank dark studio plane is used only outside the actual three linked bays.
def box(name,xyz,dims,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.name=name;o.dimensions=dims;o.data.materials.append(mat);return o
bg,_,_,_=pbr('Detached studio surround',(.082,.093,.098),.88)
box('Background support, behind actual grade',(-1,2,-.197),(32,32,.020),bg)
scale0,_,_,_=pbr('Charcoal scale',(.026,.032,.034),.74);scale1,_,_,_=pbr('Ivory scale',(.72,.68,.60),.72)
bars=[box('Detached 0.1 m mark',(0.28,1.72+.10*j,.105),(.035,.10,.005),scale1 if j%2==0 else scale0) for j in range(5)]
for o in bars:o.hide_render=True
world=bpy.data.worlds.new('Cool open-city ambient');world.use_nodes=True;w=world.node_tree.nodes['Background'];w.inputs[0].default_value=(.63,.74,.86,1);w.inputs[1].default_value=.32;S.world=world
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,xyz,t,intensity,size,color):
    d=bpy.data.lights.new(name,'AREA');d.energy=intensity;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(name,d);S.collection.objects.link(o);o.location=xyz;aim(o,t);return o
key=area('Low angled daylight',(-2.7,-.7,2.2),(.05,2.,0),690,1.45,(1,.895,.765));fill=area('Cool open-sky card',(2.9,4.9,4.2),(.1,2.0,.2),430,3.0,(.76,.86,1))
bpy.ops.object.camera_add();cam=bpy.context.object;S.camera=cam;cam.data.clip_start=.01;cam.data.clip_end=80
orig={o:o.active_material for g in groups.values() for o in g};orig.update({o:o.active_material for o in wrong})
def shot(name,pos,target,lens,mode='pbr',wrong_full=False,lift=0.,scale=False):
    for o,m in orig.items():o.material_slots[0].link='OBJECT';o.active_material=clay if mode=='clay' else m
    if mode=='wire':
        for o in groups['candidate']:o.active_material=wire
    for o in groups['candidate']:o.hide_render=wrong_full;o.location.z=lift
    for o in wrong:o.hide_render=not wrong_full
    for o in bars:o.hide_render=not scale
    cam.data.type='PERSP';cam.data.lens=lens;cam.location=pos;aim(cam,target);S.render.filepath=str(e/(name+'.png'));bpy.ops.render.render(write_still=True)
shots=[
('01-beauty',(-.8,.36,.59),(.10,1.72,.045),32,'pbr',False,0.,False),
('02-alternate',(-.61,3.63,.45),(.095,2.40,.048),33,'pbr',False,0.,False),
('03-neutral-low',(-.49,.67,.20),(.09,1.82,.042),48,'clay',False,0.,False),
('04-identical-wrong-full',(-.49,.67,.20),(.09,1.82,.042),48,'clay',True,0.,False),
('05-first-person',(-1.16,.62,1.55),(.10,1.94,.065),36,'pbr',False,0.,False),
('06-assembly',(-2.3,-1.0,1.8),(.06,2.12,.04),32,'pbr',False,0.,False),
('07-actual-topology',(-.67,1.18,.92),(.12,2.02,.03),39,'wire',False,0.,False),
('08-scale',(-.6,1.05,.89),(.17,1.97,.066),38,'pbr',False,0.,True),
('09-low-grazing',(-.32,1.36,.105),(.05,1.96,.038),38,'pbr',False,0.,False),
('10-identical-lifted',(-.32,1.36,.105),(.05,1.96,.038),38,'pbr',False,.012,False)
]
for a in shots:shot(*a)
(e/'render.json').write_text(json.dumps({'asset':'D-CURB-003','mesh':'native Godot ordered array readback of actual candidate, original straight neighbour, original actual detached road and sidewalk; extra demonstration bays share those original meshes. No auxiliary material substitutions.','renderer':'Blender Cycles CPU physically-based readback, not captured from Godot','samples':32,'size':[780,480],'shots':[a[0] for a in shots],'neutral_control':'Actual native straight full-height D-CURB-001 moved to same slot, identical camera, lighting and grade','contact_control':'Rigid +12mm visual displacement of same candidate, no other scene changes','first_person_eye_m':1.55,'pbr_caveat':'Original recovered images and native stone atlas UVs; world triplanar host projected in Blender so no shader-pixel identity or target GPU performance implied.'},indent=2)+'\n')
