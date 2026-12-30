"""Original static designed seating and wall-mounted counter. Full editable source geometry; shared exact Sella wood face/endcut and existing Linton laminate. No real load/design engineering, appliances, plumbing, operations."""
from pathlib import Path
import os,hashlib,importlib.util,json,numpy as np,warnings,collections,math
from scipy.spatial import ConvexHull
D=Path(__file__).resolve().parents[1];assets=D.parents[2]/'assets';pins=json.load(open(D/'author/source-pins.json'));assert json.load(open(D/'proof/actual-original-native-wall-preflight.json'))['passed']
hp=Path(os.environ['COUNTER_WOOD_HELPER']);bb=hp.read_bytes();assert len(bb)==pins['shared_helper']['bytes'] and hashlib.sha256(bb).hexdigest()==pins['shared_helper']['sha256']
sp=importlib.util.spec_from_file_location('exact_sella_original',hp);h=importlib.util.module_from_spec(sp);sp.loader.exec_module(h);warnings.filterwarnings('ignore',category=DeprecationWarning)
oldmake=h.make
def rebuild_rings(c,rings,cap_lo,cap_hi):
 V=np.asarray([v for r in rings for v in r]+[cap_lo,cap_hi],float);n=len(rings[0]);k=len(rings);F=[];a=len(V)-2;b=len(V)-1
 for i in range(n):F.append([a,(i+1)%n,i])
 for r in range(k-1):
  for i in range(n):
   j=(i+1)%n;F.extend([[r*n+i,r*n+j,(r+1)*n+j],[r*n+i,(r+1)*n+j,(r+1)*n+i]])
 for i in range(n):F.append([b,(k-1)*n+i,(k-1)*n+(i+1)%n])
 f=np.asarray(F);vol=np.einsum('ij,ij->i',V[f[:,0]],np.cross(V[f[:,1]],V[f[:,2]])).sum()/6
 if vol<0:f=f[:,::-1];vol=-vol
 nor=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]);areas=np.linalg.norm(nor,axis=1);assert areas.min()>1e-11;nr=nor/areas[:,None];adj=collections.defaultdict(list);edges=collections.defaultdict(list)
 for i,t in enumerate(f):
  for v in t:adj[v].append(i)
  for x,y in zip(t,np.roll(t,-1)):edges[tuple(sorted((x,y)))].append(x<y)
 assert vol>1e-10 and all(len(x)==2 and x[0]!=x[1]for x in edges.values())and len(V)-len(edges)+len(f)==2
 return V,f,nr,adj,{'component':c['name'],'role':c['role'],'triangles':len(f),'vertices':len(V),'component_bounds':[V.min(0).tolist(),V.max(0).tolist()],'volume_m3':float(vol),'closed_edges':len(edges),'Euler':2}
def leg_center(y):return .180+(.078-.180)*y/.716
def leg_half(y):return .021+(.024-.021)*y/.716
def make(c,lod):
 if c['kind']=='dish':
  # Deliberately concave physical carved sitting surface; no paint-only profile.
  n=48 if lod=='Near'else 24;phi=np.arange(n)*2*np.pi/n
  profile=[(.145,.716),(.171,.717),(.185,.722),(.193,.738),(.192,.749),(.182,.761),(.168,.763),(.120,.755),(.070,.750)]
  rings=[np.stack([r*np.cos(phi),np.full(n,y),r*np.sin(phi)],axis=1)for r,y in profile]
  return rebuild_rings(c,rings,(0,.716,0),(0,.748,0))
 if c['kind']=='splayed':
  sx,sz=c['sign'];rings=[]
  for y,b in [(0.,.0012),(.0012,0),(.7148,0),(.716,.0012)]:
   r=leg_half(y)-b;out=h.outline_rect(r,r,max(.0024-b,.0012),4 if lod=='Near'else 2)
   rings.append(np.stack([out[:,0]+sx*leg_center(y),np.full(len(out),y),out[:,1]+sz*leg_center(y)],axis=1))
  return rebuild_rings(c,rings,(sx*leg_center(0),0,sz*leg_center(0)),(sx*leg_center(.716),.716,sz*leg_center(.716)))
 return oldmake(c,lod)
