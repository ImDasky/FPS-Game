import bpy, bmesh
from collections import Counter
from stock_helpers import canonical

def bbox_test(pts,lo,hi):
    return all(lo[a]-0.003<=1000*p[a]<=hi[a]+.003 for p in pts for a in range(3))
def prepare_mesh(name,verts,faces,mat=None):
    m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
    if mat is not None:m.materials.append(mat)
    return m
def correct_normals(m):
    bm=bmesh.new();bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    assert all(e.is_manifold for e in bm.edges)
    vol=bm.calc_volume(signed=True);assert vol>0
    bm.to_mesh(m);bm.free();m.update()
    return vol
def box(name,lo,hi):
    # Vertices in mm, transform to metres; nominal part stays in the old zone.
    v=[tuple(t*.001 for t in (x,y,z)) for z in [lo[2],hi[2]] for x,y in [
        (lo[0],lo[1]),(hi[0],lo[1]),(hi[0],hi[1]),(lo[0],hi[1])]]
    f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    m=prepare_mesh(name,v,f);correct_normals(m);return m
def subset(name,src,idx,mat=None):
    chosen=[src.polygons[i] for i in idx]
    v=sorted({j for p in chosen for j in p.vertices})
    rev={j:k for k,j in enumerate(v)}
    m=prepare_mesh(name,[tuple(src.vertices[k].co) for k in v],
                   [tuple(rev[j] for j in p.vertices) for p in chosen],mat)
    for p,q in zip(chosen,m.polygons):q.use_smooth=p.use_smooth
    m.normals_split_custom_set([src.corner_normals[j].vector for p in chosen for j in p.loop_indices])
    return m

def union_visual(name,parts,mat):
    v=[];fs=[];norms=[];smooth=[]
    for m in parts:
        o=len(v);v.extend([tuple(x.co) for x in m.vertices])
        fs.extend(tuple(o+j for j in f.vertices) for f in m.polygons)
        norms.extend([x.vector for x in m.corner_normals]);smooth.extend([p.use_smooth for p in m.polygons])
    mesh=prepare_mesh(name,v,fs,mat)
    for i,p in enumerate(mesh.polygons):p.use_smooth=smooth[i]
    mesh.normals_split_custom_set(norms)
    return mesh
def polys(m):
    return Counter(canonical([m.vertices[j].co for j in f.vertices]) for f in m.polygons)

