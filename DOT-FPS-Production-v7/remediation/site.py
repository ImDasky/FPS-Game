"""Rebuild the depot perimeter and service corridor. All geometry coordinates in mm."""
import bpy,sys,numpy as np,math,random,json,hashlib
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from terrain import *
from shots import s,create,render
meta=json.loads((P/'records/window.json').read_text());previous=meta['records']
with open(bpy.data.filepath,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==meta['scene']
args=sys.argv[sys.argv.index('--')+1:];rng=random.Random(246)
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
    setd=coll('Remedy / '+n);fittings=setd
def plain(k,c,r,m=0):
    mat=bpy.data.materials.new('Foundry / '+k);mat.use_nodes=True
    b=mat.node_tree.nodes['Principled BSDF']
    b.inputs[0].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    return mat
def mapped(k,distance):
    t=plain(k,(.12,.12,.12),.55);l=t.node_tree.links.new;g=t.node_tree.nodes;b=g['Principled BSDF']
    def tex(n):
        o=g.new('ShaderNodeTexImage');im=bpy.data.images.load(str(P/'data'/(n+('.png' if n.endswith('-data') else '.jpg'))))
        im.colorspace_settings.name='sRGB' if n.endswith('-color') else 'Non-Color';im.pack();o.image=im;return o
    alb=tex(k+'-color');alb.location=(-1060,350);img=tex(k+'-data');img.location=(-1060,-230)
    q=g.new('ShaderNodeSeparateColor');q.location=(-741,-206);l(img.outputs[0],q.inputs[0])
    b1=g.new('ShaderNodeBump');b1.inputs['Strength'].default_value=.81;b1.inputs['Distance'].default_value=distance*.001;l(q.outputs[2],b1.inputs['Height']);b1.location=(-451,-390)
    l(q.outputs[0],b.inputs['Roughness'])
    if k=='yard':
        grain=tex('aggregate');grain.location=(-1070,780)
        uv=g.new('ShaderNodeTexCoord');uv.location=(-1640,800)
        vec=g.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.location=(-1390,800)
        vec.inputs[1].default_value=(1200*(MAX-MIN)/1024,1100*ROWS/1024,1)
        l(uv.outputs['UV'],vec.inputs[0]);l(vec.outputs[0],grain.inputs['Vector'])
        split=g.new('ShaderNodeSeparateColor');split.location=(-710,690);l(grain.outputs[0],split.inputs[0])
        mix=g.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-216,460)
        mix.inputs[0].default_value=.89;l(alb.outputs[0],mix.inputs[1]);l(split.outputs[0],mix.inputs[2]);l(mix.outputs[0],b.inputs[0])
        l(q.outputs[1],b.inputs['Coat Weight']);b.inputs['Coat Roughness'].default_value=.19;b.inputs['Coat IOR'].default_value=1.33
        fine=g.new('ShaderNodeBump');fine.location=(-240,-134);fine.inputs['Strength'].default_value=.76;fine.inputs['Distance'].default_value=.00084
        l(split.outputs[2],fine.inputs['Height']);l(b1.outputs[0],fine.inputs['Normal']);l(fine.outputs[0],b.inputs['Normal'])
    else:
        l(alb.outputs[0],b.inputs[0]);l(q.outputs[1],b.inputs['Metallic']);l(b1.outputs[0],b.inputs['Normal'])
    return t
stock=mapped('stock',.59);yard=mapped('yard',.92)
index=json.loads((P/'data/index.json').read_text())
black=plain('Rubber',(.013,.014,.013),.66);dark=plain('Cast iron',(.038,.043,.042),.44,.71)
metal=plain('Hot dipped',(.221,.202,.164),.41,.76);nickel=plain('Contact edge',(.36,.34,.285),.27,.81)
rust=plain('Old scale',(.138,.054,.027),.72,.19);shadow=plain('Void',(.004,.005,.006),.92)
white=plain('Enamel type',(.83,.756,.54),.41);tape=plain('Black sheeting',(.028,.029,.026),.32,.37)
watermat=plain('Rain film',(.035,.039,.039),.078,.17);b=watermat.node_tree.nodes['Principled BSDF'];b.inputs['Coat Weight'].default_value=.92;b.inputs['Coat Roughness'].default_value=.055;b.inputs['Coat IOR'].default_value=1.33
def uv(k,u,v):
    x,y,w,h=index['parts'][k];W,H=index['size']
    return ((x+w*u)/W,1-(y+h*v)/H)
