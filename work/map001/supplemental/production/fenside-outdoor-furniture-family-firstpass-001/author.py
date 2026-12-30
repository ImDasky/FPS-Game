"""Original distinct outdoor static furniture: circular bistro table, slatted chair,
compact concrete picnic table/benches. Exact previous Fenside guarded metal roles
and source K-CONCRETE-001 Concrete040 CC0 1.4m. No load rating or real joinery engineering."""
from pathlib import Path
import numpy as np, math,time,hashlib,json,os,importlib.util
from collections import defaultdict
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host'
helper=Path(os.environ.get('FENSIDE_AIR_SOURCE_HELPER',str(ROOT.parent/'fenside-air-utility-fixtures-firstpass/author.py')))
spec=importlib.util.spec_from_file_location('original_air_geometry',helper);air=importlib.util.module_from_spec(spec);spec.loader.exec_module(air)
air.fenside.HOST=HOST
UVROLES=air.UVROLES;box=air.box;disc=air.disc
def lathe(n,center,rings,role='shell'):
 return {'name':n,'kind':'outdoor_lathe','center':center,'axis':1,'rings':rings,'role':role}
def geom(c,lod):
 if c['kind']!='outdoor_lathe':return air.geom(c,lod)
 C=np.asarray(c['center']);N=64 if lod=='Near'else 32;V=[];F=[];Q=[]
 for y,r in c['rings']:
  q=[]
  for i in range(N if r>0 else 1):
   a=i*2*math.pi/N;q.append(len(V));V.append(C+np.array([r*math.cos(a),y,r*math.sin(a)]))
  Q.append(q)
 for a,b in zip(Q,Q[1:]):
  if len(a)==1:
   for i in range(N):F.append([a[0],b[(i+1)%N],b[i]])
  elif len(b)==1:
   for i in range(N):F.append([a[i],a[(i+1)%N],b[0]])
  else:
   for i in range(N):j=(i+1)%N;F.extend([[a[i],a[j],b[j]],[a[i],b[j],b[i]]])
 v=np.asarray(V);f=np.asarray(F);vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 if vol<0:f=f[:,::-1];vol=-vol
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);a=np.linalg.norm(n,axis=1);assert a.min()>1.e-12 and vol>0
 n/=a[:,None];adj=defaultdict(list);edges=defaultdict(list)
 for k,t in enumerate(f):
  for i in t:adj[i].append(k)
  for i,j in zip(t,np.roll(t,-1)):edges[tuple(sorted((i,j)))].append(i<j)
 e=len(v)-len(edges)+len(f);assert e==2 and all(len(x)==2 and x[0]!=x[1]for x in edges.values())
 return v.copy(),v,f,n,adj,np.eye(3),{'component':c['name'],'role':c['role'],'triangles':len(f),'vertices':len(v),'Euler':e,'closed_edges':len(edges),'volume_m3':float(vol),'bounds':[v.min(0).tolist(),v.max(0).tolist()]}
