"""Freight A close-range art study. Run on the original packed .blend via Blender."""
import bpy,sys,json,math,hashlib,numpy as np
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent;B=P/'build'
sys.path.insert(0,str(P))
from before import add_cams,render,s
args=sys.argv[sys.argv.index('--')+1:]
assert s.get('layout')=='A'
def mesh_digest(names):
    h=hashlib.sha256()
    for n in sorted(names):
        o=s.objects[n];a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get("co",a)
        h.update(n.encode()+a.tobytes()+np.asarray(o.matrix_world,dtype="f").tobytes())
    return h.hexdigest()
skins=[o.name for o in s.objects if '.skin.' in o.name]
proxies=[o.name for c in s.collection.children if 'Collision proxies' in c.name for o in c.objects]
s['pre_skin']=mesh_digest(skins);s['pre_query']=mesh_digest(proxies)
def coll(n):
    a=bpy.data.collections.new(n);s.collection.children.link(a);return a
parent=None;prefix=''
def add(c,n,d,p):
    o=bpy.data.objects.new((prefix if parent else "")+n,d);c.objects.link(o);o.parent=parent;o.location=np.array(p)*.001;return o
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
m={k:mat('Proof / '+k,*v) for k,v in {
'body':((.048,.072,.075),.49,.37,18,.24),'tin':((.31,.29,.232),.38,.82,38,.44),'alu':((.44,.438,.41),.305,.81,95,.28),
'bronze':((.227,.098,.04),.58,.54,66,.61),'rubber':((.009,.014,.016),.69,0,120,.11),
'black':((.014,.021,.024),.345,.13,60,.15),'grip':((.402,.023,.006),.375,.015,54,.29),
'lip':((.24,.014,.004),.47,.08,92,.12),'ivory':((.85,.72,.47),.46,.03,57,.17),
'teal':((.022,.074,.08),.51,.19,39,.4),'gasket':((.035,.036,.029),.72,0,57,.76),
'putty':((.19,.196,.156),.7,.01,17,.38),'wood':((.19,.116,.058),.68,.08,13,.32),
'dark':((.002,.003,.004),.87),'paper':((.52,.459,.32),.6,.03,14,.23),
'concrete':((.224,.21,.178),.73,.01,27,.46),'paint':((.49,.252,.04),.52,.04,62,.41)
}.items()}
def mapped(k):
    t=mat('Registered / '+k,(.1,.1,.1));tree=t.node_tree;nodes=tree.nodes;link=tree.links.new;b=nodes['Principled BSDF']
    for j in ('color','data'):
        n=nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(B/(k+'-'+j+'.png')))
        n.image.colorspace_settings.name='sRGB' if j=='color' else 'Non-Color';n.image.pack()
        n.extension='EXTEND';n.location=(-910,400 if j=='color' else -30)
        if j=='color':link(n.outputs[0],b.inputs[0])
        else:
            q=nodes.new('ShaderNodeSeparateColor');q.location=(-552,20);link(n.outputs[0],q.inputs[0]);link(q.outputs[0],b.inputs['Roughness']);link(q.outputs[1],b.inputs['Metallic'])
            g=nodes.new('ShaderNodeBump');g.location=(-275,-195);g.inputs['Distance'].default_value=.00062 if k=='pier' else .00023;g.inputs['Strength'].default_value=.81
            link(q.outputs[2],g.inputs['Height']);link(g.outputs[0],b.inputs['Normal'])
    return t
for k in ['switch','meter','tag','dial','serial','gauge','unit','pier']:m[k]=mapped(k)
def obj(n,x,y,z,w,d,h,material,b=.7):
    return box(n,(x,y,z),(w,d,h),m[material],b)
def disc(n,x,y,z,r,d,material,axis='Y',sides=48,b=.45):
    return cylinder(n,(x,y,z),r,d,m[material],axis,sides,b)
def tex(o,w,h):
    uv=o.data.uv_layers.new(name='Artwork').data
    for i,l in enumerate(o.data.loops):
        v=o.data.vertices[l.vertex_index].co
        uv[i].uv=(.5+v.x*1000/w,.5+(v.y if o.name.startswith('Scale / index') else v.z)*1000/h)
    return o
def strip(n,x,z,front,w,h,thick,material,b=1):
    return tex(obj(n,x,front+thick/2,z,w,thick,h,material,b),w,h)