def wrap(o,k,roll=False,full=False):
    if len(o.data.materials):o.data.materials[0]=stock
    else:o.data.materials.append(stock)
    o['sheet_mapping']=k
    data=o.data;layer=data.uv_layers.active or data.uv_layers.new(name='Physical')
    vt=np.array([list(v.co) for v in data.vertices]);extent=np.ptp(vt,0)
    pos=(vt-vt.min(axis=0))/np.maximum(extent,1e-8)
    ox=oy=0;fx=fy=1
    if not full:
        fx=rng.uniform(.48,.93);fy=rng.uniform(.52,.98)
        ox=rng.uniform(0,1-fx);oy=rng.uniform(0,1-fy)
    for p in data.polygons:
        axis=int(np.argmax(np.abs(p.normal)));a,b=[(1,2),(0,2),(0,1)][axis]
        for i in p.loop_indices:
            j=data.loops[i].vertex_index;u=pos[j,a];v=1-pos[j,b]
            if roll and axis!=2:
                u=math.atan2(vt[j,1],vt[j,0])/(2*math.pi)%1
                if u<.03 and p.center.y<0:u+=1
            layer.data[i].uv=uv(k,ox+u*fx,oy+v*fy)
    return o
def block(n,x,y,z,w,d,h,k,bevel=1,full=False):
    o=box(n,(x,y,z),(w,d,h),stock if isinstance(k,str) else k,bevel)
    return wrap(o,k,False,full) if isinstance(k,str) else o
def disk(n,x,y,z,r,d,m,axis='Y',sides=24,b=.45):
    o=cylinder(n,(x,y,z),r,d,stock if isinstance(m,str) else m,axis,sides,b)
    return wrap(o,m,True,True) if isinstance(m,str) else o
def bolt(x,y,z,r=6,axis='Y'):
    for title,rr,offset,d,mat,sides in [('Collar',1.67,.08,.21,rust,16),('Washer',1.45,.21,.32,dark,20),('Hex head',1,.67,.74,metal,6),('Stud',.49,1.10,.24,nickel,16)]:
        p=Vector((x,y,z))+{'X':Vector((1,0,0)),'Y':Vector((0,-1,0)),'Z':Vector((0,0,1))}[axis]*r*offset
        disk(title,*p,rr*r,d*r,mat,axis,sides,.19)
def rod(n,a,b,r,k):
    pos=(Vector(a)+Vector(b))*.5;v=Vector(b)-Vector(a)
    o=disk(n,*pos,r,v.length,k,'Z');o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def caption(msg,x,y,z,h,k,angle=0):
    d=bpy.data.curves.new(msg,'FONT');d.size=h*.001;d.align_x='CENTER';d.align_y='CENTER';d.body=msg;d.space_character=1.15;d.extrude=.00049
    o=add(setd,'Mark '+msg,d,(x,y,z));o.rotation_euler=(math.pi/2,0,angle);return attach(o,k)
def remove(prefixes):
    for o in list(s.objects):
        if o.name.startswith(prefixes) and not o.hide_render and not any('Collision' in c.name for c in o.users_collection):bpy.data.objects.remove(o,do_unlink=True)
def batch(n,points,faces,mat,uvs=None,smooth=False):
    pts=np.asarray(points,'f').reshape(-1,3);ids=np.asarray(faces,'i').reshape(-1,4);md=bpy.data.meshes.new(n)
    md.vertices.add(len(pts));md.vertices.foreach_set('co',(pts*.001).ravel())
    md.loops.add(ids.size);md.loops.foreach_set('vertex_index',ids.ravel());md.polygons.add(len(ids));md.polygons.foreach_set('loop_start',np.arange(len(ids),dtype='i')*4)
    if smooth:md.polygons.foreach_set('use_smooth',np.ones(len(ids),dtype='?'))
    md.update(calc_edges=True)
    if uvs is not None:md.uv_layers.new(name='Yard').data.foreach_set('uv',np.asarray(uvs,'f').reshape(-1,2)[ids].ravel())
    md.update();return attach(add(setd,n,md,(0,0,0)),mat)
def sides(n,pts,seq):
    edge=pts[seq];lo=edge.copy();lo[:,2]=-126
    a=np.arange(len(edge)-1,dtype='i');b=a+len(edge)
    return batch(n,np.vstack([edge,lo]),np.stack([a,a+1,b+1,b],1),dark)
