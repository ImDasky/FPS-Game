"""Original native under-shelf visual batten; modeled folded enclosure, molded returns, contoured diffuser and undercut releases. Units below are mm before OBJ export in metres. No working hardware designs."""
from pathlib import Path
import numpy as np,math,json,hashlib,re
from collections import defaultdict,Counter
r=Path(__file__).resolve().parents[1];out=r/'production/meshes';out.mkdir(exist_ok=True,parents=True)
def cross2(a,b):return a[0]*b[1]-a[1]*b[0]
def ear(poly):
 a=list(range(len(poly)));f=[]
 while len(a)>3:
  for z,b in enumerate(a):
   aa=a[z-1];c=a[(z+1)%len(a)];qa,qb,qc=poly[aa],poly[b],poly[c]
   if cross2(qb-qa,qc-qb)<1.e-8:continue
   if any(min(cross2(qb-qa,poly[p]-qa),cross2(qc-qb,poly[p]-qb),cross2(qa-qc,poly[p]-qc))>=-1.e-9 for p in a if p not in (aa,b,c)):continue
   f.append((aa,b,c));a.pop(z);break
  else:raise AssertionError(('non simple profile',len(a)))
 return f+[tuple(a)]
def unit(v):return v/np.linalg.norm(v)
def solid(name,profile,xl,xr,scale=[1.,1.],smooth_deg=35,uv64=False,loft=None):
 p=np.asarray(profile,dtype=float);y,z=p.T
 if np.sum(y*np.roll(z,-1)-z*np.roll(y,-1))<0:p=p[::-1]
 assert xl<xr;nst=len(p);n=np.array([unit(np.array([0,b[1]-a[1],a[0]-b[0]]))for a,b in zip(p,np.roll(p,-1,axis=0))])
 cp=(p.min(0)+p.max(0))*.5;loops=loft or [(xl,scale[0]),(xr,scale[1])]
 v=np.vstack([np.column_stack([np.full(nst,x),cp+(p-cp)*ss]) for x,ss in loops]);tris=[];normals=[];uvs=[]
 factor=.001/(.064 if uv64 else 1.)
 for ti,ring,sign in [(ear(p),0,-1),(ear(p),len(loops)-1,1)]:
  for t in ti:
   ids=[ring*nst+j for j in (t if sign==1 else t[::-1])];tris.append(ids);normals.append([[sign,0,0]]*3);uvs.append([(v[i,1]*factor,v[i,2]*factor*sign)for i in ids])
 arc=np.r_[0.,np.cumsum(np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1))]
 def viable(a,b):
  return a@b>=np.cos(np.deg2rad(smooth_deg))
 for k in range(len(loops)-1):
  for j in range(nst):
   j2=(j+1)%nst;ni=n[j];nl=n[(j-1)%nst];nr=n[j2]
   # Mild taper blends only in the longitudinal direction, no smoothing around abrupt return folds.
   a=k*nst+j;b=k*nst+j2;c=(k+1)*nst+j2;d=(k+1)*nst+j
   face_n=unit(np.cross(v[b]-v[a],v[d]-v[a]));xpart=face_n[0]
   u0=unit(ni+nl) if viable(ni,nl) else ni;u1=unit(ni+nr) if viable(ni,nr) else ni
   u0=unit(np.array([xpart,*u0[1:]]));u1=unit(np.array([xpart,*u1[1:]]))
   for ids,no,scoords in [([a,b,c],[u0,u1,u1],[arc[j],arc[j+1],arc[j+1]]),([a,c,d],[u0,u1,u0],[arc[j],arc[j+1],arc[j]])]:
    tris.append(ids);normals.append(no);uvs.append([(v[i,0]*factor,-uv*factor) for i,uv in zip(ids,scoords)])
 t=np.array(tris);vv=v[t];areas=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]);vol=(vv[:,0]*np.cross(vv[:,1],vv[:,2])).sum()/6
 assert vol>0 and np.linalg.norm(areas,axis=1).min()>1e-8,(name,vol)
 edges=Counter(tuple(sorted(edge))for a,b,c in t for edge in [(a,b),(b,c),(c,a)]);assert set(edges.values())=={2}
 return {'name':name,'v':v,'t':t,'n':np.asarray(normals),'uv':np.asarray(uvs),'volume_mm3':vol}
def roundedrect(y,z,h,d,rad,n=3):
 # yz chart counterclockwise; keep flat straight spans and curved returns.
 pts=[]
 for cy,cz,start in [(y+h/2-rad,z+d/2-rad,0),(y-h/2+rad,z+d/2-rad,90),(y-h/2+rad,z-d/2+rad,180),(y+h/2-rad,z-d/2+rad,270)]:
  for a in np.linspace(start,start+90,n+1):a=np.deg2rad(a);pts.append([cy+rad*np.cos(a),cz+rad*np.sin(a)])
 return pts