def screw(x,y,z,r,seed):
    disc('Washer',x,y-.59,z,r+2.1,1.18,'bronze' if seed%3==0 else 'tin',b=.19)
    disc('Seat',x,y-1.26,z,r+1,.4,'dark',b=.09)
    disc('Pan head',x,y-2.83,z,r,3.03,'alu',sides=36,b=1.12)
    a=seed*.91
    for j in range(2):
        o=obj('Drive',x,y-4.385,z,r*1.28,.14,r*.233,'dark',.05);o.rotation_euler.y=a+math.pi*j/2
def hinges(x,y,z,length):
    for j in range(3):
        disc('Rolled knuckle',x,y,z+length*(j-1)/3,7.2,length/3-.46,'tin' if j%2==0 else 'bronze','Z',36,.4)
    disc('Hinge pin',x,y,z,4.8,length+3,'alu','Z',24,.5)
def enclosure(k,x,z,w,h,f):
    # Front y=f. Every layer returns into the deeper previous profile.
    obj(k+' / shell',x,(f+23-8)/2,z,w+17,-f-31,h+18,'body',6.2)
    obj('Back plate',x,-4.5,z,w+5,7,h-32,'black',3)
    obj('Pressed flange',x,f+24,z,w+21,8,h+19,'tin',3)
    obj('Gasket',x,f+17.5,z,w+10,5,h+8,'rubber',2)
    strip(k+' / powder coat',x,z,f,w,h,15,k,4.4)
    for b in [-1,1]:
        hinges(x-w/2-6.5,f+13,z+b*h*.265,66)
        for a in [-1,1]:
            screw(x+a*(w/2-17),f,z+b*(h/2-17),6,int(a+10*b+17))
    # Retained protective return at the top.
    obj('Top rain hood',x,f/2-7,z+h/2+14,w+28,abs(f)+13,4,'body',1.1)
    obj('Drip hem',x,f-12,z+h/2+9,w+28,3,11,'tin',1.2)
    for b in (-1,1):obj('Return hem',x+b*(w/2+13),f/2-7,z+h/2+5,3,abs(f)+12,16,'body',1.1)
def gland(x,y,z,r,side):
    for off,height,w,k,n in [(2,4,r+12,'rubber',40),(10,12,r+9,'tin',6),(21,10,r+4,'bronze',24),(32,12,r+7,'alu',8),(41,6,r+3,'black',32)]:
        disc('Cable entry',x,y,z+off*side,w,height,k,'Z',n,.7)
    for t in (16,20,24):disc('Thread',x,y,z+t*side,r+4.8,1.15,'tin','Z',36,.2)
def purge(*names):
    for o in list(s.objects):
        if any(o.name==n or o.name.startswith(n+'.') for n in names):bpy.data.objects.remove(o,do_unlink=True)
def group(k):
    global setd,fittings,rig
    setd=coll('Study / '+k);fittings=setd;rig=setd
group('01 · Enclosed switch')
purge(*['freight.'+k for k in ['Isolator','Enamel','Selector','Latch','Plate','Steel conduit']])
x=8050;z=1430
enclosure('switch',x,z,292,412,-194)
for dx in [-31,31]:
    disc('Conduit',x+dx,-38,(1650+3120)/2,16,1470,'tin','Z',36)
    gland(x+dx,-38,1650,16,1)
    for u in [1746,2281,2850]:disc('Union',x+dx,-38,u,19,22,'alu','Z')
for n,h,w,j in [('tag',1310,184,54),('serial',1583,82,24)]:
    strip(n+' / plate',x,h,-196.4,w,j,2.4,n,.73)
    for dx in [-w/2+5,w/2-5]:disc('Rivet',x+dx,-197.2,h,1.91,1.6,'tin',b=.44)
t=1460
for n,y,r,d,k in [('Boot',-195.5,94,3,'rubber'),('Retainer',-199,92,4,'alu'),('Scale / housing',-205,90,8,'black'),('Scale / index',-209.5,89,1,'dial'),('Seal',-211,52,2,'rubber'),('Boss',-216,48,10,'lip'),('Turntable',-224,46,7,'grip')]:
    o=disc(n,x,y,t,r,d,k,sides=96)
    if k=='dial':tex(o,178,178)
for i in range(4):
    a=math.pi*.25+i*math.pi*.5;screw(x+79*math.cos(a),-210,t+79*math.sin(a),3.2,i)
