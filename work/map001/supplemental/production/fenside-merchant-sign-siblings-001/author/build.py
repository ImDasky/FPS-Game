"""Two original fictional merchant native signs: projecting shield blade with actual double-sided raised DejaVu outline text, and freestanding rigid sloped A-frame with distinct typography. Exact existing Fenside guarded material. Nonfunctional decorative only, no traffic or real load/installation engineering."""
from pathlib import Path
import json,hashlib,os,importlib.util,numpy as np,collections,warnings
from scipy.spatial import ConvexHull
D=Path(__file__).resolve().parents[1];assets=D.parents[2]/'assets';pins=json.load(open(D/'author/source-pins.json'));assert json.load(open(D/'proof/actual-original-ridgemere-wall-preflight.json'))['passed']
hp=Path(os.environ['SIGN_SOLID_HELPER']);raw=hp.read_bytes();assert hashlib.sha256(raw).hexdigest()==pins['original_shared_solid_helper']['sha256'];sp=importlib.util.spec_from_file_location('exact_original_solid_helper',hp);h=importlib.util.module_from_spec(sp);sp.loader.exec_module(h);warnings.filterwarnings('ignore',category=DeprecationWarning)
raw=Path(os.environ['SIGN_FONT_GEOMETRY']).read_bytes();font=json.loads(raw);assert font['font_sha256']==pins['original_font']['sha256'];font_sha=hashlib.sha256(raw).hexdigest();rects=pins['guarded_role_rectangles']
def init(n,purpose,lod,mode):return {'name':n,'purpose':purpose,'components':[],'joins':[],'glyphs':[],'collision':[],'lod':lod,'mode':mode}
def board(p,n,c,s,ax,r=.003,b=.001,role='paint'):
 p['components'].append(h.rect(n,c,s,ax,0,r,b,role));return n
def poly(p,n,pts,ax,center,thick,b=.001,role='paint'):
 p['components'].append(h.poly(n,pts,ax,center,thick,1,b,role));return n
def join(p,a,b,axis):p['joins'].append({'a':a,'b':b,'axis':axis})
def txt(p,word,side,cy,height):p['glyphs'].append({'word':word,'side':side,'center_y':cy,'actual_cap_height_m':height,'physical_relief_m':.0035,'name':word+'_'+('SidePositive'if side==1 else'SideNegative')})
blade=init('MereBakesPhysicalShieldBlade','Original double-sided fictional merchant bakery projecting shield-shaped rigid board with independent returned face plates and raised closed original DejaVu metal words MERE / BAKES both faces, separate seated rear pad/rigid arm/brace and passive tabs. Not previous projecting district plaque; no actual installation/load or traffic function.',7.,'wall')
board(blade,'RearCompliantMountPad',(0,.125,.003),(.106,.250,.006),2,.009,.001,'pad')
board(blade,'Backplate',(0,.125,.019),(.106,.250,.026),2,.008,.0014);join(blade,'RearCompliantMountPad','Backplate',2)
board(blade,'RigidUpperArm',(0,.238,.296),(.052,.040,.528),1,.005,.0014);join(blade,'Backplate','RigidUpperArm',2)
poly(blade,'IndependentDecorativeBrace',[[.040,.032],[.070,.032],[.218,.311],[.218,.352]],0,0,.036,.0008);join(blade,'Backplate','IndependentDecorativeBrace',2);join(blade,'IndependentDecorativeBrace','RigidUpperArm',1)
shape=np.asarray([[-.220,.325],[-.160,.150],[-.110,.120],[.110,.120],[.160,.175],[.160,.475],[.110,.530],[-.110,.530],[-.160,.500]])
poly(blade,'ClosedShieldBladeBody',shape.tolist(),0,0.,.030,.0015)
for side in [-1,1]:
 tag='P'if side==1 else'N';center=np.asarray([-.018,.325]);q=center+(shape-center)*.91;poly(blade,'IndependentEnamelFace'+tag,q.tolist(),0,side*.018,.006,.0006);join(blade,'ClosedShieldBladeBody','IndependentEnamelFace'+tag,0)
 txt(blade,'MERE',side,.054,.065);txt(blade,'BAKES',side,-.052,.067)