h.make=make
def init(n,purpose,lod):return {'name':n,'purpose':purpose,'components':[],'joins':[],'collision':[],'lod':lod}
def board(p,n,c,s,ax,g,r=.003,b=.001,role='wood'):
 p['components'].append(h.rect(n,c,s,ax,g,r,b,role));return n
def poly(p,n,pts,ax,center,thick,grain,b=.001):
 p['components'].append(h.poly(n,pts,ax,center,thick,grain,b,'wood'));return n
def join(p,a,b,axis):p['joins'].append({'a':a,'b':b,'expected_butt_axis':axis})
stool=init('BramwickCarvedHighPrepStool','Original high wooden prep/bar stool: true smoothly carved concave round seat, four separate tapered/compound-splayed legs and four individually jointed foot rails at alternating levels, physically separated foot datum. Static decoration only, no sitting interaction or real furniture load design.',5.5)
stool['components'].append({'name':'CarvedDishSeat','kind':'dish','role':'wood','grain':0,'axis':1})
for sx,nx in [(-1,'L'),(1,'R')]:
 for sz,nz in [(-1,'B'),(1,'F')]:
  n='Leg'+nx+nz;stool['components'].append({'name':n,'kind':'splayed','role':'wood','grain':1,'axis':1,'sign':[sx,sz]});join(stool,n,'CarvedDishSeat',1)
for s,z in [('B',-1),('F',1)]:
 y=.23;lo=y-.020;hi=y+.020;outer=lambda v:leg_center(v)-leg_half(v)
 q=[[-outer(lo),lo],[outer(lo),lo],[outer(hi),hi],[-outer(hi),hi]]
 n=poly(stool,'LongFootRail'+s,q,2,z*leg_center(y),.030,0,.0007)
 for t in ['L','R']:join(stool,n,'Leg'+t+s,0)
for s,x in [('L',-1),('R',1)]:
 y=.29;lo=y-.020;hi=y+.020;outer=lambda v:leg_center(v)-leg_half(v)
 q=[[lo,-outer(lo)],[hi,-outer(hi)],[hi,outer(hi)],[lo,outer(lo)]]
 n=poly(stool,'CrossFootRail'+s,q,0,x*leg_center(y),.030,2,.0007)
 for t in ['B','F']:join(stool,n,'Leg'+s+t,2)
stool.update({'receiver_mode':'floor','receiver_position':[0,.61],'sole_points':[[sx*.18+dx,sz*.18+dz]for sx in [-1,1]for sz in [-1,1]for dx in [-.012,0,.012]for dz in [-.012,0,.012]],'receiver_policy':{'native_foot_abs_m':.00015,'actual_visual_foot_max_gap_m':.0008,'actual_penetration_max_m':.0004,'negative_lift_m':.005}})
wall=init('FallowmereWallBreakfastCounter','Original narrow wall-hung single domestic breakfast/worktop slab with separate wood substrate and thin laminate face, three independently shaped fitted decorative corbels/pads, broad ledger and separate shallow rear return. Open underneath; no plumbing/appliance or real wall installation/load design.',6.5)
for s,x in [('L',-.42),('M',0),('R',.42)]:
 pad=board(wall,'WallPad'+s,(x,.685,.018),(.075,.270,.036),2,1,.004,.0013)
 n=poly(wall,'FormedCorbel'+s,[[.57,.036],[.57,.058],[.797,.455],[.86,.455],[.86,.036]],0,x,.048,1,.001)
 join(wall,pad,n,2)