def fmt(n):return ('%.8f'%n).rstrip('0').rstrip('.') if abs(n)>1e-12 else '0'
def groups(tier):
 near=tier=='Near'
 g=defaultdict(list);l=lambda slot,*args,**kw:g[slot].append(solid(*args,**kw))
 rail=[(-3.2,-21.1),(-3.2,20.),(-3.6,22.2),(-4.8,24.),(-6.7,24.8),(-28.4,24.8),(-30.9,24.05),(-32.55,22.75),(-33.10,20.95),(-32.65,19.15),(-31.40,17.75),(-29.45,17.08),(-28.35,17.1),(-28.15,18.72),(-29.45,19.05),(-30.34,20.02),(-30.48,21.0),(-29.90,21.99),(-28.36,22.56),(-7.1,22.56),(-5.9,21.84),(-5.6,20.23),(-5.6,-19.32),(-6.22,-20.44),(-7.25,-20.98),(-17.65,-20.98),(-19.02,-20.5),(-20.47,-19.30),(-21.09,-17.44),(-22.80,-17.69),(-22.50,-20.02),(-21.59,-21.92),(-19.84,-23.13),(-17.80,-23.68),(-6.8,-23.67),(-4.76,-23.05),(-3.68,-22.33)]
 if not near:rail=[rail[i] for i in (0,1,3,4,5,7,8,11,13,15,17,18,19,21,22,24,25,27,28,29,31,33,34,35)]
 l('01_PowderCarcass','continuous formed asymmetric rail',rail,-332.,332.,smooth_deg=42,uv64=True)
 cap=[(-3.48,-21.),(-3.48,19.9),(-4.7,23.5),(-7.1,24.54),(-28.8,24.54),(-31.25,23.9),(-32.8,21.82),(-32.9,20.17),(-32.0,17.55),(-29.0,9.0),(-26.25,-4.4),(-23.8,-14.0),(-22.75,-19.6),(-21.3,-22.2),(-18.33,-23.8),(-7.1,-23.8),(-4.7,-22.9)]
 if not near:cap=[cap[i]for i in (0,1,3,4,6,7,8,10,12,14,15)]
 for s in [-1,1]:
  x=sorted([s*332.,s*342.]);x0,x1=x;lo=[(x0,.965),(x0+.75,1),(x1-1.25,1),(x1,.92)]if s==1 else [(x0,.92),(x0+1.25,1),(x1-.75,1),(x1,.965)]
  if not near:lo=[(x0,.96),(x1,.96)]
  l('02_IvoryEndReturns','molded rolled cap '+str(s),cap,x0,x1,smooth_deg=38,loft=lo)
 # Two broad soles are the only geometry touching y=0. Below the real shelf, not an electrical installation instruction.
 for c in [-213.,213.]:
  l('03_SeatsSeals','flush mounting shoe '+str(c),roundedrect(-1.62,0.,3.24,27.,.55,3 if near else 1),c-25,c+25)
 # Receiver underside has moulded clamping lips. Gasket intentionally recessed rather than painted along a floating optic.
 for zz,yy in [(-17.5,-15.9),(16.9,-22.7)]:
  l('03_SeatsSeals','opal closed dark lip '+str(zz),roundedrect(yy,zz,3.4,3.9,.66,2 if near else 1),-330.,330.)
 # Physical underside: gently cambered, biased back 10 degrees; continuous rounded fine lenticules are exterior geometry.
 z=np.linspace(-16.3,16.3,133 if near else 13)
 def ysurf(z):return -17.7-.19*z-2.45*(1-(z/16.3)**2)-(.32*(.5+.5*np.cos((z+16.3)*np.pi*2/2.72)) if near else .15)
 prof=[(ysurf(a),a)for a in z]+[(ysurf(16.3)+1.70,16.85),(-17.8,16.75),(-11.35,-16.5),(ysurf(-16.3)+.7,-16.82)]
 l('04_OpalPrism','continuous curved optic diffuser',prof,-321.4,321.4,smooth_deg=54)
 # Sealed end closure tongues physically bridge the lens ends, not shading patches.
 for side in [-1,1]:
  x0,x1=sorted([side*321.4,side*332.]);lip=[(-16.2,-18.7),(-13.6,-17.2),(-18.75,17.9),(-23.1,19.1),(-25.4,17.6),(-24.5,8.1),(-18.95,-15.2)]
  l('02_IvoryEndReturns','recessed retaining tongue '+str(side),lip,x0,x1,smooth_deg=30)
  if near:
   # Flared folded release tab with dark pinched waist; situated on the intentional longitudinal front rail seat.
   p=[(-8.3,24.58),(-8.65,24.94),(-17.,25.76),(-18.1,26.68),(-19.6,26.87),(-20.7,26.47),(-21.4,25.74),(-21.2,25.18),(-20.6,24.81),(-19.55,25.2),(-18.7,25.24),(-17.4,24.75),(-9.4,23.92)]
   xa,xb=sorted([side*286.,side*300.]);l('05_SpringReleases','actual formed latch '+str(side),p,xa,xb,smooth_deg=44)
 return g