def floor():
    group('ground');remove(('Slab','Lane dash','Wet stone','Drain ribs','Drain recess'))
    stats=dict(slab_count=0,recesses=0,water_faces=0,levels=[],peak_mm=0)
    for i in range(MIN,MAX):
        for j in range(ROWS):
            x,d,z,cut=sample(i,j);h,w=z.shape
            v=np.stack([x,-d,z],2).reshape(-1,3);g=np.arange(x.size,dtype='i').reshape(x.shape)
            a=g[:-1,:-1];ids=np.stack([a,a+w,a+w+1,a+1],2)
            keep=np.ones(a.shape,bool)
            if cut:
                cx=1200*i+600
                keep=~((abs(x[:-1,:-1]+5-cx)<500)&(abs(d[:-1,:-1]+5-2020)<100))
                stats['recesses']+=1
                for u in [cx-500,cx+500]:sides('Drain wall',v,g[(x==u)&(abs(d-2020)<=100)])
                for dd in [1920,2120]:sides('Drain wall',v,g[(d==dd)&(abs(x-cx)<=500)])
            tex=np.stack([(x-1200*MIN)/(1200*(MAX-MIN)),1-d/(1100*ROWS)],2)
            o=batch('Paving %d %d'%(i,j),v,ids[keep],yard,tex,True);o['panel']=[i,j]
            stats['slab_count']+=1;stats['peak_mm']=max(stats['peak_mm'],float(np.ptp(z)))
            sides('Joint return',v,np.r_[g[0,:],g[1:,-1],g[-1,-2::-1],g[-2::-1,0]])
            for wet,level in water(x,d,z):
                if (wet & ~keep).any():raise ValueError('Water crossed drain opening')
                indices,inv=np.unique(ids[wet].ravel(),return_inverse=True)
                p=v[indices].copy();p[:,2]=level
                batch('Basin film',p,inv.reshape(-1,4),watermat)
                stats['water_faces']+=int(wet.sum());stats['levels'].append(level)
    for x in SINKS:
        block('Catchpit',x,-2020,-119,998,198,12,shadow)
        for sg in [-1,1]:
            block('Channel lip',x,-2020+sg*90,-43,998,19,29,'steel',2)
            block('Seat',x,-2020+sg*69,-61,971,33,12,dark)
            block('End block',x+sg*487,-2020,-43,24,161,29,'steel',1.2)
            for xx in [-453,453]:bolt(x+xx,-2020+sg*68,-28,4.8,'Z')
        for off in [-239,239]:
            block('Sump spine',x+off,-2020,-48,471,17,22,dark)
            for side in [-1,1]:block('Bearer',x+off,-2020+side*68,-41,471,21,26,'steel',1.6)
            for r in range(12):
                xx=x+off+(r-5.5)*39
                block('Cast bar',xx,-2020,-41,19,117,25,'steel',2.5)
                block('Crown',xx,-2020,-28.5,11,102,1.8,metal,.7)
        for xx in [-329,-166,7,122,292,397]:
            disk('Drain pin',x+xx,-2110,-28,4,2,dark,'Z',12)
    for o in list(s.objects):
        if o.name.startswith(('Side paving','Deck','Road bed')):wrap(o,'deck',False,True)
    # Small fragments gather along distorted slab edges and around the seat.
    rocks=[];faces=[]
    for j in range(1640):
        x=rng.uniform(-1230,13300);d=rng.uniform(240,6120)
        if j%3==0:x=round(x/1200)*1200+rng.gauss(0,21)
        if j%3==1:d=round(d/1100)*1100+rng.gauss(0,16)
        if any(abs(x-q)<525 and abs(d-2020)<123 for q in SINKS):continue
        if min(x%1200,1200-x%1200,d%1100,1100-d%1100)<4:continue
        z=float(raw(np.array([x]),np.array([d]))[0]);r=rng.uniform(.85,5.3)
        k=len(rocks);angle=rng.random()*6.28
        for level in [0,1]:
            for a in range(5):
                t=angle+2*math.pi*a/5;rr=r*rng.uniform(.64,1.21)*(1-.59*level)
                rocks.append((x+math.cos(t)*rr*1.37,-d+math.sin(t)*rr,z+(.47*r if level else -6)))
        for a in range(5):faces.append([k+a,k+(a+1)%5,k+5+(a+1)%5,k+a+5])
        faces.extend([[k+5,k+6,k+7,k+8],[k+5,k+8,k+9,k+5]])
    batch('Joint grit',rocks,faces,metal)
    (P/'records/terrain.json').write_text(json.dumps(stats,indent=2))