air.fenside.geom=geom
def bx(n,c,size):return {'name':n,'center':c,'size':size}
# Heavy circular textured cast top with a genuinely profiled round edge and recessed underside.
A=[
 disc('RoundGroundFoot',(0,.012,0),1,.217,.024,'shell'),
 lathe('LowerFlaredFooting',(0,0,0),[(.018,0),(.018,.134),(.024,.145),(.035,.141),(.059,.091),(.082,.075),(.093,.074),(.093,0)],'shell'),
 lathe('TaperedCentreStem',(0,0,0),[(.083,0),(.083,.061),(.091,.065),(.113,.061),(.578,.052),(.602,.056),(.626,.084),(.640,.085),(.642,0)],'shell'),
 disc('UpperCarrierFlange',(0,.663,0),1,.148,.054,'hardware'),
 lathe('CastProfiledCircularTop',(0,0,0),[(.684,0),(.684,.230),(.690,.267),(.696,.305),(.704,.319),(.716,.326),(.737,.326),(.744,.321),(.748,.311),(.748,0)],'concrete')
]
AJ=[('RoundGroundFoot','LowerFlaredFooting'),('LowerFlaredFooting','TaperedCentreStem'),('TaperedCentreStem','UpperCarrierFlange'),('UpperCarrierFlange','CastProfiledCircularTop')]
# Slatted contemporary outdoor armchair. Fixed scene prop with actual open seat gaps.
B=[];BJ=[]
for sign,x in [('L',-.218),('R',.218)]:
 for j,z in enumerate([-.184,.194]):
  n=sign+('Rear'if j==0 else'Front')
  B.append(box(n+'GroundSole',(x,.008,z),(.056,.016,.058),1,'gasket',.009,.0015));end=.570 if j==0 else .431
  B.append(box(n+'LowerLeg',(x,(end+.011)/2,z),(.036,end-.011,.036),1,'shell',.007,.0018))
  BJ.append((n+'GroundSole',n+'LowerLeg'))
 B.extend([
  box(sign+'SeatSideRail',(x,.421,.005),(.038,.045,.423),1,'shell',.008,.002),
  box(sign+'RearRisingPost',(x,.697,-.186),(.038,.392,.040),1,'shell',.008,.002),
  box(sign+'FrontArmRiser',(x,.535,.180),(.032,.205,.032),1,'shell',.006,.0012),
  box(sign+'RoundedArmRest',(x,.638,-.006),(.060,.041,.419),1,'shell',.012,.003)])
 BJ.extend([(sign+'SeatSideRail',sign+'RearLowerLeg'),(sign+'SeatSideRail',sign+'FrontLowerLeg'),(sign+'RearRisingPost',sign+'RearLowerLeg'),(sign+'SeatSideRail',sign+'FrontArmRiser'),(sign+'RoundedArmRest',sign+'FrontArmRiser'),(sign+'RoundedArmRest',sign+'RearRisingPost')])
seat_z=[-.159,-.079,.001,.081,.161]
for i,z in enumerate(seat_z):
 n='TrueSeparateSeatSlat'+str(i);B.append(box(n,(0,.446,z),(.475,.028,.059),1,'shell',.009,.002))
 BJ.extend([(n,'LSeatSideRail'),(n,'RSeatSideRail')])
back_y=[.588,.678,.768,.858]
for i,y in enumerate(back_y):
 n='TrueSeparateBackSlat'+str(i);B.append(box(n,(0,y,-.181),(.474,.065,.029),2,'shell',.008,.0018))
 BJ.extend([(n,'LRearRisingPost'),(n,'RRearRisingPost')])
# Compact park picnic surface/bench assembly with two distinct cast slabs plus central cast top.
# Separate steel supports and feet, zero moving hinge or hardware mechanism.
C=[];CJ=[];foot=[]
for end,z in [('Rear',-.488),('Front',.488)]:
 for side,x in [('L',-.218),('R',.218)]:
  n=end+'Table'+side;foot.append((x,z));C.extend([box(n+'Pad',(x,.009,z),(.070,.018,.070),1,'gasket',.009,.002),box(n+'Post',(x,.345,z),(.053,.670,.053),1,'shell',.008,.002)])
  CJ.append((n+'Pad',n+'Post'))
 C.append(box(end+'TableHead',(0,.668,z),(.523,.057,.080),1,'shell',.007,.002))
 CJ.extend([(end+'TableHead',end+'TableLPost'),(end+'TableHead',end+'TableRPost'),(end+'TableHead','CastRectangularTableTop')])
 C.append(box(end+'CrossSeatRail',(0,.369,z),(1.187,.062,.062),1,'shell',.008,.002))
 for side,x in [('L',-.480),('R',.480)]:
  n=end+'Bench'+side;foot.append((x,z));C.extend([box(n+'Pad',(x,.009,z),(.070,.018,.070),1,'gasket',.009,.002),box(n+'Post',(x,.187,z),(.053,.354,.053),1,'shell',.008,.002)])
  CJ.extend([(n+'Pad',n+'Post'),(n+'Post',end+'CrossSeatRail'),(end+'CrossSeatRail','CastBench'+side)])
 CJ.extend([(end+'CrossSeatRail',end+'TableLPost'),(end+'CrossSeatRail',end+'TableRPost')])
C.extend([box('CastRectangularTableTop',(0,.721,0),(.627,.061,1.280),1,'concrete',.035,.006),
 box('CastBenchL',(-.480,.424,0),(.254,.053,1.188),1,'concrete',.026,.005),
 box('CastBenchR',(.480,.424,0),(.254,.053,1.188),1,'concrete',.026,.005)])
