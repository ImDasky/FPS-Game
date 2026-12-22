"""Freight A / second industrial window study. Use on a copy of the first detail scene."""
import bpy,numpy as np,math,sys,json,hashlib,random
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from stock import catalog,width
from cameras import s,create,render
args=sys.argv[sys.argv.index('--')+1:]
with open(bpy.data.filepath,'rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()=='f8c0ce8262cea065be787f76224210a5c97375bf7d14768ade335e6ef574bd6d'
rng=random.Random(573)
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
def group(n):
    global setd,fittings
    setd=coll('Window / '+n);fittings=setd
def cut(o):bpy.data.objects.remove(o,do_unlink=True)
for c in list(s.collection.children):
    if c.name.startswith('Study / 04'):
        for o in list(c.objects):cut(o)
        bpy.data.collections.remove(c)
for o in list(s.objects):
    if o.name in ('desk.Lintel','desk.Cast sill','desk.Drip','desk.Enamel plate','desk.Window.L','desk.Window.R','desk.Window.head','desk.Window.base') or o.name.startswith(('desk.Border','desk.Standoff')):cut(o)
    elif o.name.startswith(('Transom','Mullion','Wired glass')) and o.parent==None:cut(o)
atlas=json.loads((P/'maps'/'atlas.json').read_text())
imgs=[]
for k in ('finish','response'):
    im=bpy.data.images.load(str(P/'maps'/(k+'.png')));im.colorspace_settings.name='sRGB' if k=='finish' else 'Non-Color';im.pack();imgs.append(im)
def uv(k,x,y):
    a=atlas['index'][k];p=catalog[k]
    return ((a['x']+x*a['w']/p['length'])/atlas['W'],1-(a['y']+y*a['h']/p['dist'][-1])/atlas['H'])
def base(n,c,r=.59,m=0):
    t=bpy.data.materials.new('Shop / '+n);t.use_nodes=True
    b=t.node_tree.nodes.get('Principled BSDF');b.inputs[0].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    return t
def feed(t,idx):
    i=t.node_tree.nodes.new('ShaderNodeTexImage');i.image=imgs[idx];i.location=(-840,230-idx*340);return i
def split(t,i):
    q=t.node_tree.nodes.new('ShaderNodeSeparateColor');t.node_tree.links.new(i.outputs[0],q.inputs[0]);q.location=(-540,-120);return q
def layered(name,d):
    t=base(name,(0,0,0));b=t.node_tree.nodes['Principled BSDF'];l=t.node_tree.links.new
    l(feed(t,0).outputs[0],b.inputs[0]);q=split(t,feed(t,1))
    l(q.outputs[0],b.inputs['Roughness']);l(q.outputs[1],b.inputs['Metallic'])
    g=t.node_tree.nodes.new('ShaderNodeBump');g.inputs['Strength'].default_value=.88;g.inputs['Distance'].default_value=.001*d;g.location=(-270,-240)
    l(q.outputs[2],g.inputs['Height']);l(g.outputs[0],b.inputs['Normal']);return t
coat=layered('Strip steel • aged enamel',.49);cast=layered('Cast stone • runnels',1.42);putty=layered('Bedding • tooling marks',.32)
black=base('Seal • recess',(.011,.014,.012),.77);oil=base('Ebonized hardware',(.048,.057,.052),.39,.73)
edge=base('Worn nickel',(.32,.299,.247),.38,.82);brown=base('Oxide collar',(.19,.068,.027),.74,.12)
brass=base('Identification brass',(.407,.245,.088),.36,.7)
cream=base('Ivory enamel',(.73,.665,.48),.43,.06)
paint=base('Return paint',(.038,.086,.082),.54,.06)
def polygon(n,verts,faces,material,tex,bev=0):
    o=mesh(setd,n,(0,0,0),np.array(verts),faces,material,bev)
    layer=o.data.uv_layers.new(name='Physical unwrap')
    layer.data.foreach_set('uv',np.asarray(tex,dtype='f').ravel());o.data.update();return o
def bar(k,start,vertical,center,length=None,offset=0,depth=0,bev=.55):
    p=catalog[k];points=p['profile'];d=p['dist'];end=length or p['length']
    a=[];v=[];f=[];tex=[]
    for i,pt in enumerate(points):
        n=1
        if k=='sill' and i in (0,1,2,3,4):n=math.ceil((d[i+1]-d[i])/2.7)
        for j in range(n):
            r=j/n;u,y=pt;u2,y2=points[(i+1)%len(points)]
            a.append((u+(u2-u)*r,y+(y2-y)*r,d[i]+(d[i+1]-d[i])*r))
    N=len(a);K=1
    if k=='sill':
        K=844
        rr=np.random.default_rng(8842)
        # Cast surface with a few broken arrises and a population of smaller blowholes.
        xm,sm=np.meshgrid(np.linspace(0,end,K+1),np.array([q[2] for q in a]),indexing='ij')
        dis=rr.normal(0,.24,xm.shape)
        for j in range(310):
            xc=rr.uniform(0,end);sc=rr.uniform(4,163);r=rr.uniform(1.3,5.2)
            if j<22:sc=rr.choice([7,54]);r=rr.uniform(5,15)
            if j==0:xc=95;sc=54;r=15
            sl=slice(max(0,int(xc/3-r)),int(xc/3+r)+2)
            dis[sl]+=np.clip(1-((xm[sl]-xc)/(r*1.6))**2-((sm[sl]-sc)/r)**2+rr.normal(0,.067,xm[sl].shape),0,1)*r*.68
    for j in range(K+1):
        t=j*end/K
        for i,(u,y,dist) in enumerate(a):
            if k=='sill' and y<=-26:
                m=dis[j,i];y+=m*min(1,max(0,(-y-139)/20));u-=m*min(1,max(0,(u-38)/15))
            v.append((center+u,y+depth,start+t) if vertical else (start+t,y+depth,center+u))
    for i in range(N):
        i2=(i+1)%N;u0=a[i][2];u1=a[i2][2] if i2 else d[-1]
        for j in range(K):
            n=j*N;face=[n+i,n+N+i,n+N+i2,n+i2];left=offset+j*end/K;right=left+end/K
            coords=[uv(k,left,u0),uv(k,right,u0),uv(k,right,u1),uv(k,left,u1)]
            if vertical:face.reverse();coords.reverse()
            f.append(face);tex.extend(coords)
    for j in (0,K):
        seq=list(range(N))
        if bool(j)!=vertical:seq.reverse()
        f.append([j*N+i for i in seq])
        for i in seq:tex.append(uv(k,end/2+a[i][1],min(d[-1],max(0,d[-1]*.4+a[i][0]))))
    o=polygon('Profile / '+k,v,f,cast if k=='sill' else coat,tex,bev if k!='sill' else 0)
    o['profile']=k;o['length_mm']=end;o['station_mm']=offset;return o
def fast(x,y,z,r=6):
    # Recessed stack with an actual split in the head
    cylinder('Bed',(x,y-.35,z),r*1.69,1.1,brown,'Y',32,.32)
    cylinder('Washer',(x,y-1.35,z),r*1.42,1.45,oil,'Y',36,.31)
    cylinder('Countersink',(x,y-2.3,z),r*1.12,1.05,edge,'Y',32,.24)
    cylinder('Slot bed',(x,y-3,z),r,1,black,'Y',32,.14)
    rot=rng.random()*math.pi
    for a in [0,math.pi]:
        path=[(r*math.cos(t+a),r*math.sin(t+a)) for t in np.linspace(.13,math.pi-.13,18)]
        pts=[(u,h,v) for h in [-.92,.92] for u,v in path]
        faces=[list(range(18)),list(reversed(range(18,36)))]+[(i,i+18,(i+1)%18+18,(i+1)%18) for i in range(18)]
        o=mesh(setd,'Slotted screw',(x,y-3.72,z),pts,faces,edge,.22);o.rotation_euler.y=rot
def lettering(text,pt,size,m,spacing=1.03):
    d=bpy.data.curves.new('Letter press','FONT');d.body=text;d.align_x='CENTER';d.align_y='CENTER';d.space_character=spacing;d.size=size*.001;d.extrude=.00045;d.bevel_depth=.00018
    o=add(setd,'Type / '+text,d,pt);o.rotation_euler.x=math.pi/2;attach(o,m);return o
def plate(n,p,d,b):
    o=box(n,p,d,coat,b)
    layer=o.data.uv_layers.new(name='Strip offcut');a=(p[0]*31+p[2]*3)%2360+126
    for face in o.data.polygons:
        for i in face.loop_indices:
            v=o.data.vertices[o.data.loops[i].vertex_index].co*1000
            x=v.x if abs(face.normal.x)<.5 else v.y
            y=v.z if abs(face.normal.z)<.5 else v.y
            layer.data[i].uv=uv('arch',a+x,12+(y+d[2]/2)*63/d[2])
    o.data.update();return o
group('01 • Subframe and masonry interface')
for side,X in enumerate([644,2956]):
    sg=1 if side==0 else -1
    box('Liner',(X+sg*6,104,1834),(94,222,1530),paint,2)
    box('Backer rod',(X-sg*49,-13,1818),(15,20,1500),black,4)
    box('Dry seal',(X-sg*54,-18,1818),(9,17,1500),oil,3)
    bar('jamb'+str(side),1090,True,X)
    for z in (1199,1587,2007,2401): fast(X,-28,z,6.9)
    for z in (1123,2477):
        plate('Housed corner',(X,-32,z),(95,8,26),1.6)
        for a in [-31,31]:fast(X+a,-36,z,4)
box('Backing head',(1800,108,2551),(2208,216,98),paint)
box('Rear upstand',(1800,109,1050),(2396,215,96),black)
bar('head',605,False,2555)
for x in (655,1128,1800,2472,2945):fast(x,-28,2555)
bar('arch',449,False,2645)
for x in (511,692,1755,1845,2908,3151):fast(x,-64,2645,8.3)
bar('canopy',560,False,2590)
bar('sill',534,False,1000)
shoe=bar('shoe',605,False,1088)
for x in [731,1054,1522,2078,2546,2869]:
    tool=box('Weep tool',(x,-51,1086),(36,22,8),oil,1.65)
    tool.hide_render=True;tool.hide_viewport=True;tool.display_type='WIRE'
    op=shoe.modifiers.new('Weep opening','BOOLEAN');op.operation='DIFFERENCE';op.object=tool;op.solver='EXACT'
    plate('Weep hood',(x,-57.5,1091),(43,12,3.5),1.1).rotation_euler.x=.21
    box('Weep cavity',(x,-38,1086),(45,1.1,13),black,.45)
    for dx in [-20,20]:box('Hood return',(x+dx,-57,1087),(2.9,9,7.7),oil,1.1)
for x in (608,2992):
    box('End dam',(x,-87,1064),(6,134,13),oil,1.4).rotation_euler.x=.078
    box('Flashing clip',(x,-110,1066),(8,22,10),edge,1.1).rotation_euler.x=.078
# Scale on the sill. Keep the walking surface clear.
for j in range(215):
    x=rng.uniform(557,3043);d=rng.uniform(59,155)
    if j<135:d=60+rng.expovariate(.06)
    if d>157:continue
    z=1066-11*(d-25)/135
    r=rng.uniform(.34,1.66)*(1.6 if j%7==0 else 1)
    v=[(r*math.cos(a),r*math.sin(a)*.63,rng.uniform(-.14,.24)) for a in np.linspace(0,2*math.pi,6)[:-1]]
    o=mesh(setd,'Sill grit',(x,-d,z+.25),v+[(0,0,r*.43)],[(i,(i+1)%5,5) for i in range(5)],rng.choice([oil,brown,black,paint,edge]))
    o.rotation_euler.z=rng.random()*6.28
for x in [645,2955]:
    for z in [1123,2477]:
        plate('Corner strap',(x,-30,z+(33 if z==1123 else -33)),(23,6,41),1)
        fast(x,-33,z+(39 if z==1123 else -39),4.1)
# Track and sill weather strip
box('Bed seal',(1800,-50,1066),(2387,14,7),black,2)
group('02 • Divided lights')
for i in range(9):
    x=700+275*i
    bar('post'+str(i),1100,True,x)
    if i in (0,4,8):
        for t in [70,419,987,1330]:fast(x+(2 if i==0 else -2 if i==8 else 0),-11 if i==4 else -3,t+1100,5.3 if i==4 else 4.3)
for j in range(5):
    z=1100+350*j
    for i in range(8):
        l=700+i*275+width(i)/2;r=700+(i+1)*275-width(i+1)/2
        bar('rail'+str(j),l,False,z,r-l,l-690)
# Folded steel angle carrying a stamped repair date
box('Brass plate seat',(644,-29,1380),(64,4,105),black,2)
box('Repair marker',(644,-31.8,1380),(61,2,102),brass,1.8)
for z in (1338,1422):fast(644,-33,z,2.9)
for msg,z,size in [('SHOP',1401,13),('17',1380,29),('11 / 84',1358,10)]:lettering(msg,(644,-33,z),size,black)
def glass(upper=False):
    t=base('Foundry glass' if upper else 'Dispatch • glazing with deposited dust',(.061,.102,.102),.14,.18)
    bs=t.node_tree.nodes.get('Principled BSDF');bs.inputs['Coat Weight'].default_value=.58
    g=t.node_tree.nodes;link=t.node_tree.links.new
    q=split(t,feed(t,1))
    from glass import film
    return film(t,q,upper)
win=glass();high=glass(True)
def pane(n,X,Z,W,H,y,k,mat,reflect=False):
    uv1=[uv(k,x,z) for x,z in [(0,0),(270,0),(270,350),(0,350)]]
    if reflect:uv1=uv1[1::-1]+uv1[3:1:-1]
    o=polygon(n,[(X+dx*W/2,y,Z+dz*H/2) for dx,dz in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)],mat,uv1)
    o['sheet_mapping']=k;return o