floor()
# Profiles at the existing apertures. Cross-sections and clearances are held fixed.
def finish_parts():
    for name,rec in previous.items():
        o=s.objects.get(name)
        if not o or o.type!='MESH':continue
        f=rec['family'];n=name.lower()
        if f=='lining':
            if n.startswith('freight.') and rec['kinds']==['mapped']:continue
            side=0 if '.l.' in n else 1
            if n.endswith(('.l.core','.r.core','.l.lip','.r.lip','.l.boot','.r.boot')):
                wrap(o,{'core':'jamb','lip':'lip','boot':'foot'}[n.rsplit('.',1)[-1]]+str(side),False,True)
            elif any(k in n for k in ['.h.face','.h.rear','.rear','flashing.back','.h.core','.cap']):wrap(o,'fuel',False,True)
            elif 'flashing.fold' in n:wrap(o,'hazard',False,True)
            elif any(k in n for k in ['.sill','threshold','flashing.bed']):wrap(o,'steel',False,True)
            elif '.rub' in n or 'seal' in n:wrap(o,'rubber')
        elif f=='interior':
            if 'tunnel wall' in n:wrap(o,'wall',False,True)
            elif 'back wall' in n:wrap(o,'wall',False,True)
            elif 'runner cap' in n:wrap(o,'yellow',False,True)
            elif 'runner' in n:wrap(o,'fuel',False,True)
            elif 'truss' in n or 'steel band' in n or 'corner strap' in n:wrap(o,'steel')
            elif 'cargo' in n:wrap(o,'wood',False,True)
            elif 'ceiling' in n:wrap(o,'pale')
        elif f=='barriers' and n.startswith('pier guard'):wrap(o,'steel',False,True)
        elif f=='lights':
            if 'spine' in n or 'cage' in n:wrap(o,'steel')
        elif f=='roof':
            if 'cooler' in n or 'monitor' in n:wrap(o,'zinc')
            elif 'extraction' in n:wrap(o,'zinc',True,True)
            elif 'fold' in n or 'coping' in n:wrap(o,'zinc')
            elif 'warehouse lid' in n:wrap(o,'deck')
            elif 'upper casing' in n or 'eave' in n or 'shield' in n:wrap(o,'steel')
        elif f=='services':
            if 'downspout' in n or 'steel conduit' in n or 'scupper' in n:wrap(o,'zinc',True,True)
            if 'collar' in n or 'boot' in n or 'hopper' in n or 'stanchion' in n or 'carrier' in n:wrap(o,'steel')
            if 'pole' in n:wrap(o,'oxide',True,True)
        elif f=='vents':
            if 'vent' in n:wrap(o,'zinc',False,True)
            if 'surround' in n:wrap(o,'fuel')
        elif f=='context':
            if 'utility locker' in n or 'strake' in n:wrap(o,'fuel')
            if 'adjoining' in n or 'ribs' in n or 'rolling' in n:wrap(o,'zinc')
            if 'tie' in n or 'distant' in n:wrap(o,'steel')
        elif f=='signs' and 'height placard' in n:wrap(o,'yellow',False,True)
        elif f=='structure' and 'footing' in n:wrap(o,'deck')
