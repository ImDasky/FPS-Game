"""One physical chip in an existing cast panel, not an applied overlay.
Units for the profile below: millimetres in the untouched 05 facade frame.
Safe to import: no scene edits occur unless install() is called explicitly."""
from __future__ import annotations
import math
import bpy, bmesh
from mathutils import Vector
BASE_COMMIT='be942a2dde57232413cd92770fc3d3f1032d11c0'
MOD='TEST / Local arris cut'
CUT='FORM / 05-PJ-01 cutter'
SURF_X=2737.0; FRONT_Y=-111.5
# Vertical stations through one torn lip. Width on front face, return depth.
PROFILE=((1108,1.5,.9),(1116,6.8,2.4),(1123,12.5,4.8),
 (1129,11.2,6.1),(1137,17.8,7.3),(1145,19.1,10.4),
 (1151,26.7,11.3),(1158,25.2,14.6),(1167,34.8,17.6),
 (1174,32.2,15.8),(1185,25.9,16.4),(1191,23.5,13.0),
 (1198,27.0,13.7),(1206,21.9,12.3),(1216,17.1,9.8),
 (1221,17.8,7.4),(1231,9.0,6.4),(1236,8.4,4.5),
 (1243,3.5,2.1),(1248,1.2,.8))
SIDE_OVERSHOOT=1.0
def fixture_collection():
    one=[c for c in bpy.data.collections if c.name.startswith('05 Facade') and 'Tie-hole concrete' in c.name]
    if len(one)!=1:
        raise ValueError('Missing or ambiguous installed 05 Facade collection: %r' % [c.name for c in one])
    return one[0]
def host_for(collection):
    # Locate by connected source face and its original stock, not Blender's numeric suffix alone.
    hits=[]
    target={(1423,-111.5,888.5),(2737,-111.5,888.5),(2737,-111.5,1766.5),(1423,-111.5,1766.5)}
    for o in collection.objects:
        if o.type!='MESH' or len(o.data.materials)!=1 or o.data.materials[0].name!='Forge / Cast aggregate': continue
        for f in o.data.polygons:
            if len(f.vertices)!=4: continue
            cs={tuple(round(float(c)*1000,1) for c in o.data.vertices[i].co) for i in f.vertices}
            if cs==target:
                hits.append((o,f.index));break
    if len(hits)!=1:raise ValueError('Fail closed: exact receiving face/material did not match')
    o,front=hits[0]
    if [m.type for m in o.modifiers if m.name!=MOD]!=['BEVEL']:raise ValueError('Unknown source modifier stack')
    m=o.modifiers[0]
    if abs(m.width-.005)>1e-7 or m.segments!=2:raise ValueError('Wrong source edge treatment')
    return o
def install(s=None):
    s=s or bpy.context.scene; h=host_for(fixture_collection())
    if h.modifiers.get(MOD) or bpy.data.objects.get(CUT):raise ValueError('Duplicate candidate/cutter')
    vs=[];fs=[]
    for row,(z,w,d) in enumerate(PROFILE):
        # Irregular, independently faceted fault, with negative-space outside the plate.
        a=.62+.073*math.sin(.98*row+.41);b=.27+.062*math.sin(.73*row+1.61)
        e=.185+.067*math.cos(.68*row+1.39);f=.585+.079*math.sin(.56*row+.13)
        profile=((-SIDE_OVERSHOOT,-9),(w+3.6,-9),(w,0),(a*w,e*d),(b*w,f*d),(-SIDE_OVERSHOOT,d))
        for u,dep in profile:
            vs.append(((SURF_X-u)/1000,(FRONT_Y+dep)/1000,z/1000))
        if row:
            for j in range(6):
                k=(j+1)%6;lo=(row-1)*6;hi=row*6
                if (row+j)%2:
                    fs.extend(((lo+j,lo+k,hi+k),(lo+j,hi+k,hi+j)))
                else:
                    fs.extend(((lo+j,lo+k,hi+j),(lo+k,hi+k,hi+j)))
    fs.extend([tuple(reversed(range(6))),tuple(range(len(vs)-6,len(vs)))])
    d=bpy.data.meshes.new(CUT);d.from_pydata(vs,[],fs);d.materials.append(h.data.materials[0]);d.update()
    bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    assert all(e.is_manifold for e in bm.edges);bm.to_mesh(d);bm.free()
    c=bpy.data.objects.new(CUT,d)
    s.collection.objects.link(c);c.matrix_world=h.matrix_world.copy()
    c.hide_render=True;c.hide_set(True);c.display_type='WIRE'
    c['status']='Synthetic section control only; dimensions are authored'
    m=h.modifiers.new(MOD,'BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=c
    m.material_mode='INDEX'
    return h,c
def switch(h,enabled):
    m=h.modifiers[MOD];m.show_viewport=enabled;m.show_render=enabled;bpy.context.view_layer.update()
