#!/usr/bin/env python3
"""Original exterior storefront lighting visual prop. Real geometric detail in metric
plain-text OBJ and native Godot materials; no actual electrical components or fixtures claimed."""
from pathlib import Path
import collections, json, math
root=Path(__file__).resolve().parents[1]
meshes_dir=root/'production'/'meshes'
meshes_dir.mkdir(exist_ok=True,parents=True)
mats=[
 ('Dark grey-green exterior enamel',(.075,.102,.092),.12,.49),
 ('Charcoal rear seal',(.039,.042,.038),0,.80),
 ('Cream underside enamel',(.52,.507,.431),.02,.40),
 ('Frosted soft neutral optic',(.66,.637,.548),0,.39),
 ('Satin nickel cap fastener',(.23,.24,.22),.69,.42)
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
# Purpose-designed static visual rosette. Rear contact plane exactly z=0.
loft(part('01_Wall_Seat_Seal',1),[(.063,.063,0),(.066,.066,.0015),(.066,.066,.004),(.064,.064,.005)],n=32)
loft(part('02_Profiled_Cast_Rosette',0),[(.062,.062,.0045),(.069,.069,.007),(.071,.071,.013),(.069,.069,.019),(.064,.064,.024),(.055,.055,.027),(.040,.040,.0285),(.026,.026,.031),(.022,.022,.036)],n=32)
# A smoothly swept original visual gooseneck. Bent form is represented only as
# external surface art; no wiring, real-world load, dimensions or operation claim.
def bez(a,b,c,d,t):
    q=1-t;return tuple(q**3*a[i]+3*q*q*t*b[i]+3*q*t*t*c[i]+t**3*d[i] for i in range(3))
def unit(v):
    size=math.sqrt(sum(a*a for a in v));return [a/size for a in v]
segments=[((0,0,.031),(0,0,.105),(0,.060,.105),(0,.098,.178)),
          ((0,.098,.178),(0,.136,.251),(0,.139,.325),(0,.128,.365)),
          ((0,.128,.365),(0,.113,.402),(0,.067,.421),(0,.039,.421))]
path=[]
for bez_i,control in enumerate(segments):
    for j in range(8):
        if bez_i and j==0:continue
        path.append(bez(*control,j/7.))
p=part('03_Smooth_Decorative_Arm',0)
N=18;r=.0142;rings=[];normals=[]
for i,c in enumerate(path):
    t=unit(sub(path[min(len(path)-1,i+1)],path[max(0,i-1)]));v=unit(cross(t,[1,0,0]))
    normals.append([(math.cos(2*math.pi*j/N),v[1]*math.sin(2*math.pi*j/N),v[2]*math.sin(2*math.pi*j/N)) for j in range(N)])
    rings.append([tuple(c[k]+r*nn[k] for k in range(3)) for nn in normals[-1]])
# Closed end faces plus continuous circumferential vertex normals along bent tube.
face(p,rings[0][::-1]);face(p,rings[-1])
for i in range(len(rings)-1):
    for j in range(N):
        k=(j+1)%N;start=len(p[1])
        p[1].extend([rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]])
        p[2].extend([normals[i][j],normals[i][k],normals[i+1][k],normals[i+1][j]])
        p[3].extend([(j/N,i/(len(rings)-1)),((j+1)/N,i/(len(rings)-1)),((j+1)/N,(i+1)/(len(rings)-1)),(j/N,(i+1)/(len(rings)-1))])
        p[4].extend([start,start+1,start+2,start,start+2,start+3])
# Lathe from local XY/+Z into world XZ/−Y, +90 degrees about X, determinant +1.
def downloft(p,profile,n=36,closed_ring=False,soft=True):
    q=[p[0],[],[],[],[]]
    loft(q,[(ra,ra,t) for ra,t in profile],n=n,closed_ring=closed_ring,soft=soft)
    offset=len(p[1]);p[1].extend((x,-t,y+.421) for x,y,t in q[1])
    p[2].extend((x,-z,y) for x,y,z in q[2]);p[3].extend(q[3])
    p[4].extend(offset+i for i in q[4])
# Top collar and hollow spun shade. Outer profile broadens to its rolled lip.
downloft(part('04_Seated_Top_Collar',0),[(.019,-.042),(.024,-.039),(.029,-.027),(.028,-.011),(.025,-.005),(.024,.010)],n=32)
outer=[(.024,-.011),(.034,-.009),(.047,.004),(.068,.022),(.094,.047),(.120,.066),(.141,.083),(.152,.094),(.154,.099),(.154,.103),(.150,.107),(.144,.108),(.141,.102),(.126,.086),(.103,.068),(.081,.048),(.056,.021),(.039,.005),(.028,-.004)]
downloft(part('05_Spun_Rolled_Rim_Outer_Hood',0),outer,n=36,closed_ring=True)
# Recessed inner light enamel lining with tiny intentional separation from the
# darker rim. A closed thin curved annular shell (no coincident outer surface).
inside=[(.029,.004),(.039,.016),(.057,.036),(.080,.058),(.102,.077),(.125,.095),(.135,.100),(.135,.097),(.123,.091),(.100,.074),(.078,.055),(.055,.033),(.037,.014),(.029,.001)]
reflector=part('06_Cream_Recessed_Reflector',2)
downloft(reflector,inside,n=32,closed_ring=True)
# R2: original annular inner reflector had locally consistent faces but negative
# global signed volume. Preserve every generated position, UV and triangle incidence;
# reverse only this closed part's actual triangle orders and normals. All other parts
# and the complete native light/material scene remain byte-identical.
reflector[2]=[[-x for x in normal] for normal in reflector[2]]
for i in range(0,len(reflector[4]),3):
    reflector[4][i+1],reflector[4][i+2]=reflector[4][i+2],reflector[4][i+1]
# Continuous frosted domed optic visibly inset inside the actual roll.
downloft(part('07_Recessed_Frosted_Optic',3),[(.046,.041),(.051,.044),(.052,.052),(.049,.059),(.040,.067),(.028,.073),(.014,.076),(.005,.077)],n=32)
cap=part('08_Seat_Cap_Heads',4)
for yy in (-.044,.044):
    loft(cap,[(.006,.006,.024),(.007,.007,.027),(.006,.006,.031),(.0045,.0045,.033)],n=16,cy=yy)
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
    lines=['# O-ELIGHT-003 R1 | original parametric source | metres; Y up, -Z forward', 'o '+label]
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
        resources+=['emission_enabled = true','emission = Color('+cv([linear_to_srgb(v) for v in (.40,.35,.27)])+', 1)','emission_energy_multiplier = 1.0']
    resources.append('')
shape=root/'production'/'storefront_shield_shape.tscn'
shape.write_text('\n'.join([f'[gd_scene load_steps={len(refs)+len(mats)+1} format=3]','',*refs,'',*resources,'[node name="OriginalStorefrontShieldGeometry" type="Node3D"]','',*instances]))
print(json.dumps({'native_shape_nodes':len(parts),'editable_plaintext_obj_files':len(refs),'materials':len(mats),'triangles':sum(len(p[4])//3 for p in parts.values()),'bytes_in_obj':sum(p.stat().st_size for p in meshes_dir.glob('*.obj')),'bounds_m':[[min(v[j] for p in parts.values() for v in p[1]),max(v[j] for p in parts.values() for v in p[1])] for j in range(3)]}))
