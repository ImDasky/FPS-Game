#!/usr/bin/env python3
"""Original visual stair-wall practical geometry in metres. Plain editable OBJ/TSCN only."""
from pathlib import Path
import collections, json, math
root=Path(__file__).resolve().parents[1]
meshes_dir=root/'production'/'meshes'
meshes_dir.mkdir(exist_ok=True,parents=True)
mats=[
 ('Olive-grey cast enamel',(.185,.207,.188),.08,.49),
 ('Charcoal perimeter gasket',(.041,.045,.04),0,.80),
 ('Frosted optic',(.64,.63,.57),0,.38),
 ('Satin nickel visible fasteners',(.31,.32,.29),.66,.40)
]
parts=collections.OrderedDict()
def part(n,i): 
    p=[i,[],[],[],[]]; parts[n]=p; return p
def sub(a,b):return [a[j]-b[j] for j in range(3)]
def cross(u,v):return [u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
def face(p,coords):
    # Newell normal works even if the first three polygon points span a re-entrant
    # turn. Concave folded-lip ends require ear-clipping instead of a blind fan.
    normal=[0.,0.,0.]
    for v,q in zip(coords,coords[1:]+coords[:1]):
        c=cross(v,q)
        for j in range(3):normal[j]+=c[j]
    mag=math.sqrt(sum(v*v for v in normal));assert mag>1e-12,(coords,mag)
    normal=[v/mag for v in normal];axis=max(range(3),key=lambda j:abs(normal[j]))
    uv=([1,2],[0,2],[0,1])[axis]; start=len(p[1]); plane=[]
    for xyz in coords:
        two=[xyz[uv[0]],xyz[uv[1]]];plane.append(two)
        p[1].append(tuple(xyz));p[2].append(normal[:]);p[3].append([two[0]+.5,two[1]+.5])
    def turn(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    area=sum(q[0]*r[1]-q[1]*r[0] for q,r in zip(plane,plane[1:]+plane[:1]))
    sign=1 if area>0 else -1
    order=list(range(len(plane)))
    if all(sign*turn(plane[order[k-1]],plane[order[k]],plane[order[(k+1)%len(order)]])>1e-13 for k in range(len(order))):
        for k in range(1,len(coords)-1):p[4].extend((start,start+k,start+k+1))
    else:
        while len(order)>3:
            emitted=False
            for k,middle in enumerate(order):
                left=order[k-1];right=order[(k+1)%len(order)]
                a,b,c=[plane[j] for j in (left,middle,right)]
                if sign*turn(a,b,c)<=1e-13:continue
                if any(all(val>=-1e-13 for val in (sign*turn(a,b,plane[t]),sign*turn(b,c,plane[t]),sign*turn(c,a,plane[t]))) for t in order if t not in (left,middle,right)):continue
                p[4].extend((start+left,start+middle,start+right));order.pop(k);emitted=True;break
            assert emitted,"non-simple or degenerate polygon"
        p[4].extend(start+k for k in order)
def ring_extrude(p,r0,r1):
    # Inputs CCW viewed from positive extrusion axis; volume side normals point outward.
    n=len(r0); assert n==len(r1)
    face(p,r0[::-1]); face(p,r1)
    for i in range(n):
        j=(i+1)%n; face(p,[r0[i],r0[j],r1[j],r1[i]])
def loft(p,profile,n=48,cx=0,cy=0,closed_ring=False,soft=True):
    rings=[[(cx+rx*math.cos(2*math.pi*i/n),cy+ry*math.sin(2*math.pi*i/n),z) for i in range(n)] for rx,ry,z in profile]
    # Analytic tangents and averaged meridian normals yield smooth manufactured
    # profiles while closed front and back planes retain their clean normal break.
    segs=len(rings) if closed_ring else len(rings)-1
    def nd(i,j,t):
        u0=rings[i][j];u1=rings[(i+1)%len(rings)][j]
        n0=cross(sub(rings[i][(j+1)%n],rings[i][(j-1)%n]),sub(u1,u0))
        if t==0 or not soft:return unit(n0)
        return unit(n0)
    def unit(v):
        l=math.sqrt(sum(x*x for x in v));return [x/l for x in v]
    for i in range(segs):
        jn=(i+1)%len(rings)
        for j in range(n):
            j2=(j+1)%n
            # Same smooth circumferential normal along each sector; the physically
            # bevelled radial bands are separated as actual geometric arrises.
            vs=(rings[i][j],rings[i][j2],rings[jn][j2],rings[jn][j])
            if not soft:
                face(p,list(vs));continue
            start=len(p[1]);p[1].extend(vs)
            base=floor_area(vs)
            for ring_n,angle_n in [(i,j),(i,j2),(jn,j2),(jn,j)]:
                before=rings[ring_n][(angle_n-1)%n]
                after=rings[ring_n][(angle_n+1)%n]
                dv=sub(rings[jn][angle_n],rings[i][angle_n])
                norm=unit(cross(sub(after,before),dv))
                assert sum(a*b for a,b in zip(norm,base))>.90
                p[2].append(norm)
            p[3].extend([(j/n,i/segs),((j+1)/n,i/segs),((j+1)/n,(i+1)/segs),(j/n,(i+1)/segs)])
            p[4].extend([start,start+1,start+2,start,start+2,start+3])
    if not closed_ring:
        face(p,rings[0][::-1]);face(p,rings[-1])
def floor_area(vs):return [x/math.sqrt(sum(y*y for y in cross(sub(vs[1],vs[0]),sub(vs[2],vs[0])))) for x in cross(sub(vs[1],vs[0]),sub(vs[2],vs[0]))]
# Rear wall surface terminates precisely at local Z=0. Outer gasket is visible but
# no electrical components or engineering claims are represented.
loft(part('01_Seating_Gasket',1),[(.117,.173,0),(.119,.175,.0015),(.119,.175,.005),(.117,.173,.006)],soft=True)
loft(part('02_Cast_Tapered_Housing',0),[(.114,.171,.0055),(.121,.177,.009),(.122,.178,.017),(.113,.174,.031),(.108,.165,.048),(.101,.158,.059),(.096,.150,.063)],soft=True)
loft(part('03_Oval_Optical_Bezel',0),[(.103,.162,.050),(.109,.166,.058),(.103,.160,.069),(.094,.151,.071),(.087,.144,.065),(.087,.144,.058),(.094,.151,.049)],closed_ring=True,soft=True)
loft(part('04_Deep_Lens_Gasket',1),[(.094,.151,.059),(.096,.153,.061),(.092,.149,.065),(.085,.142,.065),(.085,.142,.060)],closed_ring=True,soft=True)
# A single molded continuous frosted optic, not overlapping ridge strips. Physical
# longitudinal flutes are built into the height surface and are tapered off into
# the perimeter to meet the original gasket cleanly. Normals are continuous over
# the whole optical face. Material and mount remain unchanged.
lens=part('05_Continuous_Molded_Optic',2)
rx,ry,N,R=.087,.144,64,14
def h(x,y):
    r2=(x/rx)**2+(y/ry)**2
    # Shallow smooth convex bulge and 7.5 original broad flutes across the span.
    wave=math.cos(2*math.pi*x/.023)
    return .067+.039*max(0,1-r2)+.00095*max(0,1-r2)**1.5*(wave+.25)
def front_v(x,y):
    delta=0.000002;dx=(h(x+delta,y)-h(x-delta,y))/(2*delta);dy=(h(x,y+delta)-h(x,y-delta))/(2*delta)
    v=(-dx,-dy,1);l=math.sqrt(sum(a*a for a in v))
    p=len(lens[1]);lens[1].append((x,y,h(x,y)));lens[2].append([a/l for a in v]);lens[3].append((.5+x/(2*rx),.5+y/(2*ry)));return p
center_idx=front_v(0,0);rings=[]
for i in range(1,R+1):
    rr=i/R
    rings.append([front_v(rx*rr*math.cos(2*math.pi*j/N),ry*rr*math.sin(2*math.pi*j/N)) for j in range(N)])
for j in range(N):
    idx=(j+1)%N; lens[4].extend((center_idx,rings[0][j],rings[0][idx]))
for a,b in zip(rings,rings[1:]):
    for j in range(N):
        k=(j+1)%N;lens[4].extend((a[j],b[j],b[k],a[j],b[k],a[k]))
edge=[lens[1][j] for j in rings[-1]]
seated=[(.085*math.cos(2*math.pi*j/N),.142*math.sin(2*math.pi*j/N),.063) for j in range(N)]
# At the outer lip the 4mm thick seat loft has the same vertices as the fitted
# front ring. Rear plane is closed; face normals deliberately break at gasket.
face(lens,seated[::-1])
for i in range(N):
    j=(i+1)%N
    face(lens,[seated[i],seated[j],edge[j]]);face(lens,[seated[i],edge[j],edge[i]])
for j,y in enumerate((-.156,.156)):
    fast=part(f'{6+j:02d}_Recessed_Captive_Cap_Head',3)
    loft(fast,[(.0044,.0044,.064),(.0055,.0055,.068),(.0055,.0055,.071),(.0040,.0040,.0735)],n=24,cx=0,cy=y)
# Authoring coordinates are generated directly into explicit Wavefront topology. There is
# no intermediate binary, upstream source mesh or archive involved in this export.
def fmt(v):
    v=round(v,9)
    return ('%.9f'%v).rstrip('0').rstrip('.') if v!=0 else '0'
def cv(col):return ', '.join(fmt(v) for v in col)
def linear_to_srgb(v):return 12.92*v if v<=.0031308 else 1.055*(v**(1/2.4))-.055
refs=[]; resources=[]; instances=[]
for k,(label,p) in enumerate(parts.items()):
    m_id,pos,nor,uv,indices=p
    name=label.lower()+'.obj'
    lines=['# O-ILIGHT-002 R1 | original parametric source | metres; Y up, -Z forward', 'o '+label]
    lines+=['v '+' '.join(fmt(f) for f in v) for v in pos]
    lines+=['vt '+' '.join(fmt(f) for f in u) for u in uv]
    lines+=['vn '+' '.join(fmt(f) for f in n) for n in nor]
    for i in range(0,len(indices),3):
        ids=[n+1 for n in indices[i:i+3]]
        lines.append('f '+' '.join(f'{a}/{a}/{a}' for a in ids))
    (meshes_dir/name).write_text('\n'.join(lines)+'\n')
    refs.append(f'[ext_resource type="ArrayMesh" path="meshes/{name}" id="Mesh_{k}"]')
    instances.extend([f'[node name="Part_{label}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("Mesh_{k}")',f'material_override = SubResource("PBR_{m_id}")',''])
for k,(label,col,met,rough) in enumerate(mats):
    resources.extend([f'[sub_resource type="StandardMaterial3D" id="PBR_{k}"]',f'resource_name = "{label}"',f'albedo_color = Color({cv([linear_to_srgb(v) for v in col])}, 1)',f'metallic = {fmt(met)}',f'roughness = {fmt(rough)}'])
    if label.startswith('Frosted'):
        resources+=['emission_enabled = true','emission = Color('+cv([linear_to_srgb(v) for v in (.31,.30,.25)])+', 1)','emission_energy_multiplier = 1.0']
    resources.append('')
shape=root/'production'/'service_bulkhead_shape.tscn'
shape.write_text('\n'.join([f'[gd_scene load_steps={len(refs)+len(mats)+1} format=3]','',*refs,'',*resources,'[node name="OriginalServiceBulkheadGeometry" type="Node3D"]','',*instances]))
print(json.dumps({'native_shape_nodes':len(parts),'editable_plaintext_obj_files':len(refs),'materials':len(mats),'triangles':sum(len(p[4])//3 for p in parts.values()),'bytes_in_obj':sum(p.stat().st_size for p in meshes_dir.glob('*.obj')),'bounds_m':[[min(v[j] for p in parts.values() for v in p[1]),max(v[j] for p in parts.values() for v in p[1])] for j in range(3)]}))
