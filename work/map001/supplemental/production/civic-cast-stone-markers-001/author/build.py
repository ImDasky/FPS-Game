"""Three original explicitly decorative civic marker shapes, independent actual source-derived micro-geometry. No real barrier performance, vehicular safety, load or installation engineering. Editable source and same topology height-disabled actual control."""
from pathlib import Path
import os,hashlib,json,math,zipfile,io,numpy as np,collections
from PIL import Image
from scipy.spatial import ConvexHull
D=Path(__file__).resolve().parents[1];assets=D.parents[2]/'assets';pins=json.load(open(D/'author/source-pins.json'));sha=lambda b:hashlib.sha256(b).hexdigest()
hp=pins['original_concrete_height'];f=Path(os.environ['MARKER_CONCRETE_ARCHIVE']);assert f.stat().st_size==hp['archive_bytes']and hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()==hp['archive_sha256']
with zipfile.ZipFile(f)as z:raw=z.read(hp['exact_member'])
assert len(raw)==hp['bytes']and sha(raw)==hp['sha256'];concrete=np.asarray(Image.open(io.BytesIO(raw)),float);assert concrete.shape==(2048,2048)and concrete.max()>255
g=pins['original_stone_grid'];raw=Path(os.environ['MARKER_STONE_GRID']).read_bytes();assert len(raw)==g['bytes']and sha(raw)==g['sha256'];j=json.loads(raw);stone_raw=np.asarray(j['grid_uint16'],dtype='<u2');assert sha(stone_raw.tobytes())==g['actual_raw_grid_le_uint16_sha256'];stone=stone_raw.astype(float).reshape(128,128)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def scan(H,u,v):
 x=(u%1)*(H.shape[1]-1);y=(v%1)*(H.shape[0]-1);i,k=int(x),int(y);a,b=x-i,y-k;return ((1-a)*(1-b)*H[k,i]+a*(1-b)*H[k,i+1]+(1-a)*b*H[k+1,i]+a*b*H[k+1,i+1])/65535.
def square_outline():
 vertices=np.asarray([(1,1),(-1,1),(-1,-1),(1,-1)],float);q=[];trim=.12
 for i,b in enumerate(vertices):
  a=b+trim*(vertices[(i-1)%4]-b);c=b+trim*(vertices[(i+1)%4]-b);n=vertices[(i+1)%4]+trim*(b-vertices[(i+1)%4])
  for k in range(4):
   t=k/4;q.append((1-t)**2*a+2*(1-t)*t*b+t*t*c)
  for k in range(6):q.append(c+(n-c)*k/6)
 return np.asarray(q)
def round_outline(n=64):t=np.arange(n)*2*np.pi/n;return np.stack((np.cos(t),np.sin(t)),axis=1)
# Profiles are original independent late-model decorative public marker forms,
# no external examples, no real world product ratings. Radius is macro art.
specs={
'B-BOLLARD-002':{'name':'BrackenwickTaperedSquareCastMarker','form':'square','role':'concrete','description':'Original tall tapered square architectural cast-concrete civic boundary marker with individually modeled rounded plan corners, real stepped plinth, slightly tapering shaft and bevel crown. Not vehicle-rated, not a working safety device.','rows':[(0,.105,0),(.010,.114,0),(.031,.119,0),(.063,.116,0),(.090,.108,0),(.310,.103,0),(.560,.097,0),(.731,.091,0),(.765,.089,0),(.784,.083,0),(.807,.070,0),(.820,.055,0)],'reference_r':.105,'period':1.4,'phase':[.177,.231],'base_r':.105,'lod':8.,'top_y':.820},
'B-BOLLARD-003':{'name':'CairnmoorFlutedCastPlazaMarker','form':'fluted','role':'concrete','description':'Original shorter plinth-and-cap decorative cast civic marker with eight actual vertical recessed flutes and rounded annular shoulder/crown, broad grounded base, not coated cylindrical B001 or square B002. No vehicle safety function/rating.','rows':[(0,.121,0),(.012,.134,0),(.028,.140,0),(.052,.133,0),(.075,.119,0),(.102,.102,0),(.130,.092,.005),(.163,.088,.007),(.410,.084,.007),(.468,.085,.005),(.500,.096,0),(.523,.114,0),(.544,.117,0),(.562,.109,0),(.600,.080,0),(.625,.040,0)],'reference_r':.106,'period':1.4,'phase':[.459,.291],'base_r':.121,'lod':7.0,'top_y':.625},
'B-BOLLARD-004':{'name':'MerefordRoundedStonePlazaMarker','form':'sphere','role':'stone','description':'Original low round natural-stone plaza boundary marker with flat seated sole, broadly spherical closed sculpted solid and true irregular stone source relief. Not artwork torsion/fins, ordinary inert civic boundary prop, no vehicle barrier rating.','rows':[(0,.111,0),(.010,.123,0),(.032,.158,0),(.063,.183,0),(.104,.205,0),(.154,.215,0),(.196,.218,0),(.241,.210,0),(.279,.192,0),(.323,.158,0),(.356,.121,0),(.382,.083,0),(.394,.043,0),(.400,.015,0)],'reference_r':.177,'period':1.,'phase':[.371,.143],'base_r':.111,'lod':6.,'top_y':.400},
}
def all_rows(rows):
 out=[np.asarray(rows[0],float)]
 for a,b in zip(rows,rows[1:]):
  a=np.asarray(a,float);b=np.asarray(b,float);n=2*max(1,math.ceil((b[0]-a[0])/.075))
  for k in range(1,n+1):out.append(a+(b-a)*k/n)
 return np.asarray(out)