finish_parts()
group('barriers')
remove(('Safety post','Reflector','Base flange','Post cap'))
for j,x in enumerate(STRIPE):
    y=-328
    block('Bedding pad',x,y,-17,245,240,12,black,4)
    block('Anchor shoe',x,y,-2,228,224,22,'steel',5,True)
    disk('Weld toe',x,y,16,88,15,rust,'Z',48,2)
    disk('Weld cap',x,y,24,83,18,dark,'Z',48,3)
    for i in [-83,83]:
        for z in [-82,82]:bolt(x+i,y+z,9,10.4,'Z')
    # A formed tube with lip rolls, a slight impact flat and a separate cap
    levels=[(24,66),(27,69),(82,69),(86,68),(96,68),(100,69),(136,69),(140,68),(203,68),(207,69),(247,69),(277,69),(308,69),(357,69),(372,68),(441,68),(448,69),(515,69),(555,69),(589,69),(620,69),(652,69),(702,69),(735,69),(762,69),(769,70),(777,70)]
    verts=[];faces=[];coords=[];segment=64
    for k,(z,r) in enumerate(levels):
        for i in range(segment):
            ang=2*math.pi*i/segment;hit=((ang-(3.9+j*.49)+math.pi)%(2*math.pi)-math.pi)
            dent=[2.7,9.4,4.3,5.2][j]*math.exp(-(hit/.39)**2-((z-548-14*j)/44)**2)
            rr=r-dent+.24*math.cos(7*ang+j)
            verts.append((x+rr*math.cos(ang),y+rr*math.sin(ang),z))
            if k:
                a=(k-1)*segment+i;b=(k-1)*segment+(i+1)%segment
                faces.append([a,b,b+segment,a+segment])
                coords.extend(uv('post'+str(j),ii/segment,1-zz/785) for ii,zz in [(i,levels[k-1][0]),(i+1,levels[k-1][0]),(i+1,z),(i,z)])
    body=mesh(setd,'Impact tube',(0,0,0),verts,faces,stock);body.data.uv_layers.new(name='Wrapped paint').data.foreach_set('uv',np.array(coords,'f').ravel());body.data.polygons.foreach_set('use_smooth',np.ones(len(faces),'?'));body.data.update()
    body['sheet_mapping']='post'+str(j)
    for z in (172,405):
        disk('Black band',x,y,z,69.2,58,tape,'Z',64,.76)
        for dz in (-25,25):disk('Retroreflector',x,y,z+dz,69.7,2.65,metal,'Z',64,.32)
        block('Band joint',x,y-69.2,z,7,1.6,48,dark,.3)
    disk('Seal ring',x,y,775,71,12,black,'Z',64,.8)
    disk('Pressed end cap',x,y,787,73.6,19,'steel','Z',64,3)
    disk('Crown plate',x,y,797,62,5,'zinc','Z',56,1.9)
    for sx in (-1,1):
        bolt(x+sx*49,y-51,68,4)
    block('Inspection tag',x,y-68.6,689,55,3,41,black,1.8)
    caption('%02d'%(j+1),x,y-70.8,690,29,white)
    for z in (662,721):disk('Rolled band',x,y,z,70,5.5,metal,'Z',48,1)
