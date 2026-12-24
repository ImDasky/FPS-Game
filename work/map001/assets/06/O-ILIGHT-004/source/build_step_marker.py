#!/usr/bin/env python3
"""Original low-mount wall courtesy light visual art. Direct editable text Wavefront /
Godot primitive material output only. No electrical or functional equipment detail."""
from pathlib import Path
import collections, json, math
root=Path(__file__).resolve().parents[1]
meshes_dir=root/'production'/'meshes'
meshes_dir.mkdir(exist_ok=True,parents=True)
mats=[
 ('Slate grey spun enamel',(.11,.129,.13),.11,.51),
 ('Charcoal recess gasket',(.035,.037,.033),0,.80),
 ('Warm opal recessed optic',(.58,.543,.455),0,.39),
 ('Satin trim screws',(.23,.24,.22),.70,.40)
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
def extrusion_x(p,x0,x1,profile):
    area=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(profile,profile[1:]+profile[:1]))
    if area<0:profile=profile[::-1]
    ring_extrude(p,[(x0,y,z) for y,z in profile],[(x1,y,z) for y,z in profile])
def tube_y(p,x,y0,y1,z,r,n=16):
    pts=[(x+r*math.cos(i*2*math.pi/n),z-r*math.sin(i*2*math.pi/n)) for i in range(n)]
    ring_extrude(p,[(a,y0,b) for a,b in pts],[(a,y1,b) for a,b in pts])
def rx(p,x0,x1,y,z,h,d,r):
    # Small 45-degree folds/chips only on manufactured convex section.
    r=min(r,h/2,d/2)
    profile=[(y-h/2+r,z-d/2),(y+h/2-r,z-d/2),(y+h/2,z-d/2+r),(y+h/2,z+d/2-r),
             (y+h/2-r,z+d/2),(y-h/2+r,z+d/2),(y-h/2,z+d/2-r),(y-h/2,z-d/2+r)]
    extrusion_x(p,x0,x1,profile)
# Rear seal in XY plane at local Z=0. Positive Z out into room.
def rrect(w,h,r,z):
    a=w/2;b=h/2
    return [(-a+r,-b,z),(a-r,-b,z),(a,-b+r,z),(a,b-r,z),(a-r,b,z),(-a+r,b,z),(-a,b-r,z),(-a,-b+r,z)]
def frame_loft(p,profile,closed=False):
    rings=[rrect(w,h,r,z) for w,h,r,z in profile]
    for i in range(len(rings) if closed else len(rings)-1):
        a,b=rings[i],rings[(i+1)%len(rings)]
        for j in range(8):
            k=(j+1)%8;face(p,[a[j],a[k],b[k],b[j]])
    if not closed:face(p,rings[0][::-1]);face(p,rings[-1])
frame_loft(part('01_Rear_Flush_Seal',1),[(.146,.107,.009,0),(.150,.111,.010,.0015),(.150,.111,.010,.003),(.146,.107,.009,.005)])
frame_loft(part('02_Profiled_Back_Pan',0),[(.146,.107,.009,.0045),(.155,.115,.010,.007),(.160,.120,.012,.011),(.158,.118,.011,.016),(.151,.111,.009,.019)])
# Rounded cast hood with consistent outer profile and endcap contours.
# Smooth intentional visor rolls only; actual sharp inside fold remains.
def extrude_curved(p,x0,x1,profile):
    ar=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(profile,profile[1:]+profile[:1]))
    if ar<0:profile=profile[::-1]
    k=len(profile)
    def norm(n):
        ln=math.sqrt(sum(v*v for v in n));return [v/ln for v in n]
    n=[]
    for a,b in zip(profile,profile[1:]+profile[:1]):n.append(norm([0,b[1]-a[1],a[0]-b[0]]))
    def avg(a,b):
        if sum(x*y for x,y in zip(a,b))<.72:return b
        return norm([x+y for x,y in zip(a,b)])
    points0=[(x0,y,z) for y,z in profile];points1=[(x1,y,z) for y,z in profile]
    face(p,points0[::-1]);face(p,points1)
    for i in range(k):
        j=(i+1)%k
        q=[points0[i],points0[j],points1[j],points1[i]]
        begin=len(p[1]);p[1].extend(q)
        ni=avg(n[i-1],n[i]);nj=avg(n[j],n[i])
        p[2].extend([ni,nj,nj,ni])
        # Planar projection along line strip, independent UV per surface.
        ax=1 if abs(n[i][2])>abs(n[i][1]) else 2
        p[3].extend([(v[0]+.5,v[ax]+.5) for v in q])
        p[4].extend([begin,begin+1,begin+2,begin,begin+2,begin+3])