for s,z in [('L',.22),('R',.43)]:
 n=board(blade,'StaticUpperHangTab'+s,(0,.189,z),(.028,.058,.032),0,.0025,.0008);join(blade,'ClosedShieldBladeBody',n,1);join(blade,'RigidUpperArm',n,1)
blade.update({'receiver_position':[.55,2.20,.25],'receiver_policy':{'uneven_original_wall_fit_abs_m':.001,'nominal_static_grade_abs_m':.0002,'wrong_away_m':.025},'mount_samples':[[x,y]for x in [-.035,0,.035]for y in [.025,.065,.105,.155,.205,.225]]})
a=init('FallowmereFreshLoavesRigidAFrame','Original freestanding ground-seated commercial advertisement A-frame with two actual separated sloped solid face panels, four genuinely sloped legs and independent rails/spacer bars, visible open underframe, raised original fictional FRESH / LOAVES both faces. Fixed decorative assembly, no working hinge, traffic or load engineering.',6.5,'floor')
def cleg(y):return .205+(.050-.205)*(y-.008)/(.860-.008)
for sx,st in [(-1,'L'),(1,'R')]:
 for sz,tag in [(-1,'B'),(1,'F')]:
  n='Leg'+st+tag;a['components'].append({'name':n,'kind':'splay','x':sx*.26,'side':sz,'role':'paint'})
  foot=board(a,'GroundShoe'+st+tag,(sx*.26,.004,sz*cleg(.008)),(.047,.008,.047),1,.005,.001,'pad');join(a,foot,n,1)
for sign,tag in [(-1,'B'),(1,'F')]:
 # Source rails actual sloped faces; along X between inward faces of separate legs.
 for pos,lo,hi in [('Lower',.270,.320),('Upper',.720,.770)]:
  pts=[[lo,sign*(cleg(lo)-.020)],[hi,sign*(cleg(hi)-.020)],[hi,sign*(cleg(hi)+.020)],[lo,sign*(cleg(lo)+.020)]]
  n=poly(a,tag+pos+'CrossRail',pts,0,0,.480,.0007)
  for side in ['L','R']:join(a,n,'Leg'+side+tag,0)
 pts=[[.245,sign*(cleg(.245)+.020)],[.795,sign*(cleg(.795)+.020)],[.795,sign*(cleg(.795)+.032)],[.245,sign*(cleg(.245)+.032)]]
 n=poly(a,'SlopedOriginalBoard'+tag,pts,0,0,.480,.0007)
 for pos in ['Lower','Upper']:join(a,tag+pos+'CrossRail',n,2)
 txt(a,'FRESH',sign,.630,.063);txt(a,'LOAVES',sign,.445,.058)
for s,x in [('L',-.26),('R',.26)]:
 inset=lambda y:cleg(y)-.020
 pts=[[.82,-inset(.82)],[.85,-inset(.85)],[.85,inset(.85)],[.82,inset(.82)]]
 n=poly(a,'RigidTopSpacer'+s,pts,0,x,.040,.0006)
 for t in ['B','F']:join(a,n,'Leg'+s+t,2)
a.update({'receiver_position':[1.62,.1,-.25],'receiver_policy_mm':[-2.2,.75],'receiver_native_nominal_grade_abs_m':.0002,'sole_points':[[sx*.26+dx,sz*cleg(.008)+dz]for sx in [-1,1]for sz in [-1,1]for dx in [-.013,0,.013]for dz in [-.013,0,.013]]})
def topology(V,F):
 v=np.asarray(V,float);f=np.asarray(F,int);vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 if vol<0:f=f[:,::-1];vol=-vol
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);areas=np.linalg.norm(n,axis=1);assert areas.min()>1e-13 and vol>1e-10
 n/=areas[:,None];ed=collections.defaultdict(list);adj=collections.defaultdict(list)
 for i,t in enumerate(f):
  for j in t:adj[j].append(i)
  for j,k in zip(t,np.roll(t,-1)):ed[tuple(sorted((j,k)))].append(j<k)
 assert all(len(x)==2 and x[0]!=x[1]for x in ed.values());return v,f,n,adj,{'vertices':len(v),'triangles':len(f),'closed_edges':len(ed),'Euler':len(v)-len(ed)+len(f),'unsigned_volume_m3':float(vol),'bounds_m':[v.min(0).tolist(),v.max(0).tolist()]}