# physical foot witnesses, selected source panel positions only.
def feet(centers):
 return [[x+dx,z+dz]for x,z in centers for dx,dz in [(0,0),(.013,0),(-.013,0),(0,.013),(0,-.013)]]
PROPS={
'B-OUTDOOR_TABLE_CHAIR-001':{'name':'BrackenfordCircularBistroTable','purpose':'Round contemporary bistro table, authentic cast circular top with actual stepped/beveled and recessed underside, fixed flared centre pedestal and separate foot/carrier. No working furniture mechanism.','components':A,'joins':AJ,'feet':[[0,0],[-.12,0],[.12,0],[0,-.12],[0,.12]],'receiver':[.61,-1.65],'lod':7.4,'collision':[bx('TableTop',(0,.716,0),(.61,.061,.61)),bx('Stem',(0,.345,0),(.13,.635,.13)),bx('Foot',(0,.012,0),(.39,.024,.39))],'top_samples':[[0,0,.747,.749],[-.19,0,.747,.749]],'open_horizontal':[.23,.37],'seat_gap_rays':[],'seat_solid_rays':[]},
'B-OUTDOOR_TABLE_CHAIR-002':{'name':'HatherwickSlattedArmchair','purpose':'Fixed powder-coated outdoor slatted armchair with separately formed front/rear feet, two open side arms, five slatted seat pieces and four separate back pieces with visible physical gaps. No folding, operating mechanism or load rating.','components':B,'joins':BJ,'feet':feet([(x,z)for x in [-.218,.218]for z in [-.184,.194]]),'receiver':[.61,-1.65],'lod':6.8,'collision':[bx('SeatProxy',(0,.446,.001),(.445,.026,.374)),bx('BackProxy',(0,.723,-.181),(.438,.335,.026)),bx('ArmProxyL',(-.218,.638,-.006),(.056,.037,.397)),bx('ArmProxyR',(.218,.638,-.006),(.056,.037,.397))],'top_samples':[[0,.001,.458,.461]],'open_horizontal':[0,.11],'seat_gap_rays':[[0,(a+b)/2]for a,b in zip(seat_z,seat_z[1:])],'seat_solid_rays':[[0,z]for z in seat_z],'back_gap_rays':[[0,(a+b)/2]for a,b in zip(back_y,back_y[1:])]},
'B-OUTDOOR_TABLE_CHAIR-003':{'name':'RookfieldCompactPicnicAssembly','purpose':'Compact park picnic assembly with true distinct long rectangular cast tabletop and two separately seated narrow cast benches, actual continuous cross carriers and independent feet, different use and construction from standalone circular table/armchair.','components':C,'joins':CJ,'feet':feet(foot),'receiver':[1.10,-1.82],'lod':8.4,'collision':[bx('TableSurface',(0,.721,0),(.615,.058,1.25)),bx('BenchL',(-.480,.424,0),(.244,.050,1.16)),bx('BenchR',(.480,.424,0),(.244,.050,1.16)),bx('FrontCarrier',(0,.369,.488),(1.17,.055,.055)),bx('RearCarrier',(0,.369,-.488),(1.17,.055,.055))],'top_samples':[[0,0,.749,.753],[-.48,0,.448,.452],[.48,0,.448,.452]],'open_horizontal':[0,.12],'seat_gap_rays':[],'seat_solid_rays':[]}
}
def write_concrete(id,p,lod):
 target=HOST/'Map001/Props'/id/'meshes'/f'SM_{p["name"]}_concrete_{lod}.obj'
 V=[];Uv=[];N=[];F=[];rows=[]
 for c in p['components']:
  if c['role']!='concrete':continue
  pos,v,f,n,adj,R,rec=geom(c,lod);off=len(V);V.extend(pos);st=len(F);amin=1e9
  for j,row in enumerate(f):
   dom=int(np.argmax(abs(n[j])));aa,bb=[i for i in range(3)if i!=dom];uv=[];corner=[]
   for i in row:
    a=pos[i];u=a[aa]/1.4+.13;w=a[bb]/1.4+.27
    ns=n[adj[i]];sm=ns[(ns@n[j])>.82].sum(0);sm/=np.linalg.norm(sm)
    uv.append((u,w));Uv.append((round(float(u),8),round(float(w),8)));N.append(tuple(round(float(x),7)for x in sm));corner.append((off+int(i)+1,len(Uv)-1,len(N)-1))
   a,b,d=np.asarray(uv);ar=abs((b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]));assert ar>1e-13,(id,c['name'],j);amin=min(amin,ar);F.append(corner)
  rec.update({'component':c['name'],'face_start':st,'face_end':len(F),'min_source_uv_area2':float(amin),'role':'concrete'});rows.append(rec)
 um={a:i+1 for i,a in enumerate(dict.fromkeys(Uv))};nm={a:i+1 for i,a in enumerate(dict.fromkeys(N))}
 fmt=lambda q:' '.join(f'{x:.8f}'.rstrip('0').rstrip('.')if x else '0'for x in q)
 with target.open('w')as o:
  o.write(f'# Actual original closed cast geometry, original photogrammetry PBR material 1.4m.\no {p["name"]}_concrete_{lod}\n')
  for v in V:o.write('v '+fmt(v)+'\n')
  for u in um:o.write('vt '+fmt(u)+'\n')
  for n in nm:o.write('vn '+fmt(n)+'\n')
  for q in rows:
   o.write('# component: '+q['component']+'\n')
   for f in F[q['face_start']:q['face_end']]:o.write('f '+' '.join(f'{i}/{um[Uv[j]]}/{nm[N[k]]}'for i,j,k in f)+'\n')
 return {'asset_id':id,'lod':lod,'role':'concrete','file':str(target.relative_to(HOST)),'triangles':len(F),'components':rows,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
def scene(id,p,concrete):
 f=HOST/'Map001/Props'/id/f'{id}.tscn';vec=lambda a:'Vector3('+','.join(f'{x:.6f}'for x in a)+')';s=['[gd_scene format=3]']
 mats=[('metal','../B-MAILBOX-001/FensideEnamel.tres')]+([('concrete','res://MAT_URB_Concrete_Cast_001.tres')]if concrete else [])
 for k,m in mats:
  s.append(f'[ext_resource type="Material" path="{m}" id="m_{k}"]')
  for lod in ['Near','Far']:s.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{k}_{lod}.obj" id="{lod}_{k}"]')
 for c in p['collision']:s.extend([f'[sub_resource type="BoxShape3D" id="{c["name"]}"]','size = '+vec(c['size'])])
 s.extend([f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{id}"','metadata/status = "Native source-first held draft; no visual or whole map approval."'])
 for lod in ['Near','Far']:
  for k,m in mats:
   s.extend([f'[node name="{lod}_{k}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{lod}_{k}")',f'material_override = ExtResource("m_{k}")',f'visibility_range_end = {p["lod"]if lod=="Near"else 42.0}'])
   if lod=='Far':s.append(f'visibility_range_begin = {p["lod"]}')
 s.extend(['[node name="StaticFurnitureProxy" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0'])
 for c in p['collision']:s.extend([f'[node name="{c["name"]}" type="CollisionShape3D" parent="StaticFurnitureProxy"]','position = '+vec(c['center']),f'shape = SubResource("{c["name"]}")'])
 f.write_text('\n'.join(s)+'\n')
if __name__=='__main__':
 import warnings;warnings.filterwarnings('ignore',category=DeprecationWarning)
 t=time.monotonic();rows=[]
 for id,p in PROPS.items():
  concrete=any(c['role']=='concrete'for c in p['components'])
  for lod in ['Near','Far']:
   r=air.fenside.write(id,{**p,'name':p['name']+'_metal','components':[c for c in p['components']if c['role']!='concrete']},lod);r['role']='metal';rows.append(r)
   if concrete:rows.append(write_concrete(id,p,lod))
  scene(id,p,concrete)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'profiles':PROPS,'results':rows,'guarded_atlas_regions':UVROLES},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{id:{**{k:p[k]for k in ['name','feet','receiver','lod','collision','top_samples','open_horizontal','seat_gap_rays','seat_solid_rays']},'back_gap_rays':p.get('back_gap_rays',[]),'mesh_results':[{k:r[k]for k in ['lod','role','triangles','components']}for r in rows if r['asset_id']==id]}for id,p in PROPS.items()},'guarded_atlas_regions':UVROLES},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['lod'],r['role'],r['triangles'],len(r['components']))for r in rows])