def ring(title,X,Z,W,H,sections,mat,seed=0):
    pts=[];tex=[];f=[]
    off=seed*113%570
    for (border,y) in sections:
        pts.extend([(X+a*(W/2-border),y,Z+b*(H/2-border)) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    for i in range(len(sections)-1):
        for a in range(4):
            b=(a+1)%4;idx=i*4
            f.append([idx+a,idx+b,idx+4+b,idx+4+a])
            m,n=sections[i][0],sections[i+1][0];w=W if a%2==0 else H
            tex.extend([uv('mat',off+x,t) for x,t in [(m,m),(w-m,m),(w-n,n),(n,n)]])
            off=(off+271)%1387
    if title=='knifed putty':
        # Shallow waviness of the compound. The outside and bed lines stay constrained.
        pts=[];f=[];tex=[]
        for a in range(4):
            b=(a+1)%4;w=W if a%2==0 else H
            def coord(r,k):
                x,y=[(-1,-1),(1,-1),(1,1),(-1,1)][k]
                return np.array([x*(W/2-r),y*(H/2-r)])
            ns=int(w/5)
            for j in range(ns+1):
                t=j/ns;rim=(rng.uniform(-.7,.7)+math.sin(t*21+seed)*.53)*min(1,ns*t,ns*(1-t))
                for ix,(r,y) in enumerate(sections):
                    r+=rim*[0,.46,1,1][ix]
                    u,v=coord(r,a)*(1-t)+coord(r,b)*t
                    pts.append((X+u,y+(rng.uniform(-.39,.39) if ix in (1,2) and 0<j<ns else 0),Z+v))
                    if ix==3 or j==ns:continue
                    start=len(pts)-1
                    f.append((start,start+4,start+5,start+1))
                    for jj,ii in [(j,ix),(j+1,ix),(j+1,ix+1),(j,ix+1)]:
                        z=sections[ii][0];tex.append(uv('mat',off+z+(w-2*z)*jj/ns,z))
            off=(off+271)%1387
    return polygon('Glazing / '+title,pts,f,mat,tex)
group('03 • Bedding and glass')
for i in range(8):
    for j in range(4):
        X=837.5+275*i;Z=1275+350*j
        pane('Dispatch pane',X,Z,266,341,40.8,'pane'+str((j*3+i*5+i*j)%6),win,(i+j)%2)
        ring('knifed putty',X,Z,267,342,[(0,18.8),(4.1,20.1),(14.8,39.8),(15.5,40.7)],putty,4*i+j)
        ring('bedding',X,Z,267,342,[(0,45.95),(8,45.95),(8,40.82)],black)
        ring('seal line',X,Z,267,342,[(15.25,40.2),(17.3,40.25)],black)
# Fixed opaque reveal behind the exterior profiles
for x in [691,2909]:box('Jamb reveal',(x,33,1800),(11,60,1412),paint,1.6)
group('04 • Enamel sign')
bar('nameplate',730,False,2960)
box('Backing case',(1800,-25,2960),(2136,73,347),oil,3)
for z in (2801,3119):box('Enamel keyline',(1800,-78,z),(2104,2,4),cream,1)
for x in (749,2851):box('Enamel return',(x,-78,2960),(4,2,319),cream,1)
for x in (790,2810):
    for z in (2841,3079):fast(x,-77,z,8)
label=s.objects['desk.Lettering DISPATCH'];label.location.y=-.080;label.data.bevel_depth=.00072;label.data.materials[0]=cream
group('05 • Clerestory')
for h in range(4):
    X=1820+2780*h
    start=X-1260
    bar('skirt'+str(h),X-1390,False,3648,depth=1246)
    bar('edge'+str(h),30+2980*h,False,4669,depth=998)
    for i in range(10):
        x=start+i*280
        bar('tower'+str((h+i)%4),3714,True,x,depth=1215)
        for z in (3764,4452):fast(x,1211,z,4.9)
    for j in range(4):
        z=3725+j*766/3
        for i in range(9):bar('high'+str((h+j)%4),start+i*280+16,False,z,248,41+i*280,1215)
    for i in range(9):
        for j in range(3):
            x=start+(i+.5)*280;z=3725+(j+.5)*766/3
            pane('Upper pane',x,z,271,766/3-9,1255,'pane'+str((h+i*3+j*5+i*j)%6),high,(i+j)%2)
            ring('upper bedding',x,z,272,766/3-8,[(0,1233),(15,1254.7)],putty,23*h+i+j)
    for side in (-1,1):
        box('Cover return',(X+side*1280,1253,4108),(29,94,795),paint,1.8)
    box('Upper shadow pocket',(X,1327,4108),(2550,17,786),oil)
    for i in range(9):
        x=X-1120+i*280
        if (h*7+i) % 5 == 4:
            for j in range(9):
                o=box('Internal louvre',(x,1289,3788+j*79),(260,30,49),paint,1.7);o.rotation_euler.x=.56
    for z in (3700,4512):box('Flash return',(X,1260,z),(2575,125,24),oil,1)
    for i in range(7):box('Drip bracket',(X-1180+i*390,1170,4580),(40,273,24),edge,1.7)
s.cycles.min_transparent_bounces=5;s.cycles.min_light_bounces=3
create();s.camera=s.objects['QC office'];s.render.filepath='//Dispatch-'
if 'save' in args:
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'Freight-Window-A.blend'),compress=True)
render([x for x in args if x!='save'])