def leg(c,t):
 ring=[]
 for y,b in [(.008,.0012),(.0092,0),(.8588,0),(.860,.0012)]:
  q=h.outline_rect(.020-b,.020-b,max(.0035-b,.0015),3 if t=='Near'else 2);ring.append(np.stack([q[:,0]+c['x'],np.full(len(q),y),q[:,1]+c['side']*cleg(y)],axis=1))
 N=len(ring[0]);V=np.concatenate(ring+[[[c['x'],.008,c['side']*cleg(.008)]],[[c['x'],.86,c['side']*cleg(.86)]]]);F=[];a=len(V)-2;b=len(V)-1
 for i in range(N):F.append([a,(i+1)%N,i])
 for j in range(3):
  for i in range(N):
   k=(i+1)%N;F.extend([[j*N+i,j*N+k,(j+1)*N+k],[j*N+i,(j+1)*N+k,(j+1)*N+i]])
 for i in range(N):F.append([b,3*N+i,3*N+(i+1)%N])
 return topology(V,F)
def glyph(c,t,mode):
 g=font['word_meshes'][t][c['word']];v=np.asarray(g['vertices'],float);f=np.asarray(g['triangles'],int);lo=v.min(0);hi=v.max(0);vxy=(v[:,:2]-(lo[:2]+hi[:2])/2)*c['actual_cap_height_m']/(hi[1]-lo[1]);dep=(v[:,2]-lo[2])/(hi[2]-lo[2])*c['physical_relief_m'];y=c['center_y']+vxy[:,1];side=c['side'];u=vxy[:,0]
 # Mirror in local screen-horizontal axis for each outward readable face.
 if mode=='wall':V=np.stack([side*(.021+dep),y,.325-side*u],axis=1)
 else:V=np.stack([side*u,y,side*(np.asarray([cleg(x)for x in y])+.032+dep)],axis=1)
 v,f,n,adj,r=topology(V,f);r.update({'part':'physical_word','original_word':c['word'],'actual_glyph_component_count':g['actual_component_count'],'font_source_geometry_sha256':font_sha})
 samples=[]
 for ids in g['actual_letter_component_vertex_groups']:
  mask=np.isin(f,ids).all(1)&(dep[f].max(1)<.0000002);choices=np.flatnonzero(mask);assert len(choices)>0,(c['word'],t,ids[0])
  tri=v[f[choices]];area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1);choose=choices[int(area.argmax())];samples.append(v[f[choose]].mean(0).tolist())
 r['actual_glyph_back_cap_mating_samples_m']=samples;return v,f,n,adj,r
def regular(c,t):
 if c['kind']=='splay':return leg(c,t)
 v,f,n,adj,r=h.make(c,t);r['bounds_m']=[v.min(0).tolist(),v.max(0).tolist()];return v,f,n,adj,r
def write(asset,p,t,out):
 V=[];F=[];uvs={};norms={};rows=[];geoms={}
 for c in p['components']+[dict(q,role='letter',kind='glyph')for q in p['glyphs']]:
  v,f,n,adj,r=glyph(c,t,p['mode'])if c['kind']=='glyph'else regular(c,t);name=c['name'];role=c['role'];r['component']=name;r['role']=role;lo=v.min(0);extent=np.maximum(v.max(0)-lo,1e-9);base=len(V);V.extend(v);geoms[name]=v;st=len(F);bad=0
  for i,face in enumerate(f):
   ax=int(np.argmax(abs(n[i])));rem=[q for q in range(3)if q!=ax];corners=[];vals=[]
   for j in face:
    d=(v[j]-lo)/extent;u0,u1,v0,v1=rects[role];uv=(u0+(u1-u0)*d[rem[0]],v0+(v1-v0)*d[rem[1]]);vals.append(uv);ns=n[adj[j]];sm=ns[(ns@n[i])>.82].sum(0);sm/=np.linalg.norm(sm);nn=tuple(round(float(x),7)for x in sm);uu=tuple(round(float(q),8)for q in uv)
    if nn not in norms:norms[nn]=len(norms)+1
    if uu not in uvs:uvs[uu]=len(uvs)+1
    corners.append((base+int(j)+1,uvs[uu],norms[nn]))
   assert abs(np.cross(np.array(vals[1])-vals[0],np.array(vals[2])-vals[0]))>1e-12,(asset,c['name'],i)
   F.append(corners)
  r.update({'face_start':st,'face_end':len(F)});rows.append(r)
 out.mkdir(parents=True,exist_ok=True);m=out/f'SM_{p["name"]}_{t}.obj';lines=['# Original static fictional merchant sign source, physically raised licensed DejaVu words. Not traffic, structural or installation engineering.','o '+m.stem]+['v %.7f %.7f %.7f'%tuple(v)for v in V]+['vt %.8f %.8f'%u for u in uvs]+['vn %.7f %.7f %.7f'%u for u in norms]
 for r in rows:
  lines.append('# component: '+r['component']);lines.extend('f '+' '.join('%d/%d/%d'%x for x in f)for f in F[r['face_start']:r['face_end']])
 m.write_text('\n'.join(lines)+'\n');ser=np.array([list(map(float,x.split()[1:]))for x in lines if x.startswith('v ')])
 return {'mesh_file':m.name,'sha256':hashlib.sha256(m.read_bytes()).hexdigest(),'bytes':m.stat().st_size,'triangles':len(F),'actual_serialized_bounds_m':[ser.min(0).tolist(),ser.max(0).tolist()],'components':rows},geoms