# Original protected bay opening and ceiling lights remain at their authored heights
remove(('freight.Label','service.Label'))
for label,c,w,h in [('freight',6000,2000,2400),('service',10200,1200,2200)]:
    group('interior')
    for sg in (-1,1):
        x=c+sg*(w/2+105)
        for section in range(5):
            y=885+1130*section
            for band,zc,ht,mat in [(0,662,1300,'fuel'),(1,1481,272,'yellow'),(2,2440,1600,'pale')]:
                block('Enamel cladding',x-6*sg,y,zc,10,1122,ht,mat,2,True)
            for z in [95,1256,1645,2497]:
                block('Folded return',x-15*sg,y,z,23,1125,23,'steel',2)
            for j in range(6):
                block('Standing lap',x-12*sg,y-466+j*186,2261,13,15,1174,'zinc',2)
            block('Cover channel',x-13*sg,y+560,1474,22,36,2850,'steel',2)
            for z in (145,943,1785,2560):disk('Flush head',x-sg*25,y+560,z,6,6,nickel,'X',8)
        for y in (602,2150,3730,5140):
            px=c+sg*(w/2+94)
            for dz in (52,573):
                block('Guard strap',px,y,dz,202,201,27,'steel',2.4)
            block('Base fold',px,y,15,211,208,28,'steel',2)
            block('Impact face',px,y-101,357,143,10,324,'hazard',3,True)
            for z in (108,625):
                for u in [-63,63]:bolt(px+u,y-98,z,6)
            for z in [759,1490,2205]:
                block('Upright band',px,y,z,190,189,25,'zinc',1.5)
                bolt(px,y-95,z,5)
            for offset in (0,81):
                disk('Overhead feed',px-sg*(124+offset),3128,2618,22,5638,'oxide' if offset==0 else 'zinc','Y',16) if y==602 else None
                disk('Overhead clamp',px-sg*(124+offset),y,2618,29,41,metal,'Y')
                block('Suspension',px-sg*(124+offset),y,2692,22,18,116,dark)
        block('Rub rail',x-48*sg,3090,320,58,5470,117,'steel',6)
    start_objects=set(setd.objects)
    for row in (0,1):
        dx=c+(.28 if row==0 else .09)*w;dy=3320+row*1050
        for j,zc in enumerate([362,1086] if row==0 else [362]):
            front=dy-434
            for n in range(6):
                block('Board',dx,front+5,zc-242+n*96,754,11,93,'wood',1.3)
                for sg in (-1,1):
                    block('End board',dx+sg*420,dy,zc-242+n*96,10,797,93,'wood',1.2)
            for sg in (-1,1):
                block('Crimped angle',dx+sg*375,front,zc,68,13,706,'steel',2)
                for z in [-301,-174,0,174,301]:
                    bolt(dx+sg*375,front-7,zc+z,6.3)
                block('Corner shoe',dx+sg*351,front-7,zc-317,134,10,78,'zinc',2)
            for z in (-309,308):
                block('Pressed band',dx,front-3,zc+z,792,14,62,'fuel',1.5)
            block('Packing slip',dx+133,front-7,zc+100,327,4,79,'crateB' if label=='service' else 'crate',1,True)
            block('ID backing',dx-150,front-10,zc-18,186,6,131,'steel',2)
            caption('F%02d'%(j+3+row*2),dx-150,front-14,zc-18,89,white)
            for sg in (-1,1):block('Strap tie',dx+sg*306,front-10,zc,19,8,703,'zinc',2)
    # Fit the smaller service crates to their bay. Keep the two routes clear of the runner faces.
    for ob in list(set(setd.objects)-start_objects)+[t for t in s.objects if t.name.startswith(tuple(label+'.'+k for k in ('Cargo','Steel band','Corner strap')))]:
        y=ob.location.y*1000
        pivot=c+w*(.28 if y<3880 else .09)
        factor=.44 if label=='service' else 1
        dx=321 if label=='service' else 520
        base=0 if not ob.parent else (8400 if label=='service' else 3600)
        ob.location.x=(c+dx+(ob.location.x*1000+base-pivot)*factor-base)*.001
        ob.scale.x*=factor
    # Two paths on the deck leave the contact with the sill visible
    for side in (-1,1):
        for j in range(9):block('Limit dash',c+side*(w/2-125),538+j*636,.29,50,450,.52,'yellow',.08)
    for y in (602,2150,3730,5140):
        for sg in (-1,1):block('Guard return',c+sg*w*.29,y,2719,36,165,63,'steel',2)
    group('lights')
    z=h+470
    for side in (-1,1):
        block('End casting',c+side*564,-112,z,52,89,103,'steel',7)
        bolt(c+side*564,-157,z,7)
        block('Lamp cleat',c+side*369,-58,z+81,58,117,45,'zinc',2)
        bolt(c+side*369,-117,z+81,5)
    block('Eyebrow',c,-111,z+64,1210,149,11,'zinc',1.5)
    for dz in [-39,39]:rod('Guard rail',(c-565,-151,z+dz),(c+565,-151,z+dz),5.3,metal)
    for i in range(11):
        u=c-500+i*100
        rod('Lens hoop',(u,-152,z-41),(u,-152,z+41),3.2,dark)
        for sign in [-1,1]:rod('Hoop return',(u,-152,z+sign*41),(u,-88,z+sign*41),3,dark)
    x=c+652
    disk('Terminal',x,-82,z,18,145,'zinc','X')
    block('Junction housing',x+92,-59,z,104,109,133,'steel',5)
    for sx in (-27,27):bolt(x+92+sx,-114,z,4)
    disk('Service conduit',x+92,-49,(z+3380)/2,11,3380-z-73,'zinc','Z')
    group('lining')
    for side in [-1,1]:
        x=c+side*(w/2+53)
        block('Rain saddle',x,-89,h+122,48,85,28,'steel',2)
        bolt(x,-132,h+122,5.3)
        for zz in (h+54,h+121):bolt(x,-14,zz,5)
        for z in [425,1060,1750]:
            block('Joint keeper',x+side*27,-15,z,14,8,69,'steel',1)
            for dz in (-22,22):bolt(x+side*27,-20,z+dz,3.2)
group('services')
for i,x in enumerate((338,7440,11460)):
    for z in [186,716,1755,2510,3270]:
        for dh in [-26,26]:disk('Folded ferrule',x,-83,z+dh,52.7,5,nickel,'Z',40)
        block('Clamping ear',x,-131,z,34,17,44,'steel',2)
        bolt(x,-140,z,5)
    # Cast shoe with an angled spout and raised bell. Existing column remains supported.
    block('Gully block',x,-85,4,144,149,46,'deck',6)
    rod('Outfall shoe',(x,-95,118),(x,-214,54),46,'steel')
    rod('Outlet rim',(x,-209,57),(x,-232,45),54,'steel')
    rod('Bore shadow',(x,-231,45),(x,-234,43),39,shadow)
    disk('Collar foot',x,-83,263,57,19,metal,'Z')
    for z in [323,995,2077,3135]:disk('Joint band',x,-83,z,46,15,'zinc','Z',32)
    block('Hopper lip',x,-112,3454,230,252,21,'zinc',3)
    block('Hopper socket',x,-185,3368,125,94,82,'steel',4)
    bolt(x,-232,3368,6.5)
    for side in [-1,1]:bolt(x+side*73,-228,3419,5)
