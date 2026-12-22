"""Lighting and reflection geometry only for the isolated study."""
s.name='DOT • Freight A | Forecourt'
s.render.engine='CYCLES'
s.cycles.samples=20
s.cycles.use_denoising=True
s.cycles.max_bounces=5
s.cycles.sample_clamp_indirect=4
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Blue hour')
s.world.use_nodes=True
world=s.world.node_tree
bg=world.nodes['Background']
bg.inputs[0].default_value=(.53,.70,.95,1)
bg.inputs[1].default_value=.67
s.view_settings.exposure=.08
group('Reflection stage')
def light(n,pos,target,power,color,w,h):
    l=bpy.data.lights.new(n,'AREA')
    l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=power;l.color=color
    o=add(setd,n,l,pos);o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
light('Western break',(-1300,-2500,2900),(4900,-3000,0),1650,(1,.76,.49),2.6,1.4)
light('Dock lamp',(5800,-315,2800),(5110,-3140,0),190,(1,.59,.26),1.3,.16)
light('Sky strip',(8900,-1670,3800),(4810,-3110,0),590,(.69,.82,1),1.1,4.5)
# An industrial light rig for highlights in the water. No façade is exported.
flat=plain('Flag',(.022,.031,.04),.87)
def glow(n,c,power):
    m=plain(n,c,.53);b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=power
    return m
cool=glow('Transom',(.72,.84,1),1.5)
warm=glow('Lamp',(1,.46,.14),6)
for j in range(-3,10):
    x=j*1850
    box('Flag',(x,35,1760),(1849,45,3520),flat)
    for i in range(4):
        for k in range(3):
            box('Reflected pane',(x+399*(i-1.5),0,2080+404*k),(372,16,372),cool if rng.random()<.76 else flat)
    if j%2:box('Reflected task light',(x,-60,1530),(1210,85,72),warm)
box('Ground bed',(5000,-5550,-144),(22400,11000,60),shadow)
group('Cameras')
shots={
 'paint':((5190,-4170,451),(4700,-3300,-26),48),
 'joint':((4930,-3630,98),(4760,-3325,-25),57),
 'drain':((5680,-3350,1040),(5100,-2090,-18),32),
 'grazing':((3990,-3980,215),(4500,-3430,-24),46),
 'overhead':((4600,-3440,2940),(4600,-3440,-27),39)}
cams={}
for name,(p,q,f) in shots.items():
    d=bpy.data.cameras.new(name);d.lens=f;d.clip_start=.001
    o=add(setd,name,d,p);o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    cams[name]=o
s.camera=cams['paint']
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        a=area.spaces.active;a.region_3d.view_perspective='CAMERA';a.overlay.show_overlays=False;a.clip_start=.001
        a.shading.color_type='RANDOM'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in args
s.render.resolution_x=768 if draft else 1536
s.render.resolution_y=480 if draft else 960
s.cycles.samples=5 if draft else 18
(P/'plates').mkdir(exist_ok=True)
if not draft:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'Freight-A-Forecourt.blend'),compress=True)
for name in cams:
    if name not in args and 'all' not in args:continue
    s.camera=cams[name]
    for phase in ('after','before'):
        for o in old:o.hide_render=o.hide_viewport=phase=='after'
        for o in new:o.hide_render=o.hide_viewport=phase=='before'
        s.render.filepath=str(P/'plates'/f"{name}-{phase}{'-draft' if draft else ''}.png")
        bpy.ops.render.render(write_still=True)
