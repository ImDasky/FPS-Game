#!/usr/bin/env python3
"""Original static folded-shell task-practical geometry. Units: metres, right-handed, Y-up.
Requires only Python's stdlib. Authoritative outputs are direct original text Wavefront topology + Godot-native materials. No binary inputs, external libraries, base64 or buffers.
No lamps, collision or scripts embedded: native fixture TSCN supplies the photometry.
"""
from pathlib import Path
import collections, json, math
root=Path(__file__).resolve().parents[1]
meshes_dir=root/'production'/'meshes'
meshes_dir.mkdir(exist_ok=True,parents=True)
mats=[
 ('pearl-grey baked enamel',(0.45,0.455,0.42),0.10,0.42),
 ('anodised end return',(0.183,0.191,0.185),0.53,0.53),
 ('opal prismatic lens',(0.765,0.743,0.669),0.0,0.35),
 ('suspension alloy',(0.331,0.329,0.30),0.66,0.38),
 ('perimeter lens gasket',(0.058,0.057,0.051),0.0,0.72),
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
shell=part('01_Crown_Rolled_Sheet',0)
extrusion_x(shell,-.442,.442,[(-.193,-.063),(-.189,-.057),(-.189,.057),(-.193,.063),(-.236,.080),(-.244,.079),(-.251,.072),(-.251,-.072),(-.244,-.079),(-.236,-.080)])
for sign in [-1,1]:
    side=part(('02_Left' if sign<0 else '03_Right')+'_Folded_Return',0)
    prof=[(-.223,.074),(-.235,.083),(-.252,.083),(-.263,.075),(-.266,.069),(-.263,.065),(-.256,.066),(-.251,.071),(-.236,.071)]
    extrusion_x(side,-.447,.447,[(y,z*sign) for y,z in prof])
    end=part(('04_EndA' if sign<0 else '05_EndB')+'_Stepped_Closure',1)
    a,b=sorted((sign*.442,sign*.46))
    rx(end,a,b,-.2235,0,.078,.157,.010)
    a,b=sorted((sign*.45,sign*.459)); rx(end,a,b,-.250,0,.033,.151,.005)
rub=part('06_Recessed_Diffuser_Gasket',4)
rx(rub,-.445,.445,-.258,0,.022,.140,.005)
lens=part('07_Frosted_Lens',2)
extrusion_x(lens,-.439,.439,[(-.260,-.067),(-.260,.067),(-.267,.066),(-.274,.055),(-.280,.038),(-.283,.018),(-.283,-.018),(-.280,-.038),(-.274,-.055),(-.267,-.066)])
# The flutes run in the extruded length, with 0.90mm crest-to-trough. At grazing angle
# they outline the optical insert, not dirt or a random normal field.
flutes=part('08_Extruded_Lens_Flutes',2)
for side in (-1,1):
    for step in range(8):
        z=(.003 + .006*step)*side; az=abs(z)
        y=-.283+(max(0,az-.018)*.15)+(max(0,az-.038)*.18)
        extrusion_x(flutes,-.433,.433,[(y+.00065,z-.00165),(y+.00065,z+.00165),(y-.00048,z+.00046),(y-.00048,z-.00046)])
for j,x in enumerate([-.360,.360]):
    hd=part(f'{9+j:02d}_Ceiling_Boss_and_Stem',3)
    tube_y(hd,x,-.014,0.,0,.020,24) # crown mounting flange seats exactly on the y=0 datum
    tube_y(hd,x,-.026,-.013,0,.009,16)
    tube_y(hd,x,-.188,-.025,0,.00365,16)
    tube_y(hd,x,-.193,-.178,0,.008,16)
    tube_y(hd,x,-.189,-.184,0,.014,20)
fix=part('11_Captive_End_Fasteners',3)
for sign in (-1,1):
    # Four visible manufactured cap fasteners with shallow beveled heads.
    for z in (-.047,.047):
        a,b=sorted((sign*.4589,sign*.461))
        for s in [1.0]:
            pts=[(-.211+.0042*math.cos(2*math.pi*i/16),z+.0042*math.sin(2*math.pi*i/16)) for i in range(16)]
            extrusion_x(fix,a,b,pts)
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
    lines=['# O-ILIGHT-001 R1 | original parametric source | metres; Y up, -Z forward', 'o '+label]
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
    if label.startswith('opal'):
        resources+=['emission_enabled = true','emission = Color('+cv([linear_to_srgb(v) for v in (.53,.48,.38)])+', 1)','emission_energy_multiplier = 1.0']
    resources.append('')
shape=root/'production'/'task_pendant_shape.tscn'
shape.write_text('\n'.join([f'[gd_scene load_steps={len(refs)+len(mats)+1} format=3]','',*refs,'',*resources,'[node name="OriginalTaskPendantGeometry" type="Node3D"]','',*instances]))
print(json.dumps({'native_shape_nodes':len(parts),'editable_plaintext_obj_files':len(refs),'materials':len(mats),'triangles':sum(len(p[4])//3 for p in parts.values()),'bytes_in_obj':sum(p.stat().st_size for p in meshes_dir.glob('*.obj')),'bounds_m':[[min(v[j] for p in parts.values() for v in p[1]),max(v[j] for p in parts.values() for v in p[1])] for j in range(3)]}))
