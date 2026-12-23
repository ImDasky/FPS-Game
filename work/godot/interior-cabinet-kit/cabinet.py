"""One Relay 05 rear cabinet assembly. Coordinates below are authored millimetres."""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
from statistics import median
import sys
import time

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

S='4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e'
REV='be942a2dde57232413cd92770fc3d3f1032d11c0'
Y=8680.0
STOCK_SHELL=('05 / Signal room.014',(-565,8271,0),(565,9089,2260))
STOCK_FRONT=('05 / Signal room.015',(-521.5,8242.5,45),(521.5,8283.5,2215))
FOOT_X=(-484,484)
FOOT_Y=(8335,9025)
FOOT_LIFT_MM=32.
CAMERAS={'reach':(.78,6.57,1.57), 'reverse':(-.78,6.57,1.57)}
RES=(480,384)
SAMPLES=24
MATRIX=[
    ('reach','stock','finished'),('reach','built','finished'),
    ('reach','stock','clay'),('reach','built','clay'),
    ('reach','floating','clay'),('reach','floating','finished'),
    ('reverse','stock','finished'),('reverse','built','finished'),
    ('reverse','stock','clay'),('reverse','built','clay'),
    ('reverse','floating','clay'),('reverse','floating','finished'),
]

def digest(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def enc(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def vt(x,n=8):return tuple(round(float(v),n) for v in x)
def mm(x):return vt([a*1000 for a in x],4)

def part_members(mesh):
    nbs=[[] for _ in mesh.vertices]
    for e in mesh.edges:
        a,b=e.vertices
        nbs[a].append(b);nbs[b].append(a)
    unused=set(range(len(nbs)))
    while unused:
        root=unused.pop();queue=[root];current={root}
        while queue:
            for idx in nbs[queue.pop()]:
                if idx in unused:
                    unused.remove(idx);current.add(idx);queue.append(idx)
        points=[mesh.vertices[i].co for i in current]
        bounds=[mm([fn(p[a] for p in points) for a in range(3)]) for fn in (min,max)]
        yield current,bounds

def exact_face_sig(mesh,exclude=frozenset()):
    faces=[]
    for f in mesh.polygons:
        if any(i in exclude for i in f.vertices):
            assert all(i in exclude for i in f.vertices)
            continue
        vs=tuple(vt(mesh.vertices[i].co) for i in f.vertices)
        i=vs.index(min(vs));vsort=vs[i:]+vs[:i]
        faces.append((vsort,f.material_index,f.use_smooth))
    return enc([sorted(faces),[m.name for m in mesh.materials]])

def isolate_disconnected_box(spec):
    name,blo,bhi=spec
    obj=bpy.data.objects[name]
    old=obj.data
    assert all(obj.matrix_world[a][b]==float(a==b) for a in range(4) for b in range(4))
    expected=(blo,bhi)
    matches=[ids for ids,bnd in part_members(old) if len(ids)==8
             and all(abs(a-b)<.01 for a,b in zip(bnd[0]+bnd[1],blo+bhi))]
    assert len(matches)==1,(name,expected,matches)
    ids=matches[0]
    preserved=exact_face_sig(old,ids)
    edited=old.copy()
    edited.name='G78 / retained stock ' + name
    bm=bmesh.new();bm.from_mesh(edited);bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in ids],context='VERTS')
    bm.to_mesh(edited);bm.free();edited.update()
    assert len(old.vertices)-len(edited.vertices)==8
    assert len(old.polygons)-len(edited.polygons)==6
    assert exact_face_sig(edited)==preserved
    return obj,old,edited,{'object':name,'bounds_mm':expected,'removed_exact_shape_vertices':8,
                           'removed_exact_shape_faces':6,'protected_remainder_face_sha256':preserved,
                           'protected_remainder_faces':len(edited.polygons),'material':old.materials[0].name}