def domain(p):
 q=square_outline()if p['form']=='square'else round_outline();R=all_rows(p['rows']);N=len(q);D0=np.r_[0,np.cumsum(np.linalg.norm(np.roll(q,-1,axis=0)-q,axis=1))];theta=np.arange(N)*2*np.pi/N
 macro=[]
 for y,r,amp in R:
  radius=r+amp*np.cos(8*theta)if p['form']=='fluted'else np.full(N,r)
  ring=q*radius[:,None];macro.append(np.stack([ring[:,0],np.full(N,y),ring[:,1]],axis=1))
 macro=np.asarray(macro);norm=[];amount=[]
 for i,(y,r,amp) in enumerate(R):
  tang=np.roll(macro[i],-1,axis=0)-np.roll(macro[i],1,axis=0);rise=macro[min(i+1,len(R)-1)]-macro[max(0,i-1)];n=np.cross(tang,rise);n/=np.linalg.norm(n,axis=1)[:,None]
  radial=np.c_[macro[i,:,0],np.zeros(N),macro[i,:,2]];flip=np.einsum('ij,ij->i',n,radial)<0;n[flip]*=-1
  fade=smooth(y/.040)*smooth((p['top_y']-y)/.026)
  uu=[p['phase'][0]+d*p['reference_r']/p['period']for d in D0[:-1]];vv=p['phase'][1]+y/p['period'];vals=[]
  for u in uu:
   v=scan(concrete if p['role']=='concrete'else stone,u,vv)
   amount0=np.clip((v-.60)*.0065,-.0017,.0011)if p['role']=='concrete'else np.clip((v-.50)*.008,-.0028,.0028)
   vals.append(float(amount0*fade))
  norm.append(n);amount.append(vals)
 return q,R,D0,macro,np.asarray(norm),np.asarray(amount)