def scene(a,p,geoms,out):
 f=out.parent/(a+'.tscn');s=[f'[gd_scene load_steps={1+3+len(p["components"])} format=3]','[ext_resource type="Material" path="res://Map001/Props/B-MAILBOX-001/FensideEnamel.tres" id="mat"]']
 for t in ['Near','Far']:s.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{t}.obj" id="{t}"]')
 for c in p['components']:
  name=c['name'];v=geoms[name];points=v[ConvexHull(v).vertices];p['collision'].append({'name':name+'Proxy','actual_source_far_points':points.tolist()})
  s.extend([f'[sub_resource type="ConvexPolygonShape3D" id="{name}Proxy"]','points = PackedVector3Array('+','.join(f'{x:.7f}'for x in points.reshape(-1))+')'])
 s.extend([f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{a}"','metadata/baseline_candidate_only = true','metadata/integrated = false','metadata/approval = "Static original fictional merchant source draft, actual visual and game/performance held. No traffic, operating hinge or installation engineering."'])
 for t in ['Near','Far']:
  s.extend([f'[node name="{t}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{t}")','material_override = ExtResource("mat")',f'visibility_range_end = {p["lod"] if t=="Near"else 35.}'])
  if t=='Far':s.append(f'visibility_range_begin = {p["lod"]}')
 s.extend(['[node name="StaticDecorativeStructure" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0'])
 for c in p['collision']:s.extend([f'[node name="{c["name"]}" type="CollisionShape3D" parent="StaticDecorativeStructure"]',f'shape = SubResource("{c["name"]}")'])
 f.write_text('\n'.join(s)+'\n');return f
rs=[]
for aid,p in [('B-STREET_SIGN-006',blade),('B-STREET_SIGN-007',a)]:
 root=assets/'02'/aid/'r1-native-draft';out=root/'production/Map001/Props'/aid/'meshes';(root/'author').mkdir(parents=True,exist_ok=True);(root/'proof').mkdir(exist_ok=True);rows={}
 for t in ['Near','Far']:
  r,g=write(aid,p,t,out);rows[t]=r
 f=scene(aid,p,g,out);cfg={'asset_id':aid,'source_profile':p,'tiers':rows,'runtime_scene_path':str(f.relative_to(root/'production')),'actual_scene_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'actual_font_geometry_sha256':font_sha,'actual_material_guard_roles':rects,'scope':'Original static merchant sign actual raised physical licensed typography and closed material-bearing structural source, no actual visual/installation or traffic function.'}
 (root/'author/layout.json').write_text(json.dumps(cfg,indent=2)+'\n');rs.append(cfg);print(aid,len(p['components']),len(p['glyphs']),len(p['joins']),[(t,x['triangles'],x['bytes'])for t,x in rows.items()])
(D/'proof/authored-two-distinct-sign-source.json').write_text(json.dumps({'scope':'Two original separate merchant sign source drafts with actual licensed closed physical letter topology source, actual full original Ridgemere receiver preflight. Cold native body and receiver proof follows.','actual_generated_font_source_sha256':font_sha,'assets':rs},indent=2)+'\n')