# Moulded handle built from a back plate, reduced neck, finger ribs and face inset.
obj('Selector / shoulder',x,-231,t+2,44,13,115,'lip',5)
obj('Selector / body',x,-246,t+4,38,35,119,'grip',7)
obj('Selector / recess',x,-263.5,t+3,26,2.6,92,'lip',1.25)
obj('Selector / mould',x,-265,t+3,23,2.6,89,'grip',1.13)
obj('Index',x,-264.4,t+54,11,2.2,12,'ivory',.88)
for j in range(8):
    u=t-32+j*10
    for side in [-1,1]:obj('Selector / rib',x+side*18.7,-248,u,3.3,20,4.7,'grip',1.6)
for j in range(5):obj('Grip grooves',x,-266.5,t-19+j*9,17,1.28,4.1,'lip',.55)
for i in range(3):
    obj('Catch',x+152,-162,1381+16*i,12,23,14,'tin',1.4)
group('02 · Meter cabinet')
purge(*['desk.'+k for k in ['Meter cupboard','Enamel door','Inspection slot','Serial','Slot','Flex']])
x=3312;z=1650
enclosure('meter',x,z,343,496,-253)
for dx in [-76,76]:
    gland(x+dx,-70,1393,21,-1);disc('Flex',x+dx,-70,680,21,1380,'black','Z')
    for h in range(992,1351,10):disc('Armour',x+dx,-70,h,22.1,7.6,'tin','Z',32,.6)
for w,h,y,d,k in [(234,144,-256,6,'rubber'),(230,140,-264,10,'body'),(196,104,-270,5,'tin'),(189,98,-273,3,'black')]:
    obj('Gauge / surround',x,y,z+96,w,d,h,k,1.7)
strip('Gauge / face',x,z+96,-275.4,176,86,1.2,'gauge',.41)
for i in (-1,1):
    for j in (-1,1):screw(x+103*i,-269,z+96+55*j,4.2,4*i+j)
strip('Inventory',x-26,1626,-255.5,129,36,2.5,'unit',.4)
for u in (-84,32):screw(x+u,-255.5,1626,2.6,4)
disc('Cam lock',x+124,-256,z-18,18,7,'black')
disc('Latch',x+124,-263,z-18,15,8,'alu')
obj('Latch / slot',x+124,-267.3,z-18,17,.7,4,'dark',.31).rotation_euler.y=.37
for j in range(5):
    u=z-175+j*23
    obj('Louvre / aperture',x,-254,u,201,2,14,'dark',.75)
    obj('Louvre / lip',x,-262,u+4,207,18,4,'body',1).rotation_euler.x=.51
    for dx in (-102,102):obj('Louvre / return',x+dx,-261,u+1,3,14,10,'body',1)
# The pier face has real cast defects. Its back is a separate solid.
group('03 · Cast piers')
for j,x0 in enumerate([3600,8400]):
    o=s.objects['Pier' if j==0 else 'Pier.001'];o.dimensions.y=.08;o.location.y=-.029
    o.data.materials[0]=m['concrete']
    d=np.load(B/'pier.npy');d=np.flipud(d)
    if j==0:d=np.fliplr(np.roll(d,1021,axis=0))
    d=d[::2,:];h,w=d.shape;z,x=np.indices((h,w),dtype='f')
    pts=np.stack([x0+x-64.5,-90.5-d,2*z+1],2)
    ix=np.arange(h*w,dtype='i').reshape(h,w)[:-1,:-1].ravel()
    ids=(ix[:,None]+np.array([0,1,w+1,w],dtype='i')).ravel()
    md=bpy.data.meshes.new('Cast edge');md.vertices.add(d.size);md.vertices.foreach_set('co',(pts*.001).ravel())
    md.loops.add(ids.size);md.loops.foreach_set('vertex_index',ids);md.polygons.add(ix.size)
    md.polygons.foreach_set('loop_start',np.arange(ix.size,dtype='i')*4);md.polygons.foreach_set('use_smooth',np.ones(ix.size,dtype='?'))
    md.update(calc_edges=True)
    uv=np.stack([(x+.5)/w if j else 1-(x+.5)/w,(z+.5)/h if j else ((z+.5)/h-1021/3400)%1],2).reshape(-1,2)
    md.uv_layers.new(name='Cast').data.foreach_set('uv',uv[ids].ravel());md.update()
    attach(add(setd,'Cast pier '+str(j),md,(0,0,0)),m['pier'])
    for i in [0,-1]:
        edge=pts[:,i,:].copy();rear=edge.copy();rear[:,1]=-66
        mesh(setd,'Pier / return',(0,0,0),np.concatenate((edge,rear)),[(n,n+1,n+1+h,n+h) for n in range(h-1)],m['concrete'])
    for edge in [pts[0],pts[-1]]:
        back=edge.copy();back[:,1]=-66
        mesh(setd,'Pier / end',(0,0,0),np.concatenate((edge,back)),[(n,n+1,n+1+w,n+w) for n in range(w-1)],m['concrete'])