def mesh(p,tier,role_control,out):
 q,R,D0,macro,norm,amount=domain(p);s=1 if tier=='Near'else 2
 ri=list(range(0,len(R),s));ai=list(range(0,len(q),s));assert ri[-1]==len(R)-1
 M=macro[np.ix_(ri,ai)].copy()
 if not role_control:M+=norm[np.ix_(ri,ai)]*amount[np.ix_(ri,ai)][:,:,None]
 N=len(ai);B=len(ri);V=np.concatenate([M.reshape(-1,3),[[0,0,0],[0,p['top_y'],0]]]);faces=[];uv=[]
 def add(a,b,c,t):faces.append((a,b,c));uv.append(t)
 def at(i,j):return i*N+j%N
 for i in range(B-1):
  for j in range(N):
   k=(j+1)%N;aa=at(i,j);bb=at(i,k);cc=at(i+1,k);dd=at(i+1,j)
   u0=p['phase'][0]+D0[ai[j]]*p['reference_r']/p['period'];u1=p['phase'][0]+D0[ai[j]+s]*p['reference_r']/p['period'];v0=p['phase'][1]+R[ri[i],0]/p['period'];v1=p['phase'][1]+R[ri[i+1],0]/p['period']
   add(aa,cc,bb,[(u0,v0),(u1,v1),(u1,v0)]);add(aa,dd,cc,[(u0,v0),(u0,v1),(u1,v1)])
 for j in range(N):
  aa,bb=at(0,j),at(0,j+1);cc,dd=at(B-1,j),at(B-1,j+1);x=len(V)-2;y=len(V)-1
  fuv=lambda k,phase:[phase[0]+V[k,0]/p['period'],phase[1]+V[k,2]/p['period']]
  add(x,aa,bb,[fuv(v,(.16,.56))for v in (x,aa,bb)]);add(y,dd,cc,[fuv(v,(.66,.42))for v in (y,dd,cc)])
 F=np.asarray(faces,int);U=np.asarray(uv,float);cross=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);areas=np.linalg.norm(cross,axis=1);assert areas.min()>1e-11
 vol=np.einsum('ij,ij->i',V[F[:,0]],np.cross(V[F[:,1]],V[F[:,2]])).sum()/6;assert abs(vol)>1e-8
 if vol<0:F=F[:,::-1];U=U[:,::-1];cross=-cross;vol=-vol
 edge=collections.defaultdict(list);adj=collections.defaultdict(list)
 for i,f in enumerate(F):
  for x in f:adj[x].append(i)
  for a,b in zip(f,np.roll(f,-1)):edge[tuple(sorted((a,b)))].append(a<b)
 assert all(len(x)==2 and x[0]!=x[1]for x in edge.values())and len(V)-len(edge)+len(F)==2
 uarea=np.abs(np.cross(U[:,1]-U[:,0],U[:,2]-U[:,0]));assert uarea.min()>1e-12
 normal=cross/areas[:,None];uvpool={};normpool={};corner=[]
 for i,f in enumerate(F):
  tmp=[]
  for j,t in zip(f,U[i]):
   ns=normal[adj[j]];sm=ns[(ns@normal[i])>.78].sum(0);sm/=np.linalg.norm(sm);nn=tuple(round(float(x),7)for x in sm);uu=tuple(round(float(x),8)for x in t)
   if nn not in normpool:normpool[nn]=len(normpool)+1
   if uu not in uvpool:uvpool[uu]=len(uvpool)+1
   tmp.append((int(j)+1,uvpool[uu],normpool[nn]))
  corner.append(tmp)
 out.mkdir(parents=True,exist_ok=True);f=out/f'SM_URB_{p["name"]}_{tier}.obj'
 fmt=lambda x:' '.join(f'{a:.7f}'for a in x)
 lines=['# Original static decorative civic marker, source-height physical geometry; not vehicle safety or structural engineering.','o '+f.stem]+['v '+fmt(v)for v in V]+['vn '+fmt(n)for n in normpool]+['vt '+' '.join(f'{x:.8f}'for x in u)for u in uvpool]+['f '+' '.join('%d/%d/%d'%i for i in row)for row in corner]
 f.write_text('\n'.join(lines)+'\n');ser=np.asarray([list(map(float,x.split()[1:4]))for x in lines if x.startswith('v ')])
 return {'mesh_file':f.name,'sha256':sha(f.read_bytes()),'bytes':f.stat().st_size,'triangles':len(F),'vertices':len(ser),'ring_count':B,'outline_count':N,'actual_serialized_bounds_m':[ser.min(0).tolist(),ser.max(0).tolist()],'actual_native_expected_grade_vertices':int((abs(ser[:,1])<1e-7).sum()),'actual_source_height_minmax_mm':[float(amount[np.ix_(ri,ai)].min()*1000),float(amount[np.ix_(ri,ai)].max()*1000)]if not role_control else[0,0],'actual_source_height_nonzero_vertices':int((abs(amount[np.ix_(ri,ai)])>1e-5).sum())if not role_control else 0,'actual_source_closed_edges':len(edge),'source_volume_m3':float(vol),'actual_source_min_UV_area2':float(uarea.min()),'source_relief_control':role_control},ser