board(wall,'RearLedger',(0,.84,.018),(1.080,.040,.036),2,0,.004,.0012)
for s in ['L','M','R']:join(wall,'WallPad'+s,'RearLedger',1);join(wall,'RearLedger','FormedCorbel'+s,2)
board(wall,'SlabSubstrate',(0,.88,.245),(1.120,.040,.490),1,0,.009,.0018)
join(wall,'RearLedger','SlabSubstrate',1)
for s in ['L','M','R']:join(wall,'FormedCorbel'+s,'SlabSubstrate',1)
board(wall,'SlabLaminate',(0,.9015,.245),(1.120,.003,.490),1,0,.009,.00045,'laminate');join(wall,'SlabSubstrate','SlabLaminate',1)
board(wall,'RearUpstandWood',(0,.926,.0125),(1.106,.046,.025),2,0,.004,.001);join(wall,'SlabLaminate','RearUpstandWood',1)
board(wall,'RearUpstandLaminate',(0,.9505,.0125),(1.106,.003,.025),1,0,.004,.00045,'laminate');join(wall,'RearUpstandWood','RearUpstandLaminate',1)
wall.update({'receiver_mode':'wall','receiver_position':[1.,0.,.15],'mount_points':[[x+dx,y]for x in [-.42,0,.42]for dx in [-.022,0,.022]for y in [.60,.685,.77]]+[[x,y]for x in [-.45,0,.45]for y in [.835,.845,.88,.926]],'receiver_policy':{'actual_wall_abs_m':.00015,'negative_away_m':.005}})
def laminate(asset,p,lod):
 target=h.HOST/'Map001/Props'/asset/'meshes'/f'SM_{p["name"]}_laminate_{lod}.obj';target.parent.mkdir(parents=True,exist_ok=True)
 V=[];N=[];U=[];F=[];rows=[]
 for c in [c for c in p['components']if c['role']=='laminate']:
  v,f,n,adj,rec=h.make(c,lod);base=len(V);V.extend(v);tmp=[]
  for j,t in enumerate(f):
   ax=int(np.argmax(abs(n[j])));rem=[q for q in range(3)if q!=ax];corn=[]
   for i in t:
    vv=v[i];uv=vv[rem]/.48;ns=n[adj[i]];sm=ns[(ns@n[j])>.82].sum(0);sm/=np.linalg.norm(sm);U.append(tuple(uv));N.append(tuple(sm));corn.append((base+int(i)+1,len(U),len(N)))
   assert abs(np.cross(np.array(U[-2])-U[-3],np.array(U[-1])-U[-3]))>1e-12;tmp.append(corn)
  F.append((c['name'],tmp));rows.append(rec)
 fmt=lambda q:' '.join(f'{v:.7f}'for v in q)
 with target.open('w')as out:
  out.write('# Original existing Linton laminate .48m metric PBR projection, actual authored cap.\n')
  for v in V:out.write('v '+fmt(v)+'\n')
  for u in U:out.write('vt '+fmt(u)+'\n')
  for n in N:out.write('vn '+fmt(n)+'\n')
  for g,faces in F:
   out.write('# component: '+g+'\n')
   for face in faces:out.write('f '+' '.join('/'.join(map(str,c))for c in face)+'\n')
 return {'asset_id':asset,'lod':lod,'role':'laminate','file':str(target.relative_to(h.HOST)),'triangles':sum(len(f)for _,f in F),'components':rows,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
def scene(asset,p,roles):
 target=h.HOST/'Map001/Props'/asset/(asset+'.tscn')
 out=[f'[gd_scene load_steps={1+len(roles)*3+len(p["components"])} format=3]']
 for role in roles:
  mat='../C-TABLE-003/MAT_SellaWood.tres'if role=='wood'else '../C-TABLE-006/materials/MAT_Linton_laminate.tres';out.append(f'[ext_resource type="Material" path="{mat}" id="m_{role}"]')
  for lod in ['Near','Far']:out.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{role}_{lod}.obj" id="{lod}_{role}"]')
 fmt=lambda v:','.join(f'{x:.7f}'for x in np.asarray(v).reshape(-1))
 for c in p['components']:
  v,f,*_=h.make(c,'Far');n=c['name']
  if c['kind']=='dish':
   data=v[f].reshape(-1,3);typ='ConcavePolygonShape3D';out += [f'[sub_resource type="{typ}" id="{n}Proxy"]','backface_collision = true','data = PackedVector3Array('+fmt(data)+')'];p['collision'].append({'name':n+'Proxy','type':typ,'points':data.tolist(),'closed_actual_source_far_triangles':len(f)})
  else:
   points=v[ConvexHull(v).vertices];typ='ConvexPolygonShape3D';out += [f'[sub_resource type="{typ}" id="{n}Proxy"]','points = PackedVector3Array('+fmt(points)+')'];p['collision'].append({'name':n+'Proxy','type':typ,'points':points.tolist(),'source_far_geometry_hull':True})
 out += [f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{asset}"','metadata/approval = "Original source-native static draft; actual optical, performance, game and integration held."','metadata/baseline_candidate_only = true','metadata/integrated = false']
 for lod in ['Near','Far']:
  for role in roles:
   out += [f'[node name="{lod}_{role}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{lod}_{role}")',f'material_override = ExtResource("m_{role}")',f'visibility_range_end = {p["lod"] if lod=="Near"else 38.}']
   if lod=='Far':out.append(f'visibility_range_begin = {p["lod"]}')
 out += ['[node name="StaticFurnitureProxy" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
 for c in p['collision']:out += [f'[node name="{c["name"]}" type="CollisionShape3D" parent="StaticFurnitureProxy"]',f'shape = SubResource("{c["name"]}")']
 target.write_text('\n'.join(out)+'\n');return target
results=[]
for aid,p,roles in [('C-CHAIR-006',stool,['wood']),('C-KITCHEN_COUNTER-004',wall,['wood','laminate'])]:
 dest=assets/'02'/aid/'r1-native-draft';h.HOST=dest/'production';h.HOST.mkdir(parents=True,exist_ok=True);(dest/'author').mkdir(exist_ok=True);(dest/'proof').mkdir(exist_ok=True)
 rs=[]
 for t in ['Near','Far']:
  rs.append(h.write_mesh(aid,p,t,'wood'))
  if 'laminate'in roles:rs.append(laminate(aid,p,t))
 f=scene(aid,p,roles)
 for r in rs:
  q=h.HOST/r['file'];v=[];fs=[];g={};n=None
  for line in q.read_text().splitlines():
   if line.startswith('v '):v.append(list(map(float,line.split()[1:4])))
   elif line.startswith('# component: '):n=line[13:];g[n]=[]
   elif line.startswith('f '):t=[int(x.split('/')[0])-1 for x in line.split()[1:]];fs.append(t);g[n].append(t)
  V=np.array(v);r['actual_serialized_component_bounds']={k:[V[np.unique(x)].min(0).tolist(),V[np.unique(x)].max(0).tolist()]for k,x in g.items()};r['actual_serialized_complete_bounds']=[V.min(0).tolist(),V.max(0).tolist()];r['serialized_source_triangles']=len(fs)
 cfg={'asset_id':aid,'source_profile':p,'actual_source_meshes':rs,'runtime_scene_path':str(f.relative_to(h.HOST)),'source_scene_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'receiver_mode':p['receiver_mode'],'receiver_position':p['receiver_position'],'receiver_policy':p['receiver_policy'],'roles':roles}
 (dest/'author/layout.json').write_text(json.dumps(cfg,indent=2)+'\n');results.append(cfg);print(aid,len(p['components']),len(p['joins']),[(r['lod'],r['role'],r['triangles'],r['bytes'])for r in rs])
(D/'proof/authored-two-distinct-source.json').write_text(json.dumps({'scope':'Two original separate physically styled static decorative assets; actual wall receiver preflight passed. Source-first native candidates, actual independent native validation follows.','assets':results},indent=2)+'\n')