for x in [-4230,14640]:
    for j in range(3):
        z=5340+j*344;y=1630+223*j
        for off in (-170,170):bolt(x+72,1860+off,z,10,'X')
        for off in (-380,380):rod('Cross arm brace',(x,1860,z-254),(x,1860+off,z-43),18,'zinc')
        disk('Carrier pin',x,y,z+73,17,148,metal,'Z')
        for h in (68,101,134):disk('Insulator',x,y,z+h,51,23,white,'Z',24,4)
        rod('Tie loop',(x-82,y,z+19),(x,y,z+140),8,dark)
    disk('Pole shoe',x,1860,325,109,679,'steel','Z')
    for t in [49,575,659,1870,2690]:disk('Pole band',x,1860,t,114 if t<700 else 89,41,metal,'Z')
# The side screens are assembled around the existing sloped blades.
group('vents')
for side in (-1,1):
    u=12000 if side==1 else 0;y=1740 if side==1 else 1750
    for delta in (-541,541):
        block('Louver end',u+side*113,y+delta,1900,154,41,897,'steel',2)
        for h in [1496,1885,2300]:
            disk('Frame nut',u+side*193,y+delta,h,9,9,metal,'X',6)
    for h in [1460,2340]:block('Drip rail',u+side*119,y,h,185,1120,27,'zinc',2)
    for j in range(10):
        z=1533+j*82
        block('Blade return',u+side*158,y,z-24,12,1020,14,'steel',1.1)
        for a in (-310,310):block('Blade lug',u+side*139,y+a,z-16,21,16,31,metal,1.6)
    for a in [-470,-219,219,470]:
        disk('Screen rod',u+side*180,y+a,1900,5,872,metal,'Z')
    block('Rain eyebrow',u+side*129,y,2374,227,1194,22,'fuel',3).rotation_euler.y=.13*side
    block('Side boot',u+side*83,480 if side==1 else 1020,2,159,152,45,'deck',3)
group('signs')
for sg in (-1,1):
    for h in (2973,3209):bolt(10200+sg*568,-120,h,7)
    block('Service edge',10200+sg*594,-121,3091,6,4,231,black,.72)
    block('Sign rule',10200,-121,3091+sg*116,1194,4,5,black,.7)
    for k in range(3):
        block('Enamel chevron',10200+sg*(426+k*53),-121,3091,25,5,114,black,1).rotation_euler.y=.3
for x in [6000,10200]:
    h=2400 if x==6000 else 2200
    block('Track ID',x,-15,h+69,278,6,30,'panel',1,True)
group('roof')
for x in [1404,8764]:
    for y in (3015,3885):
        block('Machine sleeper',x,y,4643,1710,142,169,'steel',5)
    for d in [-722,0,722]:
        block('Cabinet corner',x+d,2828,4949,42,64,574,'steel',1.6)
        for t in (4747,5150):bolt(x+d,2794,t,7)
    for j in range(7):
        block('Intake fin',x,2808,4790+47*j,1354,69,8,'zinc',.9).rotation_euler.x=.18
    for off in [-362,362]:
        disk('Fan surround',x+off,3460,5272,304,43,'steel','Z',44)
        disk('Fan grill shadow',x+off,3460,5296,265,11,black,'Z',44)
        for d in range(-6,7):
            half=math.sqrt(268**2-(d*40)**2)
            rod('Fan guard',(x+off-half,3460+d*40,5306),(x+off+half,3460+d*40,5306),5,nickel)
        disk('Fan crown',x+off,3460,5311,61,18,'zinc','Z',28)
for i in range(3):
    x=9081+374*i;z=5257+i*76.5
    for h in [4741,4890,z-117]:disk('Flue joint',x,1980,h,111,29,'steel','Z',36,2)
    block('Roof boot',x,1980,4675,334,355,103,'steel',5)
    for a in [-119,119]:
        block('Hood lug',x+a,1980,z-67,14,27,91,metal,1.8)
        for b in [-119,119]:bolt(x+a,1980+b,4726,8,'Z')
    disk('Rain skirt',x,1980,z-34,159,13,'zinc','Z',44)
    disk('Top rim',x,1980,z+32,148,11,metal,'Z',44)
    for h in [-194,-185,-176]:disk('Insulated wrap',x,1980,z+h,103,3,metal,'Z',32)
