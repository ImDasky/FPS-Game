"""Clip a v7 film footprint against the rendered slab triangulation, in mm."""
import numpy as np
from terrain import BASINS, basin

def clip(poly, axis):
    """Positive half space, preserving linearly interpolated depth and mask."""
    out=[]
    for a,b in zip(poly[-1:]+poly[:-1],poly):
        if (a[axis]>0)!=(b[axis]>0):
            p=a+(b-a)*(a[axis]/(a[axis]-b[axis]))
            p[axis]=0
            out.append(p)
        if b[axis]>0:
            out.append(b)
    return out

def area(points):
    x,y=points[:,:,:2].transpose(2,0,1)
    return ((x[:,1]-x[:,0])*(y[:,2]-y[:,0])-(x[:,2]-x[:,0])*(y[:,1]-y[:,0]))*.5

def carve(tris,level,mask):
    """Input triangles are CCW in XY. Output a welded, coplanar skin."""
    pts=[]; indices={}; faces=[]; source=[]
    v=np.concatenate((tris[:,:,:2], level-tris[:,:,2:], mask[:,:,None]),axis=2)
    for tid,tri in enumerate(v):
        poly=list(tri)
        for axis in (2,3):
            poly=clip(poly,axis)
            if len(poly)<3: break
        else:
            ids=[]
            for p in poly:
                key=tuple(np.round(p[:2],6))
                if key not in indices:
                    indices[key]=len(pts)
                    pts.append((p[0],p[1],level,max(p[2],0)))
                ids.append(indices[key])
            for j in range(1,len(ids)-1):
                faces.append((ids[0],ids[j],ids[j+1]))
                source.append(tid)
    pts=np.array(pts,dtype=float).reshape(-1,4)
    faces=np.array(faces,dtype=int).reshape(-1,3)
    good=area(pts[faces])>1e-6
    return pts,faces[good],np.array(source,dtype=int)[good]

def coordinates(o):
    a=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3).astype(float)*1000

def footprint(o):
    """Grid points at integer mm in both axes. Avoid assumptions about vertex order."""
    verts=coordinates(o)
    xy=np.rint(verts[:,:2]).astype(int)
    if np.max(abs(verts[:,:2]-xy))>.002 or not np.allclose(np.array(o.matrix_world),np.eye(4)):
        raise ValueError('Expected untransformed DOT grid: '+o.name)
    return verts,xy

def trim(slab,old):
    verts,xy=footprint(slab)
    film,grid=footprint(old)
    level=round(float(film[0,2]),2)
    assert np.max(abs(film[:,2]-level))<.001
    b,=[b for b in BASINS if b[-1]==level]
    cells={tuple(grid[list(p.vertices)].min(0)) for p in old.data.polygons}
    # Fetch the very same diagonal Blender chose for each non-planar quad.
    md=slab.data
    md.calc_loop_triangles()
    ids=np.empty((len(md.loop_triangles),3),'i')
    md.loop_triangles.foreach_get('vertices',ids.ravel())
    match=np.array([tuple(v) in cells for v in xy[ids].min(1)])
    tris=verts[ids[match]]
    if len(tris)!=2*len(cells): raise ValueError('Film footprint mismatch')
    mask=1.3-basin(tris[:,:,0],-tris[:,:,1],b)
    pts,faces,src=carve(tris,level,mask)
    covered=area(pts[faces])
    assert np.all(covered>0)
    # Independent plane check of all generated vertices against parent triangles.
    normals=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    offset=pts[faces,:3]-tris[src,0,None,:]
    depth=(offset*normals[src,None,:]).sum(2)/normals[src,2,None]
    assert np.max(abs(depth-pts[faces,3]))<1e-6
    dry=area(tris).sum()-covered.sum()
    assert dry>=-1e-5
    row=dict(panel=slab.name,original=old.name,level_mm=level,old_quads=len(cells),
             old_mm2=float(area(tris).sum()),new_mm2=float(covered.sum()),
             triangles=len(faces),deepest_mm=float(depth.max()),
             plane_error_mm=float(max(0,-depth.min())),cut_vertices=int((pts[:,3]<1e-7).sum()))
    return pts,faces,row

