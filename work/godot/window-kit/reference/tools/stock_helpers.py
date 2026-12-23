"""One authored Relay 05 zinc lower window sill, no source file saves."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
STOCK="4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e"
LFS="743011fcb08f5f1fdfa29b46cb4f8208c77b4e48cd01fdf02faa5f79de92e526"
BASE="be942a2dde57232413cd92770fc3d3f1032d11c0"
FAC="05 Facade • Tie-hole concrete"
TARGET="05 / Tie-hole concrete.006"
FRAME="05 / Tie-hole concrete.004"
STYLE="Forge / Pickled zinc"
ORIGINAL_LO=(2635,-297.5,1430.5);ORIGINAL_HI=(4435,-250.5,1469.5)
# Exterior is negative Y; physical units mm. Authored folded shape, not a manufacturer dimension.
PROFILE=((-253.5,1469.5),(-257.5,1469.5),(-294.8,1463.0),(-297.5,1460.7),
         (-297.5,1433.0),(-294.9,1430.5),(-291.9,1430.5),(-291.9,1448.5),
         (-287.4,1455.1),(-266.0,1459.5),(-260.5,1459.5),(-260.5,1437.5),(-253.5,1437.5))
# Only hidden rear flange points retreat to clear the 3.5-mm-prouder existing post faces.
FITS=((2635,0),(2689,0),(2690,-3.6),(2790,-3.6),(2791,0),
      (4279,0),(4280,-3.6),(4380,-3.6),(4381,0),(4435,0))
HIDDEN=(0,1,12)
FLAT=((-295.75,1469.5),(-297.5,1469.5),(-297.5,1430.5),(-295.75,1430.5))

def digest(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def bounds(verts):
    pp=[tuple(float(c) for c in v) for v in verts]
    return [[min(v[i] for v in pp) for i in range(3)],[max(v[i] for v in pp) for i in range(3)]]
def fmt_m(v):return [round(x,8) for x in v]
def box_mm(verts):return [[round(1000*x,4) for x in v] for v in bounds(verts)]
def matching_box(test,want):
    return all(abs(test[i][a]-want[i][a])<.003 for i in range(2) for a in range(3))

def connected(mesh):
    byv=[[] for _ in mesh.vertices]
    for e in mesh.edges:
        a,b=e.vertices;byv[a].append(b);byv[b].append(a)
    todo=set(range(len(mesh.vertices)))
    while todo:
        a=min(todo); todo.remove(a);seen={a};q=[a]
        while q:
            for u in byv[q.pop()]:
                if u in todo:
                    todo.remove(u);q.append(u);seen.add(u)
        yield seen

def trim_one(source,chosen):
    reduced=source.copy();bm=bmesh.new()
    bm.from_mesh(reduced);bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in sorted(chosen)],context="VERTS")
    bm.to_mesh(reduced);bm.free();reduced.update()
    return reduced

def profile_mesh(name,outline,mats,fit):
    n=len(outline)
    vs=[(x*.001,(y+(offs if j in HIDDEN else 0))*.001,z*.001)
        for x,offs in fit for j,(y,z) in enumerate(outline)]
    faces=[tuple(reversed(range(n))),tuple(range(n*(len(fit)-1),n*len(fit)))]
    for row in range(len(fit)-1):
        for j in range(n):
            edges=(row*n+j,row*n+(j+1)%n)
            faces.append((edges[0],edges[1],edges[1]+n,edges[0]+n))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],faces);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    assert all(e.is_manifold for e in bm.edges)
    vol=bm.calc_volume(signed=True)
    assert vol>0
    bm.to_mesh(mesh);bm.free();mesh.update()
    for mat in mats:mesh.materials.append(mat)
    return mesh,vol

def canonical(poly):
    v=[tuple(round(x*1e6) for x in p) for p in poly]
    return min(tuple(v[i:]+v[:i]) for i in range(len(v)))
def sig(vals):
    count=sum(vals.values())
    sha=hashlib.sha256(repr(sorted(vals.items())).encode()).hexdigest()
    return [count,sha]

def evaluated_members(target, origin, dep, chosen):
    names={}
    for part in target.objects:
        if part.name not in chosen: continue
        obj=part.evaluated_get(dep)
        assert part.type in {"FONT","MESH"}
        m=obj.to_mesh(preserve_all_data_layers=False,depsgraph=dep)
        assert m is not None
        tr=origin.matrix_world@obj.matrix_world
        faces=[canonical([tr@m.vertices[i].co for i in f.vertices]) for f in m.polygons]
        names[part.name]=Counter(faces)
        obj.to_mesh_clear()
    return names
def within(p,lo,hi):return all(int(round(lo[i]*1000))-2<=p[i]<=int(round(hi[i]*1000))+2 for i in range(3))

def triangle_tree(mesh):
    mesh.calc_loop_triangles()
    return BVHTree.FromPolygons([v.co.copy() for v in mesh.vertices],
                                 [t.vertices[:] for t in mesh.loop_triangles],all_triangles=True)
def section_hits(bvh,x,z,far=-.23):
    p=Vector((x,-.33,z));d=Vector((0,1,0));a=[]
    for _ in range(16):
        q,_,_,_=bvh.ray_cast(p,d,far-p.y)
        if q is None:break
        a.append(round(q.y*1000,4))
        p=q+d*.000002
        if p.y>=far:break
    return a

def camera(scene,name,xyz,target,lens):
    ca=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,ca)
    scene.collection.objects.link(ob);ob.location=xyz
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
    ca.lens=lens;ca.sensor_width=36;ca.clip_start=.018;ca.clip_end=42
    return ob
def setup_render(scene,w=640,h=416,n=12):
    scene.render.engine="CYCLES"
    c=scene.cycles;c.device="CPU";c.samples=n;c.use_denoising=False;c.use_adaptive_sampling=False;c.seed=44
    c.max_bounces=2;c.use_animated_seed=False
    r=scene.render
    r.threads_mode="FIXED";r.threads=2;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
    r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8"
    r.dither_intensity=0
    scene.view_settings.view_transform="AgX";scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=0;scene.view_settings.gamma=1