def scene(a,p,far,ma,out):
 dest=out.parent/(a+'.tscn');shape=[]
 B=far['ring_count'];N=far['outline_count'];idx=[i*N+j for i in range(B)for j in range(N)if i in (0,B-1)or (i%2==0 and j%2==0)];idx+= [len(ma)-2,len(ma)-1];pool=ma[np.unique(idx)];pts=pool[ConvexHull(pool).vertices]
 mat='res://Map001/Props/B-PLANTER-005/materials/MAT_URB_Stonemere_Concrete040.tres'if p['role']=='concrete'else 'res://MAT_URB_Stone_Plinth_001.tres'
 data=','.join(f'{x:.7f}'for x in pts.reshape(-1))
 text=f'''[gd_scene load_steps=5 format=3]
[ext_resource type="ArrayMesh" path="meshes/SM_URB_{p["name"]}_Near.obj" id="near"]
[ext_resource type="ArrayMesh" path="meshes/SM_URB_{p["name"]}_Far.obj" id="far"]
[ext_resource type="Material" path="{mat}" id="mat"]
[sub_resource type="ConvexPolygonShape3D" id="proxy"]
points = PackedVector3Array({data})
[node name="{p["name"]}" type="Node3D"]
metadata/asset_id = "{a}"
metadata/baseline_candidate_only = true
metadata/integrated = false
metadata/approval = "Original static decorative civic marker, no real barrier/safety rating. Actual whole appearance and gameplay/integration held."
[node name="Near" type="MeshInstance3D" parent="."]
mesh = ExtResource("near")
material_override = ExtResource("mat")
visibility_range_end = {p["lod"]}
[node name="Far" type="MeshInstance3D" parent="."]
mesh = ExtResource("far")
material_override = ExtResource("mat")
visibility_range_begin = {p["lod"]}
visibility_range_end = 35.0
[node name="StaticMarkerProxy" type="StaticBody3D" parent="."]
collision_layer = 1
collision_mask = 0
[node name="SourceDerivedConvexProxy" type="CollisionShape3D" parent="StaticMarkerProxy"]
shape = SubResource("proxy")
'''
 dest.write_text(text);return dest,pts
control=Path(os.environ['MARKER_CONTROL_ROOT'])if os.environ.get('MARKER_CONTROL_ROOT')else None;records=[]
for a,p in specs.items():
 base=assets/'02'/a/'r1-native-draft';out=base/'production/Map001/Props'/a/'meshes';(base/'author').mkdir(parents=True,exist_ok=True);(base/'proof').mkdir(exist_ok=True);r={};controls={}
 for t in ['Near','Far']:
  rr,v=mesh(p,t,False,out);r[t]=rr
  if t=='Far':far_v=v
  if control:cc,w=mesh(p,t,True,control);controls[t]=cc
 f,pts=scene(a,p,r['Far'],far_v,out);r0={'asset_id':a,'source_profile':p,'tiers':r,'control_source_hashes':controls,'runtime_scene_path':str(f.relative_to(base/'production')),'actual_source_static_convex_points':pts.tolist(),'actual_source_scene_sha256':sha(f.read_bytes()),'selected_original_receiver':[1.65,.100,-.25],'receiver_policy_mm':[-2.2,.75],'receiver_native_nominal_grade_abs_m':.0002,'source_role':'Existing direct metric original Concrete040 / Stone001 native material and true source scanned field geometry; no optical or safety claim.'};(base/'author/layout.json').write_text(json.dumps(r0,indent=2)+'\n');records.append(r0);print(a,[(t,q['triangles'],q['bytes'],q['actual_source_height_minmax_mm'])for t,q in r.items()],len(pts),flush=True)
(D/'proof/authored-three-distinct-marker-source.json').write_text(json.dumps({'scope':'Original independently authored static decorative markers with original field-driven physical displacement. Actual matched noheight control source hashes stored, native gate pending. No new visual approval.','assets':records},indent=2)+'\n')