# Raised folded roof deck. Older monitor and fan mounts remain in place.
for x in range(300,11900,524):
    block('Standing seam',x,3894,3592,22,4880,30,'zinc',3)
    block('Shallow seam',x,762,3573,17,964,20,'zinc',1.6)
    block('Skirting shoe',x,372,3557,89,195,18,'steel',1)
for i in range(10):
    x=600+1200*i
    block('Apron sheet',x,744,3556,1195,1030,15,'zinc',1)
    block('Parapet channel',x,114,3514,1193,225,18,'steel',1)
    block('Flash nose',x,-39,3513,1193,91,44,'zinc',2)
    for a in [-431,433]:bolt(x+a,-85,3513,6)
    block('Counterflashing',x+594,-42,3482,32,99,108,'steel',2)
    bolt(x+594,-93,3473,5)
group('context')
remove(('Strake',))
for i,x in enumerate((-3540,-2100,-889,12990,14920)):
    block('Hat',x,1110,1490,1122,1181,57,'zinc',6)
    block('Cabinet pad',x,1110,-6,1130,1234,18,'deck',3)
    block('Sealed shadow',x,536,738,971,29,1202,black,2)
    for sg in (-1,1):
        xx=x+sg*239
        block('Cabinet door',xx,502,738,468,58,1189,'fuel' if i%2==0 else 'zinc',5,True)
        for j in range(6):
            z=278+j*38
            block('Louver opening',xx,472,z,354,5,24,black,1.5)
            block('Folded louver',xx,458,z+9,357,38,9,'steel',1.4).rotation_euler.x=.29
        for z in [276,706,1207]:
            disk('Knuckle',x+sg*471,468,z,13,100,metal,'Z',16)
            for dz in (-21,21):disk('Barrel joint',x+sg*471,468,z+dz,15,6,black,'Z')
        for z in [513,1065,1208]:
            for u in [-176,175]:bolt(xx+u,473,z,4)
    block('Lock back',x+71,466,786,73,16,142,'steel',3)
    disk('Latch cam',x+71,444,801,20,29,metal)
    block('Latch arm',x+71,419,766,17,24,85,black,5)
    block('Decal',x-234,471,1096,342,5,63,'locker' if i%2==0 else 'panel',1,True)
    block('Voltage notice',x-207,470,836,201,4,114,'yellow',1.4)
    caption('HV',x-207,466,837,96,black)
    for z in [65,1369]:block('Edge rail',x,505,z,1065,53,22,'steel',2)
for x in (-6750,-3040,15050,18490):
    for sg in [-1,1]:
        block('Door guide',x+sg*1301,3193,1502,88,169,3070,'steel',4)
        for z in [367,1567,2790]:bolt(x+sg*1301,3107,z,11)
    block('Barrel housing',x,3156,3084,2863,305,261,'zinc',5)
    block('High lintel',x,3010,3015,2797,75,63,'hazard',2,True)
    block('Location sign',x,3215,2214,810,36,371,'fuel',4)
    caption('B '+str(int(abs(x)//1000)).zfill(2),x,3187,2214,238,white)
# Additional detail in the room remains independent of the fixed frame and glass.
group('room')
for o in list(s.objects):
    if not o.users_collection[0].name.startswith('Study / 05'):continue
    if o.name.startswith(('Counter','Shelf','Wall battens')):wrap(o,'wood')
    if o.name.startswith('Inbox'):wrap(o,'fuel')
    if o.name.startswith('Ticket'):
        x,y,z=o.location*1000
        for j in range(4):block('Office ruled slip',x,y-3,z+43-j*21,104-j*11,1,4,dark,0)
        disk('Map pin',x,y-5,z+89,6,5,rust)
    if o.name.startswith('Console') and 'foot' not in o.name:
        block('Monitor glass',2240,838,1483,476,8,301,'fuel',3)
        for j in range(8):block('Status line',2112,832,1583-j*18,124+9*j,1,5,white,0)
# Small foundation flashing closes the front wall datum. Doorway clearances remain fixed.
group('structure')
for a,b in [(4,4858),(7145,9458),(10945,11996)]:
    block('Damp course',(a+b)/2,-9,-7,b-a,28,22,'steel',1.6)
create();s.camera=s.objects['View / yard'];s.render.filepath='//Freight-Repaired-'
if 'save' in args:
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'Freight-Repaired-A.blend'),compress=True)
render([a for a in args if a!='save'])
