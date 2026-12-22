"""Blender 4.3.2. Original open portal, keyed parts and measured outputs, scale 1 unit = 1 m."""
import bpy,sys,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];P=Path(__file__).resolve().parent
src=Path(args[0]).resolve();dest=Path(args[1]).resolve();dest.mkdir(parents=True,exist_ok=True)
model=json.loads((P/'data/model.json').read_text());drains=json.loads((P/'data/drain.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='Gate 03 | Contact study';s.render.engine='CYCLES'
s.render.resolution_x=int(args[2]);s.render.resolution_y=round(int(args[2])*.625);s.render.resolution_percentage=100
s.cycles.samples=int(args[3]);s.cycles.max_bounces=3;s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=False
s.cycles.sample_clamp_indirect=1.4;s.cycles.sample_clamp_direct=4.0;s.cycles.seed=34;s.render.image_settings.color_mode='RGB';s.render.image_settings.file_format='PNG'
s.world=bpy.data.worlds.new('Overcast');s.world.color=(.137,.185,.235)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.35
def coll(n):
    a=bpy.data.collections.new(n);s.collection.children.link(a);return a
wall=coll('01   /   Brick and bedding');steel=coll('02   /   Steel, gap and trim');fittings=coll('03   /   Anchors and outlets')
floor=coll('04   /   Floor and drainage');setd=coll('05   /   Station context');rig=coll('06   /   Review cameras');proxy=coll('07   /   Collision proxies')
proxy.hide_render=True;proxy.hide_viewport=True
def add(c,n,d,p):
    o=bpy.data.objects.new(n,d);c.objects.link(o);o.location=np.array(p)*.001;return o
def attach(o,m,b=0):
    o.data.materials.append(m)
    if b:
        k=o.modifiers.new('Rolled edge','BEVEL');k.width=b*.001;k.segments=3;k.harden_normals=True
    return o
def mesh(col,n,p,verts,faces,m,r=0):
    d=bpy.data.meshes.new(n);d.from_pydata((np.array(verts)*.001).tolist(),[],faces);d.update()
    return attach(add(col,n,d,p),m,r)
def box(n,p,size,m,bevel=1,col=None):
    a,b,c=np.array(size)/2
    return mesh(col or setd,n,p,[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,bevel)
def span(n,lo,hi,m,b,c):return box(n,(np.array(lo)+hi)*.5,np.array(hi)-lo,m,b,c)
def cylinder(n,p,r,h,m,axis='Y',k=32,b=.5,col=None):
    v=[(r*math.cos(i*2*math.pi/k),r*math.sin(i*2*math.pi/k),z) for z in (-h*.5,h*.5) for i in range(k)]
    ix=[tuple(reversed(range(k))),tuple(range(k,k*2))]+[(i,(i+1)%k,k+(i+1)%k,i+k) for i in range(k)]
    o=mesh(col or fittings,n,p,v,ix,m,b)
    if axis=='Y':o.rotation_euler.x=math.pi/2
    if axis=='X':o.rotation_euler.y=math.pi/2
    if k>12:
        for f in list(o.data.polygons)[2:]:f.use_smooth=True
    return o
def lookat(o,t):o.rotation_euler=(Vector(t)*.001-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,loc,to,power,w,h,color):
    d=bpy.data.lights.new(n,'AREA');d.energy=power;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=color
    o=add(rig,n,d,loc);lookat(o,to);return o
def mat(n,col,r=.7,metal=0,freq=0,degrade=.25):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];link=t.links.new
    b.inputs[0].default_value=(*col,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal
    if freq:
        nd=t.nodes.new('ShaderNodeNewGeometry');nd.location=(-1100,0)
        def noise(size,y):
            a=t.nodes.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=size;a.inputs['Detail'].default_value=5;a.inputs['Roughness'].default_value=.67
            link(nd.outputs['Position'],a.inputs[0]);a.location=(-880,y);return a.outputs['Fac']
        cr=t.nodes.new('ShaderNodeValToRGB');cr.location=(-580,260)
        for el,pos,v in zip(cr.color_ramp.elements,(.32,.68),(1-degrade,1+degrade)):
            el.position=pos;el.color=(*[x*v for x in col],1)
        link(noise(freq,260),cr.inputs[0]);link(cr.outputs[0],b.inputs[0])
        bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.36
        bump.inputs['Distance'].default_value=.00033 if freq>10 else .002
        bump.location=(-445,-230);link(noise(freq*15,-170),bump.inputs['Height']);link(bump.outputs[0],b.inputs['Normal'])
        k=t.nodes.new('ShaderNodeMapRange');k.location=(-300,100);k.inputs[3].default_value=max(0,r-.24);k.inputs[4].default_value=min(1,r+.24)
        link(noise(freq*2.6,-555),k.inputs[0]);link(k.outputs[0],b.inputs['Roughness'])
    return m
mats={k:mat(k,*v) for k,v in {
'blue':((.035,.119,.128),.41,.09,24,.42),'edge':((.353,.322,.257),.36,.81,54,.5),'bed':((.203,.192,.149),.83,0,33,.6),
'guard':((.50,.224,.044),.48,.12,34,.5),'rubber':((.015,.022,.023),.68,0,87),'caulk':((.044,.055,.052),.54,0,85),
'foam':((.045,.035,.026),.9),'iron':((.107,.061,.035),.66,.46,29,.83),'black':((.016,.026,.034),.46,.53,32),
'cement':((.165,.156,.136),.76,0,4,.67),'clay':((.387,.358,.315),.8),'slate':((.083,.105,.098),.74,0,7,.64),
'white':((.58,.51,.358),.58,0,26,.53),'amber':((.71,.183,.023),.35),'glow':((.69,.603,.487),.4)}.items()}
for name,color,energy in [('glow',(1,.76,.46),2.45),('amber',(1,.175,.021),2)]:
    bs=mats[name].node_tree.nodes['Principled BSDF'];bs.inputs['Emission Color'].default_value=(*color,1);bs.inputs['Emission Strength'].default_value=energy
    mats[name].cycles.emission_sampling='NONE'
def surface(key):
    m=mat('Masonry | '+key,(.3,.3,.3));t=m.node_tree;b=t.nodes['Principled BSDF'];link=t.links.new
    for j,k in enumerate(['base','normal','response']):
        n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(src/(key+'-'+k+'.png')))
        n.image.colorspace_settings.name='sRGB' if j==0 else 'Non-Color';n.extension='EXTEND';n.location=(-960,400-j*373);n.image.pack()
        if j==0:link(n.outputs[0],b.inputs[0])
        if j==1:
            norm=t.nodes.new('ShaderNodeNormalMap');norm.location=(-530,-20);link(n.outputs[0],norm.inputs['Color']);link(norm.outputs[0],b.inputs['Normal'])
        if j==2:
            sep=t.nodes.new('ShaderNodeSeparateColor');sep.location=(-450,-380);link(n.outputs[0],sep.inputs[0])
            for i,sock in enumerate(['Roughness','Coat Weight','Metallic']):link(sep.outputs[i],b.inputs[sock])
    b.inputs['Coat Roughness'].default_value=.15;b.inputs['Coat IOR'].default_value=1.333
    return m
for key in ['west','head','east','turn']:
    d=np.load(src/(key+'.npy'));h,w=d.shape;z,x=np.indices((h,w),dtype='f')
    ox,oz,width,height=json.loads((src/(key+'.json')).read_text())['box']
    xyz=np.stack([ox+4*x,-d,oz+4*z],axis=2)
    if key=='east':xyz[:,:,0]+=d[:,-1:]*np.clip(1-(w-1-x)/12,0,1)
    if key=='turn':xyz[:,:,0]=4800+d;xyz[:,:,1]=4*x-d[:,:1]*np.clip(1-x/12,0,1)
    a=np.arange(h*w,dtype='i').reshape(h,w)[:-1,:-1].ravel()
    ids=(a[:,None]+np.array([0,1,w+1,w],dtype='i')).ravel()
    meshdata=bpy.data.meshes.new('Bond / '+key);meshdata.vertices.add(d.size);meshdata.vertices.foreach_set('co',(xyz*.001).ravel())
    meshdata.loops.add(ids.size);meshdata.loops.foreach_set('vertex_index',ids);meshdata.polygons.add(a.size)
    meshdata.polygons.foreach_set('loop_start',np.arange(a.size,dtype='i')*4);meshdata.polygons.foreach_set('use_smooth',np.ones(a.size,dtype='?'))
    meshdata.update(calc_edges=True)
    uv=np.stack((x/(w-1),z/(h-1)),axis=2).reshape(-1,2)
    meshdata.uv_layers.new(name='Stock').data.foreach_set('uv',uv[ids].ravel());meshdata.update()
    attach(add(wall,'Masonry.'+key,meshdata,(0,0,0)),surface(key))
for p in model['parts']:
    n=p['id'];grp=wall if p['role'] in ('backing','edge') else floor if n=='threshold' else steel
    o=span(n,p['lo'],p['hi'],mats[p['finish']],p['bevel'],grp);o['interface']=p['role']
    if n in ('L.lip','R.lip','L.boot','R.boot','L.core','R.core'):
        o.data.materials[0]=surface(n.replace('.',''));uv=o.data.uv_layers.new(name='Profile').data
        extent=(np.array(p['hi'])-p['lo'])*.001
        for poly in o.data.polygons:
            ax=abs(poly.normal.x)>.95
            for loop in poly.loop_indices:
                v=o.data.vertices[o.data.loops[loop].vertex_index].co
                uv[loop].uv=(.5+(v.y/extent[1] if ax else v.x/extent[0]),.5+v.z/extent[2])
for p in model['colliders']:
    o=span(p['id'],p['lo'],p['hi'],mats['clay'],0,proxy);o.display_type='WIRE'
for p in model['studs']:
    x,y,z=p['xyz'];key=p['id']
    cylinder(key+'.washer',(x,y-1.25,z),12,2.5,mats['edge'])
    cylinder(key+'.hex',(x,y-6.25,z),8,7.5,mats['iron'],'Y',6,.53)
    cylinder(key+'.dimple',(x,y-10.1,z),3.65,.5,mats['black'],'Y',6,.2)
for p in model['sockets']:
    x,y,z=p['xyz']
    cylinder(p['id']+'.port',(x,y,z+16),14,32,mats['edge'],'Z')
    cylinder(p['id']+'.plug',(x,y,z-.4),10,.8,mats['black'] if p['open'] else mats['guard'],'Z')
for i,x in enumerate(range(1300,3540,198)):
    cylinder('Flashing bolt '+str(i),(x,-12,2593),8,7,mats['edge'],'Y',6)
# Closed threshold wedge and its scored tread. Each rib top stays below the protected plane.
sill=model['ramp'];pts=[(x,y,z) for x in sill['span'] for y,z in sill['yz']]
mesh(floor,'sill',(0,0,0),pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mats['edge'],.57)
for j,y in enumerate([-26,-43,-60,-77,-94]):
    o=box('Tread.'+str(j),(2400,y,y*.1+.41),(1970,4,1.0),mats['black'],.34,floor);o.rotation_euler.x=math.atan(.1)
for j in range(9):
    # Drill an actual recess to avoid a flush coplanar disc at the top of the threshold.
    cx=1440+j*240
    bit=cylinder('Pocket cutter '+str(j),(cx,45,-1.5),9.45,7,mats['edge'],'Z',32,0,floor)
    bit.hide_render=True;bit.display_type='WIRE';bit.hide_set(True)
    op=s.objects['threshold'].modifiers.new('Bore '+str(j),'BOOLEAN')
    op.operation='DIFFERENCE';op.object=bit;op.solver='EXACT'
    cylinder('Flush screw '+str(j),(cx,45,-2.75),9,4.5,mats['iron'],'Z',32,.34,floor)
for i in range(-1,6):
    for j in range(3):box('Apron slab',(i*1200+450,-550-j*1103,-63),(1197,1100,90),mats['cement'],2,floor)
# Retain a recessed foundation behind all plinths, including the ground split.
box('Topping bed',(2400,0,-63),(7800,220,89),mats['slate'],0,floor)
box('Apron bedding',(2400,-1570,-119),(7800,3320,35),mats['black'],1,floor)
box('Return pad',(6000,765,-74),(2400,1530,112),mats['cement'],0,floor)
box('Inside deck',(2400,3290,-54),(5400,6140,108),mats['slate'],0,floor)
# One articulated wet patch on the apron. Port selection moves its contact point.
wet=mat('Local spread',(.05,.043,.031),.165,.045,30,.32)
bs=wet.node_tree.nodes['Principled BSDF'];bs.inputs['Coat Weight'].default_value=.84;bs.inputs['Coat Roughness'].default_value=.09
def patch(n,x,y):
    rng=np.random.default_rng(408)
    edge=[]
    for t in np.arange(0,2*math.pi,math.pi/110):
        f=(1+.117*math.cos(t*5)+.076*math.sin(9*t)+rng.uniform(-.032,.032))
        edge.append((x+154*math.cos(t)*f,y-204+193*math.sin(t)*f,-17.82))
    edge.append((x,y-204,-17.82))
    return mesh(floor,n,(0,0,0),edge,[(220,i,(i+1)%220) for i in range(220)],wet)
hit=drains['normal'][0]['foot'];patch('Apron trace',hit[0],hit[1])
# The fresh contact is confined to the strip between the two nearest tread ribs.
m=mesh(floor,'Contact bead',(0,0,0),[(hit[0]-36,-79.5,-7.66),(hit[0]-28,-91,-8.81),(hit[0]+29,-91,-8.81),(hit[0]+35,-79.5,-7.66)],[(0,1,2,3)],wet)
for j in range(59):
    rng=np.random.default_rng(j+77)
    angle=rng.uniform(0,2*math.pi)
    x=hit[0]+math.cos(angle)*rng.uniform(155,252)
    y=hit[1]-227+math.sin(angle)*rng.uniform(198,220)
    cylinder('Splatter',(x,y,-17.90),rng.uniform(1,8),.18,wet,'Z',12,.03,floor)

# Industrial context. Floor markings stay clear of the gate. Dress the side that has no quiet panel.
for j in range(3):
    box('Yellow lane',(1025,-540-j*1103,-17.72),(77,1050,.46),mats['guard'],.2)
for x in (410,4460):
    box('Inside jamb',(x,3060,1740),(150,5620,3480),mats['slate'],2)
for y in [770,2240,3690,5140]:
    for x in [578,4310]:
        box('Post',(x,y,1610),(135,180,3220),mats['blue'],2)
        box('Post base',(x,y,304),(159,205,608),mats['guard'],3)
    box('Cross member',(2400,y,2930),(3800,190,221),mats['black'],2)
    box('Pendant',(2400,y,2782),(1230,170,59),mats['slate'],3)
    box('Pendant lens',(2400,y,2747),(1190,110,17),mats['glow'],3)
    for x in [1220,3460]:box('Floor paint',(x,y,.36),(69,1040,.65),mats['guard'],.23)
box('Ceiling',(2400,3010,3370),(4080,5510,160),mats['slate'],0)
box('Far wall',(2400,5900,1720),(4300,135,3440),mats['bed'],1)
for i in range(12):
    box('Far glass',(650+i*295,5825,1860),(275,15,1300),mats['glow'],1)
for z in (1505,1925,2320):box('Mullion',(2350,5810,z),(3700,25,27),mats['black'],1)
for i in (0,2,4,5):
    x=989+890*(i%2);y=2920+940*(i//4);z=348+696*((i//2)%2)
    box('Crate',(x,y,z),(841,870,690),mats['blue'],15)
    for dx in [-323,323]:
        box('Strap',(x+dx,y,z),(55,886,694),mats['black'],3)
    for dz in (-245,245):box('Rib',(x,y-439,z+dz),(838,14,44),mats['rail'] if 'rail' in mats else mats['slate'],2)
    box('Waybill',(x+112,y-436,z+99),(122,4,85),mats['white'],1)
# A frame light, service conduit, little clips and foot plates. Fastener axes follow each host.
box('Gate hood',(2400,-79,2840),(1340,168,74),mats['blue'],6)
box('Gate lamp',(2400,-111,2812),(1260,141,43),mats['glow'],8)
for x in [1850,2950]:box('Lamp bracket',(x,-16,2890),(69,58,114),mats['black'],3)
for i in range(11):box('Lamp cage',(1800+i*120,-109,2809),(6,153,47),mats['black'],1)
for x,radius in [(4630,27),(4720,13)]:
    cylinder('Riser',(x,-53,1700),radius,3400,mats['edge'],'Z')
    for z in (245,1180,2320,3175):
        box('Clip seat',(x,-15,z),(80,52,39),mats['black'],2)
        cylinder('Collar',(x,-53,z),radius+5,36,mats['iron'],'Z')
        cylinder('Band',(x,-53,z),radius+6,21,mats['edge'],'Z')
box('Switch housing',(4630,-60,2700),(265,160,376),mats['blue'],8)
box('Switch front',(4630,-149,2700),(244,20,352),mats['slate'],4)
box('Switch label',(4630,-161,2780),(138,4,80),mats['guard'],2)
for x in (4535,4725):
    for z in (2550,2850):cylinder('Lock',(x,-160,z),8,7,mats['edge'],'Y',6)
for i in range(4):
    cylinder('Crown conduit',(3835,-31,2790+38*i),11,1400,mats['edge'],'X')
for x in (3176,3802,4398):box('Clamp',(x,-20,2844),(31,66,175),mats['iron'],2)
for x in (145,4526):
    box('Wall plate',(x,-19,375),(165,69,750),mats['iron'],4)
    box('Scuff guard',(x,-61,367),(133,26,724),mats['guard'],3)
    for z in (93,610):
        for dx in (-43,43):cylinder('Guard stud',(x+dx,-77,z),9,10,mats['edge'],'Y',6)
for k in range(6):
    box('Side vent',(4849,693,1490+k*77),(47,780,39),mats['blue'],2)
box('Coping',(2400,98,3403),(4890,289,92),mats['slate'],5)
box('Coping return',(4700,822,3403),(290,1156,92),mats['slate'],4)
# Small off-frame context avoids a floating laboratory facade.
box('Adjacent bay',(-1540,154,1690),(3080,290,3410),mats['slate'],1)
for i in range(24):box('Cladding',(-77-125*i,-6,1700),(105,43,3400),mats['blue'],4)
box('Behind return',(6600,1700,1990),(3800,465,4090),mats['slate'],1)
for x in range(4820,8450,200):box('Side ribs',(x,1453,1960),(125,100,4010),mats['blue'],4)
sun=area('West sky',(-2130,-1680,5710),(2090,0,1140),1360,1.03,.92,(1,.785,.561))
area('Pale sky',(4550,-3580,3890),(2600,0,1350),294,3.65,2.22,(.65,.809,1))
area('Corner bounce',(7280,-380,2560),(4630,618,1570),74,2.1,2.76,(.56,.762,1))
area('Bay lamp',(2390,-160,2760),(2400,-40,0),11,1.12,.15,(1,.572,.261))
area('Window',(2220,5460,2180),(2080,1050,670),106,2.44,1.11,(.69,.871,1))
area('Interior rake',(2770,446,2204),(1210,3210,620),61,1.1,1.4,(.64,.83,1))
area('Inner lamp',(2370,1710,2600),(2370,1780,30),47,1,.6,(.84,.74,.55))
views={
'gate':((5890,-6760,1670),(2630,0,1540),44.3),
'jamb':((1610,-830,1530),(1336,0,1450),76),
'toe':((1880,-1050,488),(1448,-38,148),54),
'corner':((5650,-1230,1530),(4790,41,1550),51),
'head':((2060,-1260,1910),(1500,-41,2500),60),
'back':((2760,1600,1640),(3377,140,1490),59)}
cams={}
for name,(pos,tgt,lens) in views.items():
    o=add(rig,'View / '+name,bpy.data.cameras.new(name),pos);lookat(o,tgt);o.data.lens=lens;o.data.clip_start=.007;cams[name]=o
s.camera=cams['gate'];s.render.filepath='//Gate-03-'
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
if 'save' in args:
    s.cycles.samples=48
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/'Gate-03-Assembly.blend'),compress=True)
for k in args[4:]:
    if k=='save':continue
    view,mode=k.split('.');s.camera=cams[view];s.view_layers[0].material_override=mats['clay'] if mode=='clay' else None
    s.cycles.samples=int(args[3]) if view=='gate' and mode=='lit' else (20 if mode=='clay' else 30)
    if view!='gate':s.render.resolution_x=1360;s.render.resolution_y=850
    else:s.render.resolution_x=int(args[2]);s.render.resolution_y=round(int(args[2])*.625)
    s.render.filepath=str(dest/(view+'-'+mode+'.png'));bpy.ops.render.render(write_still=True)