def world_place_sig(scene,source,omit=()):
    rows=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for i in dg.object_instances:
        o=i.object
        name=o.original.name
        if o.type!='MESH' or name.startswith('G78 /') or name in omit:
            continue
        rows.append((name,[vt(row) for row in i.matrix_world],tuple(i.persistent_id),
                     len(o.data.vertices),len(o.data.polygons),[m.name for m in o.data.materials]))
    # Independent original, uninstanced library identities of the attached meters,
    # signs, remainder, floor, and the other Relay signal cabinets are protected.
    anchor=[]
    for o in sorted(source.objects,key=lambda a:a.name):
        if o.name.startswith('G78 /') or o.name in omit:
            continue
        anchor.append((o.name,o.type,vt(o.location),vt(o.rotation_euler),vt(o.scale),
                       o.data.name if o.data else None,
                       o.data.body if o.type=='FONT' else None))
    return {'visible_mesh_placements':len(rows),'placement_topology_sha256':enc(sorted(rows)),
            'unchanged_signal_room_object_records':len(anchor),'signal_room_identity_sha256':enc(anchor)}

def scene_sig(scene):
    films=[scene.world.name,scene.view_settings.view_transform,scene.view_settings.look,
           scene.view_settings.exposure,scene.view_settings.gamma]
    lamps=[]
    for o in sorted(scene.objects,key=lambda o:o.name):
        if o.type=='LIGHT':
            d=o.data
            lamps.append((o.name,vt(o.location),vt(o.rotation_euler),d.type,d.energy,vt(d.color),
                          getattr(d,'angle',None),getattr(d,'size',None),getattr(d,'shape',None)))
    return {'world_display':films,'lights':lamps}

