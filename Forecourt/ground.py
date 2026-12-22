"""Isolated DOT v7 ground build. Run only in a new Blender session."""
import bpy, sys, random, math, json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from terrain import *
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
rng=random.Random(246)
(P/'records').mkdir(exist_ok=True)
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
from contact import upgrade
old,new,rows=upgrade(bpy)
(P/'records/contact.json').write_text(json.dumps(rows,indent=2))
print('Areas',sum(r['old_mm2'] for r in rows),sum(r['new_mm2'] for r in rows))
from contact import join_wet_edges
seam,stats=join_wet_edges(bpy,new)
new.append(seam)
exec((P/'detail.py').read_text())
grit=chips()
stats['minerals']=grit['count']
new.append(grit)
(P/'records/joints.json').write_text(json.dumps(stats,indent=2))
exec((P/'studio.py').read_text())
