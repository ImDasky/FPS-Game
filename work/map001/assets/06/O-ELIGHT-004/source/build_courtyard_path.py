#!/usr/bin/env python3
"""Original freestanding courtyard light visual art. Native editable OBJ/TSCN only.
No electrical, barrier, anchoring or real load-bearing design."""
from pathlib import Path
import collections, json, math
root=Path(__file__).resolve().parents[1]
meshes_dir=root/'production'/'meshes'
meshes_dir.mkdir(exist_ok=True,parents=True)
mats=[
 ('Bronze grey exterior powder-enamel',(.086,.103,.099),.14,.46),
 ('Charcoal plinth seal',(.038,.040,.037),0,.77),
 ('Warm matte underside reflector',(.45,.421,.34),.05,.53),
 ('Warm neutral recessed optic',(.65,.61,.51),0,.38),
 ('Dark satin retaining collar',(.17,.184,.172),.5,.45),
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
def loft(p,profile,n=36,cx=0,cy=0,closed_ring=False,soft=True):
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
# Lathe along +Y with a determinant-positive axis rotation. Actual rounded side
# shading is derived from profile tangents; profile bands preserve real bevels.
def up_loft(p,profile,n=36,closed_ring=False,cx=0,cz=0):
    q=[p[0],[],[],[],[]]
    loft(q,[(rr,rr,y) for rr,y in profile],n=n,closed_ring=closed_ring)
    start=len(p[1]);p[1].extend((x+cx,z,-y+cz) for x,y,z in q[1])
    p[2].extend((x,z,-y) for x,y,z in q[2]);p[3].extend(q[3]);p[4].extend(start+k for k in q[4])
# Floor mounting seat (contact plane exactly y=0, no real anchor/equipment design).
up_loft(part('01_Floor_Seat_Seal',1),[(.078,0),(.081,.0015),(.081,.004),(.078,.006)],n=40)
up_loft(part('02_Low_Beveled_Plinth',0),[(.077,.005),(.088,.009),(.092,.014),(.092,.021),(.087,.026),(.077,.035),(.072,.040)],n=40)
# Original slender decorative body, not an impact-rated post or barrier.
up_loft(part('03_Tapered_Decorative_Body',0),[(.070,.036),(.073,.043),(.073,.061),(.069,.100),(.067,.235),(.065,.420),(.065,.512),(.0665,.535),(.069,.550),(.071,.559)],n=40)
up_loft(part('04_Upper_Body_Retaining_Ring',4),[(.065,.543),(.074,.547),(.076,.553),(.076,.562),(.073,.569),(.069,.572)],n=40)
# A real continuous rear semicircular shell around the negative-Z side. It
# physically shelters the lens and leaves an open +Z front aperture. Swept
# closed side profile has cap faces at both ends of the arc.
def partial_shield(p,profile):
    N=28;start=-.17;arc=math.pi+.34
    rings=[[(rr*math.cos(start+arc*i/N),y,-rr*math.sin(start+arc*i/N)) for i in range(N+1)] for rr,y in profile]
    for i in range(len(rings)):
        j=(i+1)%len(rings)
        rr,y=profile[i];rq,yq=profile[j];dr=rq-rr;dy=yq-y
        def arc_normal(k):
            a=start+arc*k/N;g=(dy*math.cos(a),-dr,-dy*math.sin(a));ll=math.sqrt(sum(x*x for x in g));return [x/ll for x in g]
        for k in range(N):
            # Preserve exact positions, UVs, triangle indices and flat end caps.
            offset=len(p[1]);face(p,[rings[i][k],rings[i][k+1],rings[j][k+1],rings[j][k]])
            p[2][offset:offset+4]=[arc_normal(k),arc_normal(k+1),arc_normal(k+1),arc_normal(k)]
    face(p,[r[0] for r in rings])
    face(p,[r[-1] for r in rings][::-1])
partial_shield(part('05_Rear_Swept_Optic_Shield',0),[(.069,.565),(.075,.570),(.077,.582),(.078,.660),(.076,.673),(.069,.675),(.063,.670),(.063,.580),(.064,.569)])
# Original reflective inner ceiling dish and inset warm optic. Visible behind
# front opening in low-angle view, not a glowing stripe mapped on opaque body.
up_loft(part('06_Recessed_Cream_Underside',2),[(.069,.668),(.069,.662),(.063,.655),(.050,.651),(.043,.651),(.043,.657),(.049,.661),(.062,.669)][::-1],n=36,closed_ring=True)
up_loft(part('07_Visually_Recessed_Opal_Optic',3),[(.041,.632),(.052,.635),(.055,.641),(.055,.650),(.051,.655),(.045,.658)],n=36,cx=0,cz=.015)
# Thick rolled cap overhang and shallow, physically rounded crown, with no real
# electrical or mechanical functional details. Upper shading hood is exterior.
up_loft(part('08_Spun_Rounded_Outer_Shield',0),[(.073,.667),(.091,.667),(.101,.672),(.105,.677),(.105,.681),(.102,.686),(.095,.692),(.080,.700),(.060,.704),(.036,.706),(.012,.706)],n=44)
up_loft(part('09_Thin_Dark_Cap_Return',4),[(.094,.666),(.102,.669),(.104,.674),(.103,.678),(.098,.679)],n=36)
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
    lines=['# O-ELIGHT-004 R1 | original parametric source | metres; Y up, -Z forward', 'o '+label]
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
    if label.startswith('Warm neutral recessed'):
        resources+=['emission_enabled = true','emission = Color('+cv([linear_to_srgb(v) for v in (.31,.27,.19)])+', 1)','emission_energy_multiplier = 1.0']
    resources.append('')
shape=root/'production'/'courtyard_path_shape.tscn'
shape.write_text('\n'.join([f'[gd_scene load_steps={len(refs)+len(mats)+1} format=3]','',*refs,'',*resources,'[node name="OriginalCourtyardPathGeometry" type="Node3D"]','',*instances]))
print(json.dumps({'native_shape_nodes':len(parts),'editable_plaintext_obj_files':len(refs),'materials':len(mats),'triangles':sum(len(p[4])//3 for p in parts.values()),'bytes_in_obj':sum(p.stat().st_size for p in meshes_dir.glob('*.obj')),'bounds_m':[[min(v[j] for p in parts.values() for v in p[1]),max(v[j] for p in parts.values() for v in p[1])] for j in range(3)]}))