def material(bpy):
    m=bpy.data.materials.new('Rain / shallow water')
    m.use_nodes=True
    g=m.node_tree.nodes; link=m.node_tree.links.new
    b=g.get('Principled BSDF')
    b.inputs['IOR'].default_value=1.333
    b.inputs['Transmission Weight'].default_value=1
    b.inputs['Roughness'].default_value=.038
    attr=g.new('ShaderNodeAttribute');attr.attribute_name='depth_mm';attr.location=(-830,360)
    ramp=g.new('ShaderNodeMapRange');ramp.location=(-575,360)
    ramp.inputs[2].default_value=10
    ramp.inputs[3].default_value=0
    ramp.inputs[4].default_value=.68
    link(attr.outputs['Fac'],ramp.inputs[0])
    color=g.new('ShaderNodeMixRGB');color.location=(-265,360)
    color.inputs[1].default_value=(.99,.995,1,1)
    color.inputs[2].default_value=(.43,.56,.58,1)
    link(ramp.outputs[0],color.inputs[0]);link(color.outputs[0],b.inputs[0])
    co=g.new('ShaderNodeTexCoord');co.location=(-860,-70)
    noise=g.new('ShaderNodeTexNoise');noise.location=(-570,-70)
    noise.inputs['Scale'].default_value=31
    noise.inputs['Detail'].default_value=3.4
    link(co.outputs['Object'],noise.inputs[0])
    bump=g.new('ShaderNodeBump');bump.location=(-260,-80)
    bump.inputs['Distance'].default_value=.00034
    bump.inputs['Strength'].default_value=.36
    link(noise.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],b.inputs['Normal'])
    return m

def upgrade(bpy):
    s=bpy.context.scene
    old=[o for o in s.objects if o.name.startswith('Basin film')]
    assert len(old)==19 and sum(len(o.data.polygons) for o in old)==22528
    mat=material(bpy)
    rows=[];new=[]
    group=bpy.data.collections.new('DOT / Water contact')
    s.collection.children.link(group)
    for o in old:
        x,y,_=coordinates(o).mean(0)
        panel=s.objects[f'Paving {int(x//1200)} {int(-y//1100)}']
        pts,faces,row=trim(panel,o)
        md=bpy.data.meshes.new('Film / '+panel.name)
        md.from_pydata((pts[:,:3]*.001).tolist(),[],faces.tolist())
        md.update()
        if md.validate(): raise ValueError('Invalid mesh: '+o.name)
        md.materials.append(mat)
        md.attributes.new('depth_mm','FLOAT','POINT').data.foreach_set('value',pts[:,3].astype('f'))
        ob=bpy.data.objects.new('Contact / '+o.name,md)
        group.objects.link(ob)
        ob['replaces']=o.name;ob['surface']=panel.name
        o.hide_render=o.hide_viewport=True
        rows.append(row);new.append(ob)
    return old,new,rows

def join_wet_edges(bpy,films):
    """Close 4 mm joints only over overlapping wet intervals at identical levels."""
    from collections import defaultdict
    segments=defaultdict(lambda:[[],[]])
    corners=defaultdict(set)
    for ob in films:
        pts=coordinates(ob)
        z=round(pts[0,2],2)
        for a,b in (e.vertices for e in ob.data.edges):
            p,q=pts[a],pts[b]
            for axis,step in enumerate((1200,1100)):
                line=round(p[axis]/step)*step
                delta=p[axis]-line
                if abs(abs(delta)-2)>.0008 or abs(q[axis]-p[axis])>.00001:continue
                lo,hi=sorted([p[1-axis],q[1-axis]])
                segments[(z,axis,line)][int(delta>0)].append((lo,hi))
        for x,y,_ in pts:
            cx=round(x/1200)*1200;cy=round(y/1100)*1100
            if abs(abs(x-cx)-2)<.0008 and abs(abs(y-cy)-2)<.0008:
                corners[z,cx,cy].add((x>cx,y>cy))
    points=[];faces=[];coverage=0
    def patch(x0,y0,x1,y1,z):
        nonlocal coverage
        n=len(points)
        points.extend([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)])
        faces.append((n,n+1,n+2,n+3))
        coverage+=(x1-x0)*(y1-y0)
    for (z,axis,line),(left,right) in segments.items():
        for a,b in left:
            for c,d in right:
                lo=max(a,c);hi=min(b,d)
                if hi-lo<.001: continue
                if axis==0:patch(line-2,lo,line+2,hi,z)
                else:patch(lo,line-2,hi,line+2,z)
    count=0
    for (z,x,y),sides in corners.items():
        if len(sides)==4:
            patch(x-2,y-2,x+2,y+2,z)
            count+=1
    md=bpy.data.meshes.new('Wet joints')
    md.from_pydata((np.array(points)*.001).tolist(),[],faces)
    md.update()
    md.attributes.new('depth_mm','FLOAT','POINT').data.foreach_set('value',np.full(len(points),12,'f'))
    md.materials.append(films[0].data.materials[0])
    ob=bpy.data.objects.new('Contact / submerged joints',md)
    films[0].users_collection[0].objects.link(ob)
    return ob,dict(joint_patches=len(faces),crossings=count,area_mm2=coverage)