class Builder:
    def __init__(self):
        self.parts=bpy.data.collections.new('G78 / Relay 05 rear enclosure assembly')
        self.parts.asset_mark()
        self.parts.asset_data.description='Original folded steel rear CTRL 05 cabinet refresh; replaces center shell and face only. Preserve stock modules and collision.'
        for tag in ('Relay','05','Signal Room','Environment Art','Industrial cabinet'):
            self.parts.asset_data.tags.new(tag)
        self.parts.instance_offset=(0,Y*.001,0)
        self.shoe=[]
        self.meta={}
        self.mats={key:bpy.data.materials[name] for key,name in (
            ('steel','Forge / Blackened steel'),('face','Forge / Graphite'),('zinc','Forge / Pickled zinc'),
            ('alloy','Forge / Bright alloy'),('joint','Forge / Rubber'),('used','Forge / Aged zinc'))}
    def mesh(self,name,vs,fs,mat,bevel=0,lift=False,role='formed metal'):
        rec={'role':role}
        mesh=bpy.data.meshes.new('G78 / '+name)
        mesh.from_pydata([tuple(q*.001 for q in v) for v in vs],[],fs)
        bm=bmesh.new();bm.from_mesh(mesh)
        assert all(e.is_manifold for e in bm.edges),(name,'non-manifold source')
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert abs(bm.calc_volume(signed=True))>1e-15, name
        bm.to_mesh(mesh);bm.free();mesh.update()
        mesh.materials.append(self.mats[mat])
        obj=bpy.data.objects.new(mesh.name,mesh);self.parts.objects.link(obj)
        if bevel:
            b=obj.modifiers.new('Physical rolled edge','BEVEL')
            b.width=bevel*.001;b.segments=2;b.harden_normals=True
        if lift:self.shoe.append(obj)
        rec.update({'vertices':len(mesh.vertices),'faces':len(mesh.polygons),'used_stock_finish':self.mats[mat].name,
                    'bevel_radius_mm':bevel,'bounds_mm':[[round(fn(v[i] for v in vs),4) for i in range(3)] for fn in (min,max)]})
        self.meta[obj.name]=rec
        return obj
    def box(self,name,x,y,z,mat,bevel=0,lift=False,role='formed metal'):
        return self.mesh(name,[(a,b,c) for c in z for a,b in ((x[0],y[0]),(x[1],y[0]),(x[1],y[1]),(x[0],y[1]))],
                         [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,bevel,lift,role)
    def extr(self,name,profile,interval,axis,mat,bevel=0,lift=False,role='folded sheet'):
        order=[i for i in range(3) if i!=axis]
        vs=[]
        for s in interval:
            for a,b in profile:
                p=[0,0,0];p[axis]=s;p[order[0]]=a;p[order[1]]=b;vs.append(tuple(p))
        n=len(profile)
        f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        return self.mesh(name,vs,f,mat,bevel,lift,role)
    def round_fastener(self,name,at,axis,profile,mat,n,lift=False,phase=0,role='seated hardware'):
        order=[i for i in range(3) if i!=axis]
        vs=[]
        for shift,r in profile:
            for j in range(n):
                a=math.tau*j/n+phase
                p=list(at);p[axis]+=shift;p[order[0]]+=r*math.cos(a);p[order[1]]+=r*math.sin(a);vs.append(p)
        q=len(profile)
        fs=[(k*n+i,k*n+(i+1)%n,((k+1)%q)*n+(i+1)%n,((k+1)%q)*n+i) for k in range(q) for i in range(n)]
        return self.mesh(name,vs,fs,mat,0,lift,role)
    def round_solid(self,name,at,axis,height,r,mat,n,lift=False,bevel=0):
        plane=[i for i in range(3) if i!=axis]
        profile=[tuple(at[dim]+r*trig(math.tau*j/n+math.pi/6) for dim,trig in zip(plane,(math.cos,math.sin))) for j in range(n)]
        return self.extr(name,profile,(at[axis],at[axis]+height),axis,mat,bevel,lift,'seated hardware')

    def skin(self):
        def path(half,lo,hi,r,y):
            out=[]
            for x,z,start in ((half-r,lo+r,270),(half-r,hi-r,0),(-half+r,hi-r,90),(-half+r,lo+r,180)):
                for k in range(5):
                    a=math.radians(start+k*22.5)
                    out.append((x+r*math.cos(a),y,z+r*math.sin(a)))
            return out
        # Real pressed skin: 2 mm plate face, 5.5 mm brake shoulder,
        # 16 mm return length and 6 mm hem relief. Not a solid 41 mm slab.
        loft=[(516,141,2209.5,7,8242.5),(521.5,135.5,2215,8,8248),
              (521.5,135.5,2215,8,8261),(515.5,141.5,2209,7,8267),
              (514.1,142.9,2207.6,6,8265.6),(519.5,137.5,2213,6,8260.17),
              (519.5,137.5,2213,6,8248.83),(515.2,141.8,2208.7,6,8244.5)]
        rings=[path(*r) for r in loft]
        n=len(rings[0]);vs=sum(rings,[])
        faces=[tuple(range(n-1,-1,-1)),
               tuple(range((len(rings)-1)*n,len(rings)*n))]
        for k in range(len(rings)-1):
            faces.extend((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for i in range(n))
        self.mesh('Pressed instrument skin, 2 mm and hems',vs,faces,'face',role='pressed sheet, nested inward returns')

    def assemble(self,ground):
        self.skin()
        self.box('Rear sheet 1.5 mm',(-563,563),(9087.5,9089),(135,2246),'steel',.35)
        # Real turned-down cap profiles close over sides and retain stock riser penetrations.
        self.box('Roof cap 1.5 mm',(-565,565),(8271,9089),(2258.5,2260),'steel',.28)
        for d in (-1,1):
            self.box(f'Roof cap return {d}',tuple(sorted((d*563.5,d*565))),(8278,9082),(2243.5,2258.5),'steel',.3)
        self.box('Front cap return',(-560,560),(8271,8272.5),(2243.5,2258.5),'steel',.35)
        self.box('Rear cap return',(-560,560),(9087.5,9089),(2243.5,2258.5),'steel',.35)
        for s in (-1,1):
            prof=[(s*x,y) for x,y in ((542,8278),(559.2,8278),(565,8283.8),
                  (565,9076.4),(559.4,9082),(542,9082),(542,9080.5),
                  (558.78,9080.5),(563.5,9075.78),(563.5,8284.42),(558.58,8279.5),(542,8279.5))]
            self.extr(f'Side cassette {s}, 1.5 mm two brake turns',prof,(141,2238),2,'steel',.3)
            # Front flange receives the door hem. Rubber sits inside the intended air reveal.
            l_prof=[(s*x,y) for x,y in ((511,8263),(552,8263),(552,8311),(550,8311),(550,8265),(511,8265))]
            self.extr(f'Front main frame upright {s}',l_prof,(135,2246),2,'steel',.25)
            x=tuple(sorted((s*518.5,s*521.5)))
            self.box(f'Door seal {s}',x,(8264.8,8268),(155,2195),'joint',.45,role='compressed hidden rubber')
            for z in (205,825,1515,2135):
                # Captive slot-cap in the recessed dark jamb, never ahead of original front plane.
                at=(s*541,8260.5,z)
                self.round_fastener(f'Jamb washer {s}/{z}',at,1,((0,7.2),(2.5,7.2),(2.5,3.1),(0,3.1)),
                                    'steel',24)
                self.round_solid(f'Recessed jamb fixing {s}/{z}',(s*541,8255,z),1,5.8,4.8,'used',6,bevel=.45)
        # Lower frame puts the shell weight into four corner seat assemblies.
        self.box('Structural front lower crossrail',(-555,555),(8273,8321),(106,141),'steel',1)
        self.box('Structural rear lower crossrail',(-555,555),(9030,9086),(106,141),'steel',1)
        for d in (-1,1):
            self.box(f'Structural side lower crossrail {d}',tuple(sorted((d*534,d*555))),(8300,9052),(106,142),'steel',1)
        # Inboard, removable cable-base covers keep a 32 mm clearance for cleaning/anchor service.
        for label,yy in [('front',(8301,8303.5)),('rear',(9061,9063.5))]:
            yp=[(yy[0],34),(yy[0],102),(yy[1]+16,102),(yy[1]+16,99.5),
                (yy[1],99.5),(yy[1],36.5),(yy[1]+16,36.5),(yy[1]+16,34)]
            self.extr(f'Recessed {label} kick plate with inward returns',yp,(-407,407),0,'face',.45)
            for x in (-364,364):
                for z in (49,90):
                    self.round_solid(f'{label} cover screw {x}/{z}',(x,yy[0]-2.8,z),1,3.2,4.2,'used',12,bevel=.4)
        for sx,x in zip((-1,1),FOOT_X):
            for sy,y in zip((-1,1),FOOT_Y):
                code=f'{sx}/{sy}'
                z=ground[code]['z_mm']
                assert abs(z)<=.002
                self.box(f'Bearing shoe plate {code}',(x-66,x+66),(y-48,y+48),(z,z+6),
                         'steel',1.35,True,'6 mm floor-bearing plate')
                # Folded corner chart: separate bearing plate, open-ended wrap and stiffener.
                p=[(x+sx*a,y+sy*b) for a,b in ((-47,-36),(47,-36),(52,-31),(52,34),
                                                  (49.5,34),(49.5,-29.95),(45.95,-33.5),(-47,-33.5))]
                self.extr(f'Plinth corner folded column {code}',p,(z+6,106),2,'steel',.45,True,
                          '2.5 mm formed plinth corner')
                profile=[(y+sy*k,h) for k,h in ((-31,z+6),(23,z+6),(23,103),(11,103),(-31,28))]
                self.extr(f'Pressed bearing gusset {code}',profile,tuple(sorted((x+sx*18,x+sx*20.5))),0,
                         'used',.35,True,'2.5 mm shear web into foot')
                self.box(f'Top cleat meets frame {code}',(x-50,x+67),(y-35,y+36),(103,108),
                         'steel',.55,True,'seat against 106 mm frame')
                for q in (-1,1):
                    point=(x+q*31,y-38,z+6)
                    self.round_fastener(f'Anchor washer {code}/{q}',point,2,
                                        ((0,9.5),(2.0,9.5),(2.0,4.3),(0,4.3)),'zinc',20,True)
                    self.round_solid(f'Anchor bolt head {code}/{q}',(point[0],point[1],z+7.9),2,
                                     5.3,7.0,'used',6,True,.65)
        # Underside mounts bridge two specific inherited air gaps without moving
        # the meter faces, grille bars, vents or the enclosure identity.
        for x in (-234,234):
            self.round_fastener(f'Meter seating ring {x}',(x,8233,1811),1,
                                ((0,165),(11.5,165),(11.5,151),(0,151)),'steel',64,
                                role='bridges stock meter housing rear to real steel skin')
        for x in (-356,356):
            for z in (303,676):
                self.box(f'Vent mounting stand-off {x}/{z}',(x-13,x+13),(8235,8244.65),(z-14,z+14),
                         'steel',.65,role='retained grille supported at four tabs')
        for item in self.meta.values():
            lo,hi=item['bounds_mm']
            assert -565.0001 <= lo[0] <= hi[0] <= 565.0001 and hi[1]<=9089.001 and hi[2]<=2260.001
            assert lo[1]>=8242.4999 or item['role'].startswith(('bridges','retained'))
            assert lo[2]>=-.002
        return self.parts

def floor_checks(scene):
    dg=bpy.context.evaluated_depsgraph_get()
    out={}
    for sx,x in zip((-1,1),FOOT_X):
        for sy,y in zip((-1,1),FOOT_Y):
            readings=[]
            for dx,dy in ((0,0),(59,42),(59,-42),(-59,42),(-59,-42)):
                hit,p,n,f,obj,_=scene.ray_cast(dg,Vector(((x+dx)*.001,(y+dy)*.001,.040)),Vector((0,0,-1)),distance=.15)
                assert hit and n.z>.99 and -0.000002<=p.z<=.000002,(x,y,add if False else mm(p) if hit else None)
                readings.append({'point_mm':mm(p),'face':f,'source_object':obj.original.name,'normal':vt(n)})
            out[f'{sx}/{sy}']={'z_mm':median(v['point_mm'][2] for v in readings),'samples':readings}
    return out

def asset_rays(scene,cameras):
    dg=bpy.context.evaluated_depsgraph_get()
    out={}
    for key,cam in cameras.items():
        sign=1 if cam.location.x>0 else -1
        witnesses={'near_plinth':(sign*.484,8.298,.064),'mounted_steel':(sign*.535,8.268,.73),
                   'front_skin':(sign*.462,8.2425,1.09),
                   'grille':(0,8.115,.465),'retained_meter':(sign*.234,8.143,1.822),
                   'near_bearing_edge':(sign*.484,8.287,.003),'floor_below_shoe':(sign*.484,8.290,0.0),
                   'negative_gap_height':(sign*.484,8.295,.020)}
        recorded={}
        for tag,q in witnesses.items():
            d=(Vector(q)-cam.location).normalized()
            hit,p,n,f,o,_=scene.ray_cast(dg,cam.location,d,distance=15)
            ndc=world_to_camera_view(scene,cam,Vector(q))
            recorded[tag]={'target_m':q,'pixel_from_registered_target':[round(ndc.x*RES[0],2),round((1-ndc.y)*RES[1],2)],
                           'first_object':o.original.name if hit else None,'first_hit_mm':mm(p) if hit else None,
                           'normal':vt(n) if hit else None,'distance_m':round((p-cam.location).length,6) if hit else None}
        out[key]=recorded
    return out

def camera(scene,name,at):
    d=bpy.data.cameras.new('G78 / '+name);d.lens=23.5;d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.clip_start=.02
    d.clip_end=120
    ob=bpy.data.objects.new(d.name,d);scene.collection.objects.link(ob);ob.location=at
    ob.rotation_euler=(Vector((0,8.24,1.055))-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob

def clay_material():
    ma=bpy.data.materials.new('G78 / diagnostic neutral clay')
    ma.use_nodes=True;ma.node_tree.nodes.clear()
    b=ma.node_tree.nodes.new('ShaderNodeBsdfDiffuse')
    b.inputs['Color'].default_value=(.45,.45,.45,1)
    b.inputs['Roughness'].default_value=0
    o=ma.node_tree.nodes.new('ShaderNodeOutputMaterial')
    ma.node_tree.links.new(b.outputs[0],o.inputs['Surface'])
    return ma

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--build-only',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    source=Path(bpy.data.filepath)
    assert digest(source)==S
    out=a.out
    out.mkdir()
    scene=bpy.context.scene
    old_camera=scene.camera
    original=scene_sig(scene)
    interior=bpy.data.collections['05 Interior • Signal room']
    placement,=(v for v in scene.objects if v.instance_collection==interior)
    assert all(placement.matrix_world[i][j]==float(i==j) for i in range(4) for j in range(4))
    selection=[isolate_disconnected_box(s) for s in (STOCK_SHELL,STOCK_FRONT)]
    omit=[s[0].name for s in selection]
    protected=world_place_sig(scene,interior,omit)
    for o,old,new,_ in selection:o.data=new
    bpy.context.view_layer.update()
    floor=floor_checks(scene)
    b=Builder()
    assembly=b.assemble(floor)
    interior.children.link(assembly)
    bpy.context.view_layer.update()
    assert world_place_sig(scene,interior,omit)==protected
    # The new-only Blender asset library is not a new map. A receiving script can
    # replace exactly the two pinned components and instance this collection.
    path=out/'Relay05-Center-Rear-Cabinet.blend'
    bpy.data.libraries.write(str(path),{assembly},fake_user=True,compress=True)
    rr=scene.render
    rr.engine='CYCLES';rr.threads_mode='FIXED';rr.threads=2
    rr.resolution_x,rr.resolution_y=RES;rr.resolution_percentage=100
    rr.use_persistent_data=True
    rr.image_settings.file_format='PNG';rr.image_settings.color_mode='RGB';rr.image_settings.color_depth='8'
    rr.dither_intensity=0
    scene.cycles.device='CPU';scene.cycles.samples=SAMPLES;scene.cycles.seed=217
    scene.cycles.use_adaptive_sampling=False;scene.cycles.use_animated_seed=False;scene.cycles.use_denoising=False
    v=bpy.context.view_layer
    assert v.material_override is None
    cams={name:camera(scene,name,at) for name,at in CAMERAS.items()}
    cl=clay_material()
    state='built'
    def switch(version):
        nonlocal state
        if state==version:return
        if version=='stock':
            if assembly.name in interior.children:interior.children.unlink(assembly)
            for o,old,_,_ in selection:o.data=old
        else:
            for o,_,new,_ in selection:o.data=new
            if assembly.name not in interior.children:interior.children.link(assembly)
        for o in b.shoe:o.location.z=FOOT_LIFT_MM*.001 if version=='floating' else 0.
        state=version
        bpy.context.view_layer.update()
    findings={}
    for cmp in ('stock','built','floating'):
        switch(cmp)
        assert world_place_sig(scene,interior,omit)==protected
        findings[cmp]=asset_rays(scene,cams)
        if cmp!='stock':
            # Direct source mesh proof of exact shaft/foot pick-up vs the sham:
            # 20 tested floor points plus the actual support plates' evaluated
            # face at their interior x/y; same footprints in both assemblies.
            gaps={}
            for label,h in floor.items():
                bb=b.meta['G78 / Bearing shoe plate '+label]['bounds_mm']
                ob=bpy.data.objects['G78 / Bearing shoe plate '+label]
                x=(bb[0][0]+bb[1][0])*.5;y=(bb[0][1]+bb[1][1])*.5
                deps=bpy.context.evaluated_depsgraph_get()
                # Ray from below in the object's local diagnostic coordinates:
                # this records real bevel-evaluated geometry, not the declared bb.
                native=ob.evaluated_get(deps)
                contact,po,nor,face_no=native.ray_cast(Vector((x*.001,y*.001,-.05)),Vector((0,0,1)))
                assert contact and nor.z<-.98,(label,po,nor)
                measured_gap=(po.z+ob.location.z)*1000-h['z_mm']
                assert abs(measured_gap-(FOOT_LIFT_MM if cmp=='floating' else 0))<=.002
                gaps[label]=round(measured_gap,5)
            findings[cmp]['physical_bearing_gaps_mm']=gaps
    # Compare real retained fixture rays from both existing-facing directions.
    for view in cams:
        for k in ('grille','retained_meter'):
             assert findings['stock'][view][k]==findings['built'][view][k],(view,k,findings)
    for view in cams:
         assert findings['built'][view]['front_skin']['first_object']=='G78 / Pressed instrument skin, 2 mm and hems'
         assert findings['stock'][view]['front_skin']['first_object']==STOCK_FRONT[0]
    assert scene_sig(scene)==original
    dg=bpy.context.evaluated_depsgraph_get()
    switch('built');dg=bpy.context.evaluated_depsgraph_get()
    triangles=0
    for ob in b.parts.objects:
        # The asset objects are collection sources and may be evaluated through
        # instancing. All polygon stats are measured on the actual evaluated mesh.
        m=ob.evaluated_get(dg).data
        m.calc_loop_triangles()
        triangles+=len(m.loop_triangles)
    receipt={'scope':'Blender native offline rear industrial cabinet test; not Godot, navigation or shipping validation.',
             'source_sha256':S,'source_revision':REV,'source_scene_name':scene.name,
             'original_identity':'center CTRL 05, existing Signal Room rear row, y=8680 mm',
             'retained_stock_records':protected,'altered_source_components':[v[3] for v in selection],
             'parts':b.meta,'part_count':len(b.meta),'evaluated_triangles':triangles,
             'floor_samples':floor,'proof':findings,'light_display_wall_state':original,
             'source_map_unchanged':True,'runtime_files_touched':False,
             'asset_library_sha256':digest(path),'asset_library_bytes':path.stat().st_size,
             'camera':{n:{'eye_m':vt(o.location),'rotation_rad':vt(o.rotation_euler),'lens_mm':o.data.lens} for n,o in cams.items()},
             'renders':{},'settings':{'resolution':RES,'samples':SAMPLES,'threads':rr.threads,
                                      'film':'unchanged stock AgX','clay':'diffuse material override, no textures or normal maps'}}
    def write_receipt():
        (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\n')
    write_receipt()
    print('G78_GEOMETRY_PASS',len(b.meta),triangles,len(floor)*5,receipt['asset_library_sha256'],flush=True)
    if not a.build_only:
        for view,ver,surf in MATRIX:
            t0=time.monotonic()
            switch(ver);scene.camera=cams[view];bpy.context.view_layer.material_override=cl if surf=='clay' else None
            name=f'{view}-{ver}-{surf}.png'
            rr.filepath=str(out/name);bpy.ops.render.render(write_still=True)
            receipt['renders'][name]={'sha256':digest(out/name),'seconds':round(time.monotonic()-t0,3)}
            write_receipt()
            print('G78_CAPTURE',name,receipt['renders'][name],flush=True)
    switch('stock')
    v.material_override=None;scene.camera=old_camera
    bpy.context.view_layer.update()
    assert scene_sig(scene)==original and world_place_sig(scene,interior,omit)==protected and digest(source)==S
    receipt['stock_scene_restored_in_process']=True
    write_receipt()
    print('G78_DONE',len(receipt['renders']),flush=True)

if __name__=='__main__':main()
