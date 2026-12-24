#!/usr/bin/env python3
"""Original square ceiling tile lighting visual prop. All geometry comes from editable
profiles in metres, no physical electrical design; emits ordinary Wavefront and TSCN."""
from pathlib import Path
import collections, json, math
root=Path(__file__).resolve().parents[1]
meshes_dir=root/'production'/'meshes'
meshes_dir.mkdir(exist_ok=True,parents=True)
mats=[
 ('Warm grey baked powder-enamel steel',(.42,.437,.412),.12,.49),
 ('Recessed dark polyurethane seal',(.042,.047,.041),0,.79),
 ('Warm neutral opal louver optic',(.68,.667,.587),0,.36),
 ('Soft anodised divider return',(.25,.267,.259),.48,.46),
 ('Satin nickel retaining cap',(.27,.28,.255),.69,.39),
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
# Each octagon is traversed CCW in x,z viewed along local downward (-Y) axis.
# Chamfered corner and layered edge relief are physically authored, not normal-only.
def ring(w,d,c,t,x=0,z=0):
    a=w/2;b=d/2
    rz=[(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
    return [(x+xx,-t,z+zz) for xx,zz in rz]
def rect_loft(p,profile,x=0,z=0,closed=False):
    rings=[ring(w,d,c,t,x,z) for w,d,c,t in profile]
    for i in range(len(rings) if closed else len(rings)-1):
        a,b=rings[i],rings[(i+1)%len(rings)]
        for j in range(8):
            k=(j+1)%8;face(p,[a[j],a[k],b[k],b[j]])
    if not closed:face(p,rings[0][::-1]);face(p,rings[-1])
# Planar outer seating gasket deliberately exactly local y=0. Frame is a thin,
# original external visible studio/lobby tile, not a ceiling cut or routing system.
rect_loft(part('01_Flush_Seat_Seal',1),[(.568,.568,.012,0),(.574,.574,.013,.0016),(.574,.574,.013,.004),(.569,.569,.012,.006)])
rect_loft(part('02_Pressed_Low_Profile_Body',0),[(.568,.568,.012,.0055),(.585,.585,.014,.008),(.592,.592,.016,.012),(.596,.596,.018,.017),(.596,.596,.018,.031),(.591,.591,.017,.035),(.580,.580,.015,.039)])
# Solid annular folded outer lip returns, physical exposed step/gasket at aperture.
rect_loft(part('03_Outer_Folded_Return',0),[(.585,.585,.016,.031),(.598,.598,.018,.035),(.600,.600,.019,.043),(.595,.595,.018,.051),(.586,.586,.017,.054),(.553,.553,.015,.054),(.547,.547,.015,.049),(.550,.550,.015,.041)],closed=True)
rect_loft(part('04_Recessed_Optic_Perimeter',1),[(.552,.552,.015,.042),(.556,.556,.016,.045),(.551,.551,.015,.049),(.535,.535,.014,.049),(.535,.535,.014,.045),(.548,.548,.015,.041)],closed=True)
# Crossed divider, not a cross-over with coplanar conflicting faces: the second
# return spans the two leaf segments and ends into the primary divider channel.
divider=part('05_Central_Divider_Returns',3)
rect_loft(divider,[(.023,.548,.002,.038),(.025,.548,.002,.042),(.021,.548,.002,.048),(.016,.548,.002,.051)])
for xx in [-.141,.141]:
    rect_loft(divider,[(.266,.020,.002,.038),(.266,.023,.002,.042),(.266,.019,.002,.048),(.266,.014,.002,.051)],x=xx,z=0)
# Full native optical panels: 4 separate, shallow chamfered fields, overlapping
# only the dark hidden perimeter gasket. Visible narrow shadow recess.
for j,(x,z) in enumerate([(-.139,-.139),(.139,-.139),(-.139,.139),(.139,.139)]):
    op=part(f'{6+j:02d}_Optical_Field',2)
    rect_loft(op,[(.266,.266,.008,.037),(.266,.266,.008,.040),(.260,.260,.008,.046),(.254,.254,.008,.048)],x=x,z=z)
    # Seven physical shallow prismatic ribs; true geometric crest at .049m
    # inside the .054m outer collar. Their lower profiles remain welded on each
    # independent closed component; no noise field or invented texture detail.
    for n in range(-3,4):
        xx=x+n*.029
        rect_loft(op,[(.0036,.238,.001,.0477),(.0040,.238,.0011,.0482),(.0030,.238,.001,.049),(.0016,.238,.0007,.04915)],x=xx,z=z)
# Small visible corner keepers. Purely stylized cap surfaces, no hardware specs.
keepers=part('10_Recessed_Retaining_Caps',4)
for x,z in [(-.281,-.281),(.281,-.281),(-.281,.281),(.281,.281)]:
    rect_loft(keepers,[(.0055,.0055,.0018,.0515),(.0065,.0065,.002,.053),(.0055,.0055,.0018,.0544)],x=x,z=z)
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
    lines=['# O-ILIGHT-003 R1 | original parametric source | metres; Y up, -Z forward', 'o '+label]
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
    if label.startswith('Warm neutral opal'):
        resources+=['emission_enabled = true','emission = Color('+cv([linear_to_srgb(v) for v in (.35,.33,.27)])+', 1)','emission_energy_multiplier = 1.0']
    resources.append('')
shape=root/'production'/'tile_louver_shape.tscn'
shape.write_text('\n'.join([f'[gd_scene load_steps={len(refs)+len(mats)+1} format=3]','',*refs,'',*resources,'[node name="OriginalTileLouverGeometry" type="Node3D"]','',*instances]))
print(json.dumps({'native_shape_nodes':len(parts),'editable_plaintext_obj_files':len(refs),'materials':len(mats),'triangles':sum(len(p[4])//3 for p in parts.values()),'bytes_in_obj':sum(p.stat().st_size for p in meshes_dir.glob('*.obj')),'bounds_m':[[min(v[j] for p in parts.values() for v in p[1]),max(v[j] for p in parts.values() for v in p[1])] for j in range(3)]}))