roles=['01_PowderCarcass','02_IvoryEndReturns','03_SeatsSeals','04_OpalPrism','05_SpringReleases'];metrics={};native=[]
for tier in ['Near','Far']:
 g=groups(tier);metrics[tier]={};native.append(f'[node name="{tier}" type="Node3D" parent="."]\n')
 for key,comps in g.items():
  lines=['# Editable original O-ILIGHT-005, metric, Godot Y-up / indexed UV and shading normals.'];vs=0;off=0;stats=[]
  for c in comps:
   name=c['name'].replace(' ','_');v=c['v']*.001;t=c['t'];n=c['n'];uv=c['uv'];lines+=['g '+name]
   for xyz in v:lines+=['v '+' '.join(map(fmt,xyz))]
   for row in uv.reshape(-1,2):lines+=['vt '+' '.join(map(fmt,row))]
   for row in n.reshape(-1,3):lines+=['vn '+' '.join(map(fmt,row))]
   for j,tri in enumerate(t):lines+=['f '+' '.join(str(vs+k+1)+'/'+str(off+j*3+i+1)+'/'+str(off+j*3+i+1)for i,k in enumerate(tri))]
   vs+=len(v);off+=3*len(t);stats+=[{'part':name,'tris':len(t),'vertices':len(v),'sealed_positive_volume_mm3':round(c['volume_mm3'],2)}]
  p=out/(tier+'_'+key+'.obj');p.write_text('\n'.join(lines)+'\n');metrics[tier][key]={'triangles':sum(q['tris']for q in stats),'components':stats,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
  mat=roles.index(key);mt=f'ExtResource("Powder")'if mat==0 else 'ExtResource("Mould")'if mat==1 else f'SubResource("M{mat}")'
  native += [f'[node name="{key}" type="MeshInstance3D" parent="{tier}"]',f'mesh = ExtResource("{tier}{mat}")','material_override = '+mt,'visibility_range_'+('end = 5.0'if tier=='Near'else'begin = 5.0'),'']
refs=[f'[ext_resource type="ArrayMesh" path="meshes/{tier}_{key}.obj" id="{tier}{roles.index(key)}"]' for tier,objs in metrics.items()for key in objs]
refs+=['[ext_resource type="Material" path="../../../03/K-PAINTED_SURFACE-004/production/MAT_URB_ArchitecturalPowder_UV0_004.tres" id="Powder"]','[ext_resource type="Material" path="../../../03/K-PLASTIC-003/production/MAT_URB_MouldLayIvory_003.tres" id="Mould"]']
def mat(k,name,metal,rough,albedo,extra=''):
 return f'[sub_resource type="StandardMaterial3D" id="M{k}"]\nresource_name = "{name}"\nmetallic = {metal}\nroughness = {rough}\nalbedo_color = Color({albedo},1)\n'+extra+'\n'
mats=[mat(2,'Shadowed resilient seat and lens gasket',0,.81,'.095,.101,.100'),mat(3,'Pressed warm opal with real lenticular face',0,.36,'.835,.824,.769','emission_enabled = true\nemission = Color(.84,.805,.687,1)\nemission_energy_multiplier = .46'),mat(4,'Satin retained spring, exposed only at latch',.78,.39,'.42,.425,.413')]
rt=['[node name="ShelfBatten005" type="Node3D"]','metadata/asset_id = "O-ILIGHT-005"','metadata/placement = "Origin at center of two upper mounting seats, Y-up; +Z room/front, -Z rear of shelf."','',*native,'[node name="BiasedShelfWash" type="AreaLight3D" parent="."]','position = Vector3(0,-0.0370,-0.0023)','rotation = Vector3(-1.35263,0,0)','light_color = Color(1,.947,.865,1)','light_energy = .56','light_specular = .49','shadow_enabled = false','light_cull_mask = 0','area_size = Vector2(0.565,0.014)','area_range = .94','area_attenuation = 1.35','area_normalize_energy = true','distance_fade_enabled = true','distance_fade_begin = 6.0','distance_fade_shadow = 4.0','distance_fade_length = 2.0','','[node name="OptionalQueryBody" type="StaticBody3D" parent="."]','collision_layer = 0','collision_mask = 0','[node name="Envelope" type="CollisionShape3D" parent="OptionalQueryBody"]','position = Vector3(0,-0.01655,0.00151)','shape = SubResource("envelope")','']
p=r/'production/O-ILIGHT-005.tscn';p.write_text('\n'.join([f'[gd_scene load_steps={len(refs)+5} format=3]','',*refs,'',*mats,'[sub_resource type="BoxShape3D" id="envelope"]','size = Vector3(.684,.0331,.05074)','',*rt]));(r/'evidence/authored-geometry.json').write_text(json.dumps(metrics,indent=2)+'\n');print({t:sum(o['triangles']for o in ob.values())for t,ob in metrics.items()})

# TSCN Variant numbers require a leading 0; normalize the original concise authored meter/color literals.
p.write_text(re.sub(r"(?<=[(,= -])\.(?=\d)", "0.", p.read_text()))
