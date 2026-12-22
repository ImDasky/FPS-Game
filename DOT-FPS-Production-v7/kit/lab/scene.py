"""Blender 4.3.2. Original open portal, keyed parts and measured outputs, scale 1 unit = 1 m."""
import bpy,sys,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];P=Path(__file__).resolve().parent
src=Path(args[0]).resolve();dest=Path(args[1]).resolve();dest.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(P.parents[1]))
from kit.layout import read,compile_run,validate
from junction import model
layout=read(P/'data'/(args[4]+'.json'));validate(layout)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='Freight yard | Kit 035';s.render.engine='CYCLES'
s.render.resolution_x=int(args[2]);s.render.resolution_y=round(int(args[2])*.625);s.render.resolution_percentage=100
s.cycles.samples=int(args[3]);s.cycles.max_bounces=3;s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=False
s.cycles.sample_clamp_indirect=1.4;s.cycles.sample_clamp_direct=4.0;s.cycles.seed=35;s.render.image_settings.color_mode='RGB';s.render.image_settings.file_format='PNG'
s.world=bpy.data.worlds.new('Overcast');s.world.color=(.137,.185,.235)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.81
def coll(n):
    a=bpy.data.collections.new(n);s.collection.children.link(a);return a
groups=[];fittings=coll('Yard / details')
floor=coll('04   /   Floor and drainage');setd=coll('05   /   Station context');rig=coll('06   /   Review cameras');proxy=coll('07   /   Collision proxies')
proxy.hide_render=True;proxy.hide_viewport=True
parent=None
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
def boxm(n,p,q,k,b=1):return box(n,p,q,mats[k],b)
def cyl(n,p,r,h,k,axis='Z',seg=24,b=.6):return cylinder(n,p,r,h,mats[k],axis,seg,b)
def rod(n,a,b,r,k):
    v=Vector(b)-Vector(a);o=cyl(n,(Vector(a)+Vector(b))/2,r,v.length,k)
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def sign(text,x,y,z,size,k):
    d=bpy.data.curves.new(text,'FONT');d.body=text;d.align_x='CENTER';d.align_y='CENTER';d.size=size*.001;d.extrude=.0017;d.space_character=1.19
    o=add(setd,'Lettering '+text,d,(x,y,z));o.rotation_euler.x=math.pi/2;attach(o,mats[k])
def strip(key,x,y,z,w,h,depth,k):return boxm(key,(x,y,z),(w,depth,h),k,1.6)
def pane_bank(cx,y,z,w,h,n,m):
    for i in range(n):
        for j in range(m):
            x=cx-w/2+w/n*(i+.5);q=z-h/2+h/m*(j+.5)
            k='glass'+str((j*3+i*2+i*j)%5)
            strip('Wired glass',x,y+4,q,w/n-9,h/m-9,8,k)
    for i in range(n+1):strip('Mullion',cx-w/2+w/n*i,y,z,28 if i%2==0 else 15,h+18,44,'black')
    for j in range(m+1):strip('Transom',cx,y-9,z-h/2+h/m*j,w+28,16,39,'black')
for i,col in enumerate([(.089,.145,.156),(.125,.167,.171),(.079,.112,.123),(.15,.193,.191),(.078,.145,.149)]):
    m=mat('Cast glass '+str(i),col,.168,.28,5,.21);bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Coat Weight'].default_value=.61;bs.inputs['Coat Roughness'].default_value=.095
    bs.inputs['Emission Color'].default_value=(*col,1);bs.inputs['Emission Strength'].default_value=.24
    mats['glass'+str(i)]=m
mats.update(tin=mat('Blue zinc',(.14,.188,.172),.51,.47,15,.39),orange=mat('Red oxide',(.36,.076,.026),.6,.16,31,.48),
            buff=mat('Ivory enamel',(.73,.639,.454),.37,.1,15,.19),sea=mat('Mill paint',(.06,.185,.192),.47,.2,17,.41))