group('04 · Fixed factory window')
purge('desk.Wired glass','desk.Mullion','desk.Transom','Office dark')
def glass(i):
    g=bpy.data.materials.new('Cast pane / '+str(i));g.use_nodes=True
    t=g.node_tree;n=t.nodes;L=t.links;out=n.get('Material Output')
    bs=n.get('Principled BSDF');bs.inputs[0].default_value=(.12,.21,.225,1)
    bs.inputs['Metallic'].default_value=.61;bs.inputs['Coat Weight'].default_value=.83;bs.inputs['Coat Roughness'].default_value=.12
    transparent=n.new('ShaderNodeBsdfTransparent');transparent.inputs[0].default_value=(.83,.903,.895,1)
    mix=n.new('ShaderNodeMixShader');L.new(bs.outputs[0],mix.inputs[1]);L.new(transparent.outputs[0],mix.inputs[2]);L.new(mix.outputs[0],out.inputs[0])
    pos=n.new('ShaderNodeNewGeometry');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=8.8;noise.inputs['Detail'].default_value=5
    L.new(pos.outputs[0],noise.inputs[0]);bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00097;bump.inputs['Strength'].default_value=.56;L.new(noise.outputs[0],bump.inputs['Height']);L.new(bump.outputs[0],bs.inputs['Normal'])
    scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(1.,1.,.083);L.new(pos.outputs[0],scale.inputs[0])
    streak=n.new('ShaderNodeTexNoise');streak.inputs['Scale'].default_value=76;streak.inputs['Detail'].default_value=4;L.new(scale.outputs[0],streak.inputs[0])
    tm=n.new('ShaderNodeMapRange');L.new(streak.outputs[0],tm.inputs[0])
    tm.inputs[1].default_value=.295;tm.inputs[2].default_value=.765;tm.inputs[3].default_value=.075;tm.inputs[4].default_value=.40
    L.new(tm.outputs[0],bs.inputs['Roughness'])
    f=n.new('ShaderNodeMapRange');L.new(streak.outputs[0],f.inputs[0]);f.inputs[1].default_value=.25;f.inputs[2].default_value=.79
    f.inputs[3].default_value=.79-.035*i;f.inputs[4].default_value=.42-.05*i
    # Apply film once. Avoid multiplying two layers of simulated glazing.
    addfront=n.new('ShaderNodeMath');addfront.operation='MAXIMUM'
    L.new(f.outputs[0],addfront.inputs[0]);L.new(pos.outputs['Backfacing'],addfront.inputs[1]);L.new(addfront.outputs[0],mix.inputs[0])
    return g
for i in range(4):m['glass'+str(i)]=glass(i)
for i in range(8):
    for j in range(4):
        x=700+(i+.5)*275;z=1100+(j+.5)*350
        pane=obj('Cast light',x,45,z,256,5,330,'glass'+str((i*2+j*j+j*i)%4),.6)
        pane.rotation_euler.z=math.sin(13*i+19*j)*.006
        for sign in (-1,1):
            obj('Glazing bead',x+sign*125,33,z,8,16,328,'gasket',1.7)
            obj('Setting bead',x,32,z+sign*162,245,16,8,'gasket',1.4)
            obj('Weather seal',x,41,z+sign*158,245,5,3.6,'putty',.6)
for i in range(9):
    x=700+i*275
    obj('Tee post',x,48,1800,23,84,1400,'teal',1)
    obj('Bar cap',x,5,1800,30 if i%2==0 else 25,8,1410,'body',1.1)
    if i in (0,4,8):
        for t in [1190,1650,2110,2410]:screw(x,1,t,3,i+t)
for j in range(5):
    z=1100+j*350
    obj('Rail',1800,13,z,2224,29,25,'teal',1.8)
    obj('Face',1800,-4,z,2229,12,15,'body',1.1)
for x in (647,2953):
    obj('Rolled jamb',x,-14,1800,84,26,1430,'teal',2.8)
    obj('Sealant',x+(-45 if x<1000 else 45),-5,1800,8,19,1453,'gasket',1.5)
    for z in (1152,1580,2020,2448):screw(x,-27,z,6,z)