outer=[(-.002,.017),(.044,.017),(.049,.019),(.052,.023),(.054,.029),(.0528,.034),(.0492,.039),(.044,.044),(.037,.049),(.028,.055),(.018,.060),(.009,.0624),(.003,.063),(-.004,.063),(-.0075,.062),(-.010,.059)]
# Cavity underside re-enters via matched rolled rim, then tapers to rear face.
inner=[(-.010,.052),(.000,.045),(.011,.034),(.020,.024),(-.002,.024)]
extrude_curved(part('03_Hooded_Canopy',0),-.070,.070,outer+inner)
for j,sign in enumerate((-1,1)):
    a,b=sorted((sign*.070,sign*.077))
    # Exact matching outer front contour at the abutting visor cap plane. The
    # extended lower return closes the old triangular discontinuity physically.
    side_outer=outer[1:]+[(-.019,.057),(-.029,.047),(-.037,.037),(-.043,.027),(-.046,.021),(-.045,.016),(-.006,.017)]
    extrude_curved(part(f'{4+j:02d}_Formed_Visor_Return',0),a,b,side_outer)
# The dark cavity seat is recessed rather than a frontal sticker; shallow bottom
# plate with a real curved return under the sloped visor.
p=part('06_Recessed_Tray',1)
extrusion_x(p,-.069,.069,[(-.052,.017),(-.018,.017),(-.017,.024),(-.033,.039),(-.041,.043),(-.049,.035),(-.051,.026)])
# Deliberately tilted under-hood opaque opal visual optic, fit into slanted recess
# but visibly separated by dark return. Small crest lines are actual lens geometry.
p=part('07_Oblique_Recessed_Optic',2)
profile=[(-.010,.025),(-.008,.032),(-.020,.054),(-.026,.057),(-.029,.054),(-.027,.048),(-.017,.029)]
extrusion_x(p,-.063,.063,profile)
for x in range(-4,5):
    xc=x*.014
    extrusion_x(p,xc-.00085,xc+.00085,[(-.015,.033),(-.018,.034),(-.027,.052),(-.029,.053),(-.030,.051),(-.017,.032)])
# Two small seated closed visual caps and subtle perimeter relief, not a real
# installation recipe or electrical safety representation.
p=part('08_Seated_Cap_Details',3)
for x in (-.062,.062):
    for y in (.035,):
        q=[(x+.0031*math.cos(2*math.pi*j/12),y+.0031*math.sin(2*math.pi*j/12)) for j in range(12)]
        ring_extrude(p,[(u,v,.018) for u,v in q],[(u,v,.021) for u,v in q])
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
    lines=['# O-ILIGHT-004 R1 | original parametric source | metres; Y up, -Z forward', 'o '+label]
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
    if label.startswith('Warm opal'):
        resources+=['emission_enabled = true','emission = Color('+cv([linear_to_srgb(v) for v in (.28,.24,.17)])+', 1)','emission_energy_multiplier = 1.0']
    resources.append('')
shape=root/'production'/'low_step_marker_shape.tscn'
shape.write_text('\n'.join([f'[gd_scene load_steps={len(refs)+len(mats)+1} format=3]','',*refs,'',*resources,'[node name="OriginalLowStepMarkerGeometry" type="Node3D"]','',*instances]))
print(json.dumps({'native_shape_nodes':len(parts),'editable_plaintext_obj_files':len(refs),'materials':len(mats),'triangles':sum(len(p[4])//3 for p in parts.values()),'bytes_in_obj':sum(p.stat().st_size for p in meshes_dir.glob('*.obj')),'bounds_m':[[min(v[j] for p in parts.values() for v in p[1]),max(v[j] for p in parts.values() for v in p[1])] for j in range(3)]}))