def skin(p):
    k=p['id'];W=p['span'];d=np.load(src/(k+'.npy'));surf=surface(k)
    for i,(x1,z1,x2,z2) in enumerate(p['regions']):
        a=d[z1//4:z2//4+1,x1//4:x2//4+1].copy();h,w=a.shape
        z,x=np.indices(a.shape,dtype='f');x=x*4+x1;z=z*4+z1
        uv=np.stack([x/W,z/3400],axis=2).reshape(-1,2)
        # Ease the face into the cut edge to meet the seal. Keep all four patch corners consistent.
        if p['cut']:
            l,b,r,t=p['cut'];distance=np.hypot(np.maximum(0,np.maximum(l-x,x-r)),np.maximum(0,np.maximum(b-z,z-t)))
            a*=np.clip(distance/12,0,1)
        if p['id']=='west' or p['end']==[12000,0]:x-=4*np.clip(1-(W-x)/24,0,1)
        if p['id']=='east' or p['start']==[0,0]:x+=4*np.clip(1-x/24,0,1)
        pts=np.stack([x,-a,z],axis=2)
        ix=np.arange(h*w,dtype='i').reshape(h,w)[:-1,:-1].ravel()
        ids=(ix[:,None]+np.array([0,1,w+1,w],dtype='i')).ravel()
        md=bpy.data.meshes.new('Bond '+k+'.'+str(i));md.vertices.add(a.size);md.vertices.foreach_set('co',(pts*.001).ravel())
        md.loops.add(ids.size);md.loops.foreach_set('vertex_index',ids);md.polygons.add(ix.size)
        md.polygons.foreach_set('loop_start',np.arange(ix.size,dtype='i')*4);md.polygons.foreach_set('use_smooth',np.ones(ix.size,dtype='?'))
        md.update(calc_edges=True);md.uv_layers.new(name='Stock').data.foreach_set('uv',uv[ids].ravel());md.update()
        ob=attach(add(setd,'skin.'+str(i),md,(0,0,0)),surf);ob['width_samples']=w
        if p['kind']=='return':
            if k=='west':x2-=layout['rows'][1]['depth']
            else:x1+=layout['rows'][-2]['depth']
        else:
            if x1==0 and p['start']==[0,0]:x1=20
            if x2==W and p['end']==[12000,0]:x2-=20
        span('Backing.'+str(i),[x1,20,z1],[x2,p['depth'],z2],mats['bed'],0,setd)
        span('Collision.'+str(i),[x1,0,z1],[x2,p['depth'],z2],mats['clay'],0,proxy).display_type='WIRE'
def gate(p):
    w=p['span'];L,_,R,H=p['clear'];D=p['depth'];C=w/2;ow=R-L
    q=model.recipe();q['anchors'][-1]=H-182
    g=model.build(q,dict(clear_mm=[L,R,H],size_mm=[w,3400],proxy_y_mm=[0,D],slabs_xz=[]))
    for f in g['parts']:
        n=f['id']
        if n.startswith('support.') or n=='base.turn':continue
        m=mats[f['finish']]
        o=span(n,f['lo'],f['hi'],m,f['bevel'],setd)
        if n in ('L.lip','R.lip','L.boot','R.boot','L.core','R.core') and p['id']=='freight':
            o.data.materials[0]=surface(n.replace('.',''));uv=o.data.uv_layers.new(name='Profile').data
            extent=(np.array(f['hi'])-f['lo'])*.001
            for poly in o.data.polygons:
                for loop in poly.loop_indices:
                    v=o.data.vertices[o.data.loops[loop].vertex_index].co
                    uv[loop].uv=(.5+(v.y/extent[1] if abs(poly.normal.x)>.95 else v.x/extent[0]),.5+v.z/extent[2])
    for f in g['studs']:
        x,y,z=f['xyz'];n=f['id']
        cyl(n+'.washer',(x,y-1.25,z),12,2.5,'edge','Y')
        cyl(n+'.head',(x,y-6,z),8,7,'iron','Y',6)
    for f in g['sockets']:
        x,y,z=f['xyz'];cyl(f['id']+'.port',(x,y,z+16),14,32,'edge')
        cyl('Mouth',(x,y,z-.4),10,.8,'black' if f['open'] else 'guard')
    sill=g['ramp'];pts=[(x,y,z) for x in sill['span'] for y,z in sill['yz']]
    mesh(setd,'sill',(0,0,0),pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mats['edge'],.57)
    for j,y in enumerate([-26,-43,-60,-77,-94]):
        o=boxm('Tread',(C,y,y*.1+.41),(ow-30,4,1),'black',.34);o.rotation_euler.x=math.atan(.1)
    for j,cx in enumerate(np.linspace(L+40,R-40,1+int(np.ceil((ow-80)/240)))):
        bit=cylinder('Cutter',(cx,45,-1.5),9.45,7,mats['edge'],'Z',24,0,proxy)
        bit.hide_render=True;bit.display_type='WIRE'
        op=s.objects[prefix+'threshold'].modifiers.new('Bore '+str(j),'BOOLEAN')
        op.operation='DIFFERENCE';op.object=bit;op.solver='EXACT'
        cyl('Screw.'+str(j),(cx,45,-2.75),9,4.5,'iron','Z',24,.23)
    # The profile closes a separate collision band around the rough hole.
    for i,(a,b) in enumerate([([L-100,0,0],[L,D,H]),([R,0,0],[R+100,D,H]),([L-100,0,H],[R+100,D,H+100])]):
        span('Collision.infill.'+str(i),a,b,mats['clay'],0,proxy).display_type='WIRE'
    strip('Light spine',C,-49,H+497,1190,126,103,'slate')
    strip('Frosted lens',C,-109,H+470,1090,59,35,'glow')
    for u in (-480,-246,0,246,480):strip('Cage',C+u,-130,H+470,10,76,8,'black')
    for u in [L+32,R-32]:
        for z in (H+66,H+483):cyl('Rivet',(u,-14,z),9,6,'edge','Y',6)
    # Receiving room has a visible second opening to the right of the route.
    for u in (L-190,R+190):
        boxm('Tunnel wall',(u,3170,1700),(170,5660,3400),'slate',4)
        for v in [602,2150,3730,5140]:
            boxm('Runner',(u+(96 if u<C else -96),v,1580),(180,178,3160),'blue',3)
            boxm('Runner cap',(u+(96 if u<C else -96),v,347),(193,195,694),'guard',4)
    for v in (602,2150,3730,5140):
        boxm('Truss',(C,v,2850),(ow+340,168,200),'black',3)
        boxm('Interior strip',(C,v,2718),(ow*.58,143,42),'glow',2)
    strip('Back wall',C,6090,1570,ow+400,3400,180,'tin')
    pane_bank(C,5960,1840,ow*.88,1310,4,3)
    for j in range(2):
        x=C+ow*(.28 if j==0 else .09);y=3320+1050*j
        for z in ([362,1086] if j==0 else [362]):
            boxm('Cargo',(x,y,z),(832,846,716),'sea',9)
            for dz in (-311,298):boxm('Steel band',(x,y,z+dz),(839,851,68),'black',3)
            for dx in (-368,368):boxm('Corner strap',(x+dx,y,z),(52,857,720),'blue',2)
            strip('Label',x+220,y-427,z+81,170,84,6,'buff')
def desk(p):
    a,b,u,v=p['cut'];l,z,r,t=p['clear'];cx=p['span']/2;cz=(z+t)/2
    for n,x,y,w,h in [('L',a+50,cz,100,v-b),('R',u-50,cz,100,v-b),('head',cx,v-50,r-l,100),('base',cx,b+50,r-l,100)]:
        strip('Window.'+n,x,106,y,w,h,224,'tin')
    strip('Cast sill',cx,-50,b+28,u-a+131,82,195,'cement')
    strip('Drip',cx,-145,b+56,u-a+162,27,34,'edge')
    strip('Lintel',cx,-17,v+45,u-a+302,94,87,'slate')
    pane_bank(cx,19,cz,r-l,t-z,8,4)
    strip('Window proxy',cx,110,cz,r-l,t-z,220,'clay').hide_render=True
    o=s.objects[prefix+'Window proxy'];setd.objects.unlink(o);proxy.objects.link(o)
    strip('Enamel plate',cx,-37,2960,2140,350,74,'blue')
    for j in (-1,1):
        strip('Border',cx,-76,2960+j*151,2092,6,4,'buff')
        for i in (-1,1):cyl('Standoff',(cx+1009*i,-79,2960+119*j),8,7,'edge','Y',6)
    sign('DISPATCH',cx,-78,2960,273,'buff')
    strip('Box',p['outlet'],12,3152,129,74,128,'iron')
def rain_pipe(u):
    cyl('Downspout',(u,-83,1760),44,3350,'tin')
    for z in [185,716,1755,2510,3270]:
        cyl('Collar',(u,-83,z),51,56,'iron')
        strip('Cleat',u,-28,z,164,41,64,'black')
        for q in (-69,69):cyl('Nut',(u+q,-63,z),10,12,'edge','Y',6)
    cyl('Boot',(u,-83,141),54,270,'black')
    rod('Elbow',(u,-83,3050),(u,-147,3270),46,'tin')
    cyl('Scupper',(u,-147,3350),47,180,'tin')
    strip('Hopper',u,-111,3413,199,91,232,'slate')
# A separate trim strip receives utility mounts. Geometry follows the bay, never the camera.
def power(p):
    W=p['span'];k=p['id']
    if k=='desk':
        x=W-288;z=1650
        strip('Meter cupboard',x,-112,z,358,524,233,'slate');strip('Enamel door',x,-239,z,327,486,29,'tin')
        strip('Inspection slot',x,-258,z+106,193,66,12,'black')
        strip('Serial',x,-259,z-48,148,52,5,'buff')
        for dx in (-76,76):
            cyl('Flex',(x+dx,-70,705),21,1400,'iron')
            for h in (196,762,1257):cyl('Clamp',(x+dx,-70,h),27,43,'edge')
        for i in range(3):strip('Slot',x,-260,z-171+23*i,201,11,9,'black')
    if k=='freight':
        x=W-350;z=1430
        for dx in (-31,31):cyl('Steel conduit',(x+dx,-38,2160),16,1920,'tin')
        for h in (1927,2672):
            strip('Bracket',x,-59,h,159,38,31,'iron')
            for dx in (-62,62):cyl('Hex',(x+dx,-80,h),8,6,'edge','Y',6)
        strip('Isolator',x,-81,z,310,448,169,'black')
        strip('Enamel',x,-176,z,269,383,36,'guard')
        cyl('Selector',(x,-207,z+36),69,42,'slate','Y')
        strip('Latch',x,-242,z+36,34,92,33,'orange')
        strip('Plate',x,-199,z-95,179,59,8,'buff')
        for j in range(3):
            cyl('Feed',(W-618,-59,3070+38*j),13,574,'iron','X')
        for x in [W-822,W-597,W-365]:strip('Carrier',x,-59,3110,38,176,118,'slate')
    if k=='service':
        for j in range(2):
            strip('Service rail',1505,-23,3040+j*98,2900,49,64,'black')
        for x in range(122,2950,657):strip('Stanchion',x,-42,3092,39,202,119,'iron')
        strip('Height placard',W*.5,-86,3091,1230,268,67,'guard')
        sign('SERVICE',W*.5,-123,3091,153,'black')

def assemble(p):
    global parent,prefix,setd,fittings
    k=p['id'];prefix=k+'.';setd=coll('Bay / '+k);fittings=setd
    parent=add(setd,k,None,(*p['start'],0));parent.rotation_euler.z=math.atan2(p['axis'][1],p['axis'][0]);parent['stock']=p['local_hash']
    W=p['span'];skin(p)
    if p['kind']=='gate':gate(p)
    else:
        strip('Footing',W/2,107,-9,W,18,214,'slate')
        if k=='desk':desk(p)
        else:
            x=1740 if k=='east' else 850
            strip('Louvre surround',x,-26,1900,1160,945,64,'blue')
            strip('Behind grille',x,-61,1900,1040,818,9,'black')
            for j in range(10):
                o=strip('Vent',x,-107,1533+j*82,1027,27,113,'tin');o.rotation_euler.x=.39
            sign('A  /  7' if k=='west' else 'R  /  2',x,-29,2679,221,'buff')
    rain_pipe(p['outlet']);power(p)
    u1=0;u2=W
    if k=='west':u2-=229
    if k=='east':u1+=229
    strip('Coping',(u1+u2)/2,88,3445,u2-u1,90,282,'cement')
    strip('Drip fold',(u1+u2)/2,-56,3465,u2-u1,62,32,'tin')
    parent=None
for panel in layout['rows']:assemble(panel)
setd=coll('Yard / shed and apron');fittings=setd
for v in layout['rows'][1:3]:
    x=v['end'][0];strip('Pier',x,-40,1700,129,3400,101,'cement')
    strip('Pier guard',x,-94,405,151,814,36,'slate')
    for z in [97,728,2960]:
        for dx in [-45,45]:cyl('Anchor',(x+dx,-116 if z<900 else -94,z),8,9,'iron','Y',6)
for v in layout['rows'][1:-1]:
    x=v['start'][0];w=v['span']
    boxm('Ceiling',(x+w/2,3261,3347),(w-1,5820,117),'slate',1)
    boxm('Deck',(x+w/2,3200+v['depth']/2,-64),(w-1,6400-v['depth'],128),'slate',1)
    if v['kind']=='gate':
        for edge in [v['clear'][0]-265,v['clear'][2]+265]:
            u=x+edge
            cyl('Base flange',(u,-328,7),110,50,'black')
            cyl('Safety post',(u,-328,402),68,773,'guard')
            for h in (178,530,700):cyl('Reflector',(u,-328,h),69,52,'black')
            cyl('Post cap',(u,-328,795),69,23,'edge')
            for j in range(6):boxm('Lane dash',(u,-964-771*j,-17.81),(75,652,.32),'guard',.07)
        x+=v['span']/2
        area('Spill',(x,1550,2480),(x,980,250),95,1.1,.59,(.96,.67,.405))
        area('Entry',(x,-166,v['clear'][3]+435),(x,-250,510),32,.98,.19,(1,.59,.315))
        area('Room',(x,3930,2400),(x,3410,890),205,1.15,.55,(.53,.77,1))
    else:strip('Office dark',x+w/2,673,1720,w,3400,100,'slate')
for i in range(-5,14):
    for j in range(5):
        boxm('Slab',(600+1200*i,-550-j*1100,-72),(1197,1097,108),'cement',2)
boxm('Subgrade',(6000,-2304,-162),(27000,17870,62),'black',1)
for x in (-2600,14600):boxm('Side paving',(x,3170,-76),(5199,6339,116),'cement',2)
boxm('Warehouse lid',(6000,3290,3490),(11890,6190,130),'slate',6)
strip('Monitor',6000,2760,4050,11580,1190,2850,'tin')
for i in range(65):strip('Corrugated fold',284+i*179,1319,4030,37,1150,37,'sea')
for i in range(4):pane_bank(1820+2780*i,1270,4108,2520,766,9,3)
strip('Upper casing',6000,1210,4650,11840,128,436,'blue')
strip('Eave',6000,988,4669,11943,49,48,'edge')
for j in range(2):
    x=1404+j*7360
    boxm('Cooler',(x,3460,4920),(1520,1231,668),'tin',10)
    for k in range(7):strip('Air slot',x,2830,4780+k*47,1375,19,68,'slate')
    for z in (4644,5240):boxm('Housing',(x,3460,z),(1553,1263,42),'black',2)
for i in range(3):
    x=9081+374*i;cyl('Extraction',(x,1980,4894),99,726+i*153,'edge')
    cyl('Shield',(x,1980,5257+i*76.5),153,62,'slate')
for x in (-2900,14900):
    boxm('Adjoining shed',(x,4600,2070),(5900,2240,4450),'slate',4)
    strip('Adjoining eave',x,3341,4250,6010,186,405,'black')
    for u in range(-2800,2900,183):strip('Ribs',x+u,3444,2130,42,4090,110,'tin')
# Shallow wet patches, shadow gaps and linear covers in the apron.
wet=mat('Standing water',(.053,.057,.047),.097,.2,2,.23)
wet.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.63
def pool(x,y,w,h,phase):
    rng=np.random.default_rng(phase);edge=[]
    for a in np.arange(0,2*math.pi,2*math.pi/170):
        f=1+.21*math.sin(3*a+phase)+.095*math.sin(11*a)+rng.normal()*.027
        edge.append((math.cos(a)*w*f,math.sin(a)*h*f,0))
    edge.append((0,0,0));mesh(setd,'Wet stone',(x,y,-17.89),edge,[(170,i,(i+1)%170) for i in range(170)],wet)
for i,slot in enumerate(layout['rows'][1:-1]):
    x=slot['start'][0]+slot['outlet'];pool(x,-493,519,288,30+i)
    for t in range(7):pool(x+(237*t)%885-398,-916+81*math.sin(t),11+t*6,7+t*3,t+86*i)
pool(4720,-3120,1560,432,176);pool(3130,-2621,607,116,34)
for i in range(5):
    x=880+2250*i
    boxm('Drain recess',(x,-2020,-17.59),(1220,169,.77),'black',.1)
    for j in range(35):boxm('Drain ribs',(x-582+j*34,-2020,-16.5),(12,154,1.4),'iron',.23)
boxm('Road bed',(5500,-1870,-236),(60000,40000,163),'slate',1)
for x in (-10250,22250):
    boxm('Distant wall',(x,5940,2510),(9700,3220,5310),'tin',6)
    strip('Neighbor roof',x,4280,4870,9890,299,653,'slate')
for u in (-6750,-3040,15050,18490):
    strip('Shed door',u,3377,1510,2680,3170,198,'black')
    for j in range(29):strip('Rolling steel',u,3240,56+j*102,2513,97,118,'tin')
for x in (-135,12135):
    boxm('Side junction',(x,3330,1790),(420,831,3610),'black',4)
for x in (-4230,14640):
    cyl('Pole',(x,1860,3160),83,6320,'iron')
    for j in range(3):boxm('Beam',(x,1860,5340+j*344),(132,1210,94),'slate',1)
for i in range(3):
    pts=[]
    for u in np.linspace(0,1,48):
        pts.append((-4230+18870*u,1630+223*i,5360+344*i-(387+i*127)*math.sin(u*math.pi)))
    for a,b in zip(pts,pts[1:]):rod('Power line',a,b,9,'black')
for i in range(-6,16):
    for j in range(5,10):boxm('Slab',(600+1200*i,-550-j*1100,-72),(1197,1097,108),'cement',2)
for x in (-3540,-2100,-889,12990,14920):
    boxm('Utility locker',(x,1110,736),(1041,1136,1470),'sea',7)
    for z in (85,1379):boxm('Tie',(x,1110,z),(1066,1164,115),'black',3)
    for i in range(6):strip('Strake',x-423+171*i,537,736,24,1201,38,'tin')

# Daylight with warm western key and cool overhead fill.
s.world.color=(.265,.335,.418)
s.world.use_nodes=True
worldtree=s.world.node_tree
bg=worldtree.nodes.get('Background')
bg.inputs[0].default_value=(.265,.335,.418,1)
path=worldtree.nodes.new("ShaderNodeLightPath");mix=worldtree.nodes.new("ShaderNodeMixRGB")
worldtree.links.new(path.outputs['Is Camera Ray'],mix.inputs[0]);mix.inputs[1].default_value=(.265,.335,.418,1);mix.inputs[2].default_value=(1.34,1.62,1.87,1)
worldtree.links.new(mix.outputs[0],bg.inputs[0])
area('Soft sky',(5090,-4750,8120),(5410,750,1740),1680,7,4.5,(.72,.84,1))
area('Street',(-3790,-2340,4430),(450,610,1490),384,3.58,4.25,(.86,.91,1))
area('Side',(14460,-520,4680),(11540,640,1400),427,4,3,(.68,.8,1))
d=bpy.data.lights.new('Long shadows','SUN');d.energy=4.22;d.angle=.073;d.color=(1,.746,.53)
sun=add(rig,'Sun',d,(200,-4040,6300));lookat(sun,(8080,0,0))
views={
'yard':((13730,-11860,2120),(6720,287,2110),36.8),
'other':((-2290,-11770,2280),(5350,420,2010),37.6),
'eye':((3440,-3675,1630),(6330,500,1530),32),
'glass':((559,-3120,1740),(2090,0,1880),48),
'joint':((7440,-1240,1370),(8480,0,1330),53),
'turn':((13360,-2030,1810),(11982,240,1710),53),
'plan':((6000,-15480,1830),(6000,0,1830),40)}
cams={}
for name,(pos,tgt,lens) in views.items():
    o=add(rig,'View / '+name,bpy.data.cameras.new(name),pos);lookat(o,tgt);o.data.lens=lens;o.data.clip_start=.008;cams[name]=o
s.camera=cams['yard'];s.render.filepath='//Freight-'
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
s['layout']=args[4]
if 'save' in args:bpy.ops.wm.save_as_mainfile(filepath=str(dest/('Freight-'+args[4]+'.blend')),compress=True)
for which in args[5:]:
    if which=='save':continue
    n,mode=which.split('.');s.camera=cams[n];s.view_layers[0].material_override=mats['clay'] if mode=='clay' else None
    if n not in ('yard','other') and int(args[2])>1440:s.render.resolution_x=1440;s.render.resolution_y=900
    count=int(args[3]) if n in ('yard','other') else min(32,int(args[3]))
    s.cycles.samples=count if mode=='lit' else max(4,count//2)
    s.render.filepath=str(dest/(args[4]+'-'+n+'-'+mode+'.png'));bpy.ops.render.render(write_still=True)