for z in (1086,2522):obj('Returned frame',1800,-32,z,2399,49,40,'teal',2)
obj('Sill cap',1800,-65,1073,2463,182,7,'tin',2)
obj('Toe',1800,-152,1056,2464,22,31,'teal',2)
for x in [612,2988]:obj('Stop',x,-70,1082,9,171,29,'body',1.3)
# Local view box immediately behind the fixed, non-traversable window.
group('05 · Office view box')
obj('Office rear',1800,2530,1680,3440,60,3340,'putty')
for x in (164,3436):
    obj('Office side',x,1385,1690,80,2410,3380,'teal')
for z in (795,2800):obj('Office closure',1800,1350,z,3400,2420,95,'body')
for x in range(340,3380,420):obj('Wall battens',x,2483,1840,21,32,1880,'teal')
for x in (1360,2560):
    obj('Fixture body',x,1140,2472,920,167,112,'body',4)
    box('Diffuser',(x,1140,2412),(889,159,31),bpy.data.materials['glow'],3,setd)
    area('Work light',(x,1250,2393),(x,1950,1530),74,.83,.23,(1,.716,.419))
    for dx in (-360,360):disc('Pendant',x+dx,1140,2610,4,196,'tin','Z')
obj('Notice board',1160,2449,1840,1000,51,700,'wood',4)
for i in range(8):
    o=obj('Ticket',842+i%4*196,2419,1700+(i//4)*299,149,4,212,'paper')
    o.rotation_euler.y=math.sin(i*99)*.12
for j in range(4):obj('Shelf',2520,2110,1040+320*j,1280,501,28,'body')
for dx in [-610,610]:obj('Upright',2520+dx,1870,1520,39,39,1500,'black')
for i in range(14):
    for j in range(3):
        if i//4==j:continue
        x=1990+i*79;z=1190+j*320
        obj('Records',x,1970,z,66,218,267,['tin','teal','body','wood'][(i*j+i)%4],2)
        obj('Paper index',x,1859,z-53,43,3,47,'paper')
obj('Counter',1770,856,1190,2710,577,87,'wood',6)
obj('Console',2240,892,1483,535,103,354,'black',8)
obj('Console foot',2240,868,1291,75,82,131,'body')
for i in range(5):
    obj('Inbox',1090,810,1260+i*47,328,257,43,'teal',2)
    obj('Forms',1090,804,1275+i*47,307,263,23,'paper',2)
for i in range(3):
    w=[825,822,547][i];x=[1112,1938,2625][i]
    obj('Blind head',x,247,2469,w,84,60,'body',3)
    for j in range([13,4,7][i]):
        o=obj('Blind slat',x,263,2421-36*j,w-6,57,3,'putty',1)
        o.rotation_euler.x=[.53,.28,.43][i]
    for a in (-.38,.38):
        h=36*[13,4,7][i]
        disc('Blind cord',x+w*a,237,2440-h/2,1.45,h,'paper','Z',10)
# Context across the lane is only seen on secondary rays. These silhouettes give the glass a view to reflect.
group('06 · Opposite shed')
for x in (-1820,2980,7780):
    obj('Across street',x,-8950,1430,4710,430,4160,'slate' if 'slate' in m else 'body',5)
    obj('Fascia',x,-8660,3370,4730,480,133,'tin',3)
    for dx in (-1820,-785,250,1285):obj('Reflected window',x+dx,-8712,2430,911,112,1077,'putty')
disc('Yard post',5800,-7780,2960,85,6020,'body','Z')
for o in setd.objects:o.visible_camera=False;o.visible_shadow=False;o.visible_diffuse=False
# Match the sign and post finishes to their respective materials.
for n in ['desk.Lintel','desk.Enamel plate','desk.Cast sill','desk.Drip']:
    o=s.objects[n];o.data.materials[0]=m[{'desk.Lintel':'body','desk.Enamel plate':'teal','desk.Cast sill':'concrete','desk.Drip':'tin'}[n]]
add_cams()
bpy.context.view_layer.update()
assert s['pre_skin']==mesh_digest(skins) and s['pre_query']==mesh_digest(proxies)
s.camera=s.objects['QC switch']
if 'save' in args:bpy.ops.wm.save_as_mainfile(filepath=str(P/'Freight-Detail-A.blend'),compress=True)
for n in args:
    if n in ['save','fast']:continue
    k,mode=n.split('.')
    render(k,mode,864 if 'fast' in args else 1440,6 if 'fast' in args else (16 if mode.endswith('clay') else 34))
