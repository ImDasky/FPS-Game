"""Three original inert civic sheet-metal environmental prop drafts. Model folded
panel/profile geometry and blind recesses only; no operable lock, postal access,
electrical hardware/circuits or operating system. Exact original project-owned
Fenside finish role atlas used in unprinted source zones."""
from pathlib import Path
import math,numpy as np,json,hashlib,time,importlib.util,os
from collections import defaultdict
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host'
helper=Path(os.environ.get('SELLA_STORAGE_SOURCE_HELPER',str(ROOT.parent/'sella-shelving-family-firstpass/author.py')))
if not helper.exists():helper=ROOT.parent/'sella-storage-furniture-family-firstpass-001/author.py'
if not helper.exists():helper=ROOT/'original-sella-helper.py'
spec=importlib.util.spec_from_file_location('existing_sella_geometry_helper',helper);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
# Existing author Fenside UV regions, exact shared original role material.
# Deliberate guarded face subsection to avoid original civic transfer and localized
# deposits; no new print, no original address, no false exposed metal on coated body.
UVROLES={'face':(.305,.385,.685,.90),'shell':(.594,.779,.04,.96),'hardware':(.810,.906,.07,.93),'liner':(.928,.954,.05,.95),'gasket':(.969,.992,.05,.95)}
def box(n,c,d,ax=2,role='shell',r=.003,b=.0012,rot=0):
 z=old.rect(n,c,d,ax,ax,r,b,role);z['rot']=rot;return z
def poly(n,pts,axis,loc,thick,role='shell',b=.0013):
 return old.poly(n,pts,axis,loc,thick,axis,b,role)
# Freestanding collection mailbox, actual domed silhouette, blind deposited-mouth
# recess and separate passive access-front shroud. No use or internal machinery.
M=[
 box('GroundFootPlate',(0,.024,0),(.430,.048,.338),1,'shell',.018,.003),
 box('PedestalStem',(0,.184,0),(.210,.282,.168),1,'shell',.014,.002),
 box('LowerBodyCarrier',(0,.326,0),(.448,.042,.335),1,'shell',.009,.002),
 box('BodySideL',(-.223,.755,0),(.018,.858,.334),0,'shell',.007,.002),
 box('BodySideR',(.223,.755,0),(.018,.858,.334),0,'shell',.007,.002),
 box('ContinuousRearPanel',(0,.754,-.155),(.452,.854,.020),2,'shell',.008,.0015),
 poly('RoundedOverhangingCanopy',[(1.166,-.179),(1.166,.178),(1.178,.199),(1.202,.197),(1.237,.160),(1.260,.095),(1.269,0),(1.258,-.095),(1.232,-.158),(1.195,-.185)],0,0,.518,'shell',.0024),
 box('LowerFrontCarrier',(0,.637,.152),(.451,.606,.023),2,'shell',.004,.0014),
 box('UpperFrontCarrier',(0,1.088,.152),(.452,.170,.023),2,'face',.004,.0014),
 box('MouthSideL',(-.187,.973,.152),(.083,.080,.023),2,'shell',.003,.0013),
 box('MouthSideR',(.187,.973,.152),(.083,.080,.023),2,'shell',.003,.0013),
 box('BlindRecessBackPlate',(0,.974,.038),(.439,.112,.026),2,'liner',.005,.001),
 box('LowerRecessRolledLip',(0,.940,.170),(.292,.016,.022),2,'hardware',.004,.0014),
 box('UpperRecessRolledLip',(0,1.004,.170),(.292,.016,.022),2,'hardware',.004,.0014),
 box('RaisedLowerOpaqueFacing',(0,.617,.169),(.405,.502,.022),2,'face',.009,.002),
 box('LowerFacingReturnL',(-.202,.615,.167),(.012,.470,.020),0,'shell',.003,.0012),
 box('LowerFacingReturnR',(.202,.615,.167),(.012,.470,.020),0,'shell',.003,.0012),
 box('BlankSmallPlate',(0,.760,.181),(.095,.042,.006),2,'hardware',.004,.0009),
 box('InertPullLip',(.092,.594,.190),(.094,.016,.024),2,'hardware',.004,.0013),
 box('PassivePullSeatL',(.053,.594,.180),(.018,.026,.014),2,'hardware',.003,.001),
 box('PassivePullSeatR',(.131,.594,.180),(.018,.026,.014),2,'hardware',.003,.001)
]
MJ=[('GroundFootPlate','PedestalStem'),('PedestalStem','LowerBodyCarrier'),('LowerBodyCarrier','BodySideL'),('LowerBodyCarrier','BodySideR'),('LowerBodyCarrier','ContinuousRearPanel'),('BodySideL','ContinuousRearPanel'),('BodySideR','ContinuousRearPanel'),('RoundedOverhangingCanopy','BodySideL'),('RoundedOverhangingCanopy','BodySideR'),('RoundedOverhangingCanopy','ContinuousRearPanel'),('LowerFrontCarrier','BodySideL'),('LowerFrontCarrier','BodySideR'),('UpperFrontCarrier','BodySideL'),('UpperFrontCarrier','BodySideR'),('MouthSideL','BodySideL'),('MouthSideR','BodySideR'),('MouthSideL','LowerFrontCarrier'),('MouthSideR','LowerFrontCarrier'),('BlindRecessBackPlate','BodySideL'),('BlindRecessBackPlate','BodySideR'),('LowerRecessRolledLip','LowerFrontCarrier'),('UpperRecessRolledLip','UpperFrontCarrier'),('RaisedLowerOpaqueFacing','LowerFrontCarrier'),('LowerFacingReturnL','RaisedLowerOpaqueFacing'),('LowerFacingReturnR','RaisedLowerOpaqueFacing'),('BlankSmallPlate','RaisedLowerOpaqueFacing'),('PassivePullSeatL','RaisedLowerOpaqueFacing'),('PassivePullSeatR','RaisedLowerOpaqueFacing'),('InertPullLip','PassivePullSeatL'),('InertPullLip','PassivePullSeatR')]
# Actual six distinct recess compartments; each mouth has separate upper/lower
# plate, side returns, a blind back liner and passive opaque hardware.
B=[
 box('RearSolidPan',(0,.339,.017),(.696,.654,.022),2,'shell',.007,.0017),
 box('OuterLeft',(-.352,.339,.081),(.020,.654,.150),0,'shell',.006,.0015),
 box('OuterRight',(.352,.339,.081),(.020,.654,.150),0,'shell',.006,.0015),
 box('TopCap',(0,.662,.086),(.724,.028,.164),1,'shell',.009,.0018),
 box('BottomCap',(0,.018,.086),(.724,.024,.164),1,'shell',.006,.0014),
 box('CenterFrame',(0,.340,.134),(.025,.632,.053),0,'shell',.003,.0012)
]
BJ=[('RearSolidPan','OuterLeft'),('RearSolidPan','OuterRight'),('RearSolidPan','TopCap'),('RearSolidPan','BottomCap'),('TopCap','OuterLeft'),('TopCap','OuterRight'),('BottomCap','OuterLeft'),('BottomCap','OuterRight'),('CenterFrame','TopCap'),('CenterFrame','BottomCap')]
for i,x in enumerate([-.288,.288]):
 for j,y in enumerate([.095,.584]):
  k='WallPad%d%d'%(i,j);B.append(box(k,(x,y,.008),(.062,.061,.016),2,'gasket',.008,.0016));BJ.append((k,'RearSolidPan'))
for row,y in enumerate([.14,.34,.54]):
 for col,x in enumerate([-.175,.175]):
  tag='Tenant%d%d'%(row,col)
  B.extend([
   box(tag+'HiddenSideL',(x-.151,y,.081),(.025,.183,.128),0,'shell',.003,.0011),
   box(tag+'HiddenSideR',(x+.151,y,.081),(.025,.183,.128),0,'shell',.003,.0011),
   box(tag+'BlindLiner',(x,y+.031,.057),(.304,.139,.015),2,'liner',.004,.001),
   box(tag+'FaceLower',(x,y-.039,.149),(.329,.112,.020),2,'face',.004,.0012),
   box(tag+'FaceUpper',(x,y+.077,.149),(.329,.040,.020),2,'shell',.003,.0012),
   box(tag+'OpeningSideL',(x-.145,y+.037,.149),(.039,.050,.020),2,'shell',.0025,.001),
   box(tag+'OpeningSideR',(x+.145,y+.037,.149),(.039,.050,.020),2,'shell',.0025,.001),
   box(tag+'RolledLowerLip',(x,y+.018,.163),(.248,.008,.014),2,'hardware',.0025,.0009),
   box(tag+'RolledUpperLip',(x,y+.060,.163),(.248,.008,.014),2,'hardware',.0025,.0009),
   box(tag+'OpaqueLabelPlate',(x-.068,y-.052,.162),(.077,.023,.008),2,'hardware',.0026,.0009),
   box(tag+'InertFingerTab',(x+.107,y-.049,.167),(.031,.022,.017),2,'hardware',.004,.0012)
  ])
  for side in ['HiddenSideL','HiddenSideR']:
   BJ.extend([(tag+side,'RearSolidPan'),(tag+'BlindLiner',tag+side),(tag+'FaceLower',tag+side),(tag+'FaceUpper',tag+side)])
  BJ.extend([(tag+'OpeningSideL',tag+'HiddenSideL'),(tag+'OpeningSideR',tag+'HiddenSideR'),(tag+'RolledLowerLip',tag+'FaceLower'),(tag+'RolledUpperLip',tag+'FaceUpper'),(tag+'OpaqueLabelPlate',tag+'FaceLower'),(tag+'InertFingerTab',tag+'FaceLower')])
# Sealed passive exterior service prop. Blind recess and real separate tilted slat
# pieces, original formed enclosure seam, no circuits or real systems.
E=[
 box('RearOpaquePan',(0,.355,.017),(.426,.664,.023),2,'shell',.006,.0014),
 box('OuterSideL',(-.218,.355,.089),(.018,.664,.158),0,'shell',.006,.0014),
 box('OuterSideR',(.218,.355,.089),(.018,.664,.158),0,'shell',.006,.0014),
 box('SolidCap',(0,.688,.0975),(.462,.032,.184),1,'shell',.008,.0017),
 box('SolidBottom',(0,.022,.0905),(.454,.032,.169),1,'shell',.007,.0014),
 box('InnerLeftShroud',(-.172,.356,.115),(.036,.616,.100),0,'shell',.004,.0011),
 box('InnerRightShroud',(.172,.356,.115),(.036,.616,.100),0,'shell',.004,.0011),
 box('OpaqueLowerCarrier',(0,.233,.155),(.436,.390,.026),2,'shell',.008,.0014),
 box('SeparateRaisedDoorFace',(0,.222,.172),(.404,.343,.027),2,'face',.009,.002),
 box('UpperCrossHeader',(0,.631,.159),(.439,.091,.031),2,'shell',.004,.0013),
 box('BlindDecorativeRecess',(0,.518,.082),(.358,.170,.018),2,'liner',.004,.001),
 box('VentFieldL',(-.186,.519,.157),(.063,.188,.030),2,'shell',.004,.0011),
 box('VentFieldR',(.186,.519,.157),(.063,.188,.030),2,'shell',.004,.0011),
 box('OpaqueSmallBadge',(0,.347,.184),(.081,.027,.008),2,'hardware',.003,.001),
 box('PassiveCoverPull',(.133,.210,.190),(.050,.028,.018),2,'hardware',.005,.0013)
]
EJ=[('RearOpaquePan','OuterSideL'),('RearOpaquePan','OuterSideR'),('RearOpaquePan','SolidCap'),('RearOpaquePan','SolidBottom'),('OuterSideL','SolidCap'),('OuterSideR','SolidCap'),('OuterSideL','SolidBottom'),('OuterSideR','SolidBottom'),('InnerLeftShroud','OpaqueLowerCarrier'),('InnerRightShroud','OpaqueLowerCarrier'),('InnerLeftShroud','UpperCrossHeader'),('InnerRightShroud','UpperCrossHeader'),('SeparateRaisedDoorFace','OpaqueLowerCarrier'),('OpaqueSmallBadge','SeparateRaisedDoorFace'),('PassiveCoverPull','SeparateRaisedDoorFace'),('BlindDecorativeRecess','InnerLeftShroud'),('BlindDecorativeRecess','InnerRightShroud'),('VentFieldL','InnerLeftShroud'),('VentFieldR','InnerRightShroud')]
for i,x in enumerate([-.166,.166]):
 for j,y in enumerate([.105,.599]):
  n='IsolationWallPad%d%d'%(i,j);E.append(box(n,(x,y,.008),(.056,.054,.016),2,'gasket',.007,.0014));EJ.append((n,'RearOpaquePan'))
for i in range(6):
 y=.441+i*.027;n='InertFormedRecessSlat%d'%i
 E.append(box(n,(0,y,.168),(.326,.010,.033),1,'hardware',.0026,.0009,math.radians(18)))
 EJ.extend([(n,'VentFieldL'),(n,'VentFieldR')])
def wall_probes(x,y,sx,sy):
 return [[float(a+dx),float(b+dy)]for a in [-x,x]for b in y for dx,dy in [(0,0),(sx,0),(-sx,0),(0,sy),(0,-sy)]]
PROPS={
 'B-MAILBOX-002':{'name':'BramwickFreestandingCivicDropCabinet','purpose':'Original passive freestanding city collection cabinet: rounded hood, ground pedestal, blind true posting recess and raised separate facing. Distinct from existing wall pocket. No real postal identity or operative access.','components':M,'joins':MJ,'lod':7.0,'seat_mode':'floor','native_seat':[[-.15,-.10],[.15,-.10],[-.15,.10],[.15,.10],[0,0],[-.18,0],[.18,0]],'receiver':[.59,0.,-1.65],'recess_samples':[[0,.973],[-.10,.972],[.10,.972]],'adjacent_samples':[[0,.898],[0,1.05]],'recess_min_depth':.065,'collision':[0,.753,0,.446,.825,.325]},
 'B-MAILBOX-003':{'name':'HavenwickSixTenantMailBank','purpose':'Original six compartment stationary wall mailbox bank with real individual blind recessed mouths, separately formed face plates, raised blank plaques and passive tabs. No postal identity or working locks.','components':B,'joins':BJ,'lod':6.2,'seat_mode':'wall','native_seat':wall_probes(.288,[.095,.584],.020,.020),'receiver':[.52,1.02,.25],'recess_samples':[[x,y+.037]for y in [.14,.34,.54]for x in [-.175,.175]],'adjacent_samples':[[x,y-.020]for y in [.14,.34,.54]for x in [-.175,.175]],'recess_min_depth':.050,'collision':[0,.339,.084,.688,.64,.15]},
 'B-ELECTRICAL_BOX-001':{'name':'MerefordSealedServiceEnclosure','purpose':'Original static sealed outside service enclosure, actual separate formed lower cover, passive louver bars and open gaps to blind backing. Purely decorative, no working electrical components, connection/lock behavior or real-world installation.','components':E,'joins':EJ,'lod':6.2,'seat_mode':'wall','native_seat':wall_probes(.166,[.105,.599],.019,.018),'receiver':[3.46,1.03,.25],'recess_samples':[[0,.441+(i+.5)*.027]for i in range(5)],'adjacent_samples':[[0,.441+i*.027]for i in range(6)],'recess_min_depth':.045,'collision':[0,.355,.088,.43,.66,.17]},
}
def geom(c,lod):
 v,f,n,adj,rec=old.make(c,lod)
 pos=v.copy();R=np.eye(3)
 if c.get('rot'):
  t=c['rot'];R=np.array([[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]])
  z=np.array(c['center']);pos=(v-z)@R.T+z
 return pos,v,f,n,adj,R,rec
def write(id,p,lod):
 path=HOST/'Map001/Props'/id/'meshes'/f'SM_{p["name"]}_{lod}.obj';path.parent.mkdir(parents=True,exist_ok=True)
 V=[];Uv=[];N=[];F=[];rec=[]
 for c in p['components']:
  pos,v,f,n,adj,R,q=geom(c,lod);off=len(V);V.extend(pos);st=len(F);mn=1.;ro=c['role'];ulo,uhi,vlo,vhi=UVROLES[ro];lower=v.min(0);extent=np.maximum(v.max(0)-lower,1.e-9)
  for j,row in enumerate(f):
   dom=int(np.argmax(abs(n[j])));aa,bb=[i for i in range(3)if i!=dom];uv=[];co=[]
   for i in row:
    dt=(v[i]-lower)/extent;u=ulo+(uhi-ulo)*dt[aa];w=vlo+(vhi-vlo)*dt[bb]
    ns=n[adj[i]];sm=ns[(ns@n[j])>.82].sum(0);sm/=np.linalg.norm(sm);sm=R@sm
    uv.append((u,w));Uv.append((round(float(u),8),round(float(w),8)));N.append(tuple(round(float(x),7)for x in sm));co.append((off+int(i)+1,len(Uv)-1,len(N)-1))
   ar=abs(np.cross(np.asarray(uv[1])-uv[0],np.asarray(uv[2])-uv[0]));assert ar>1.e-13,(c['name'],j,ar);mn=min(mn,ar);F.append(co)
  q.update({'component':c['name'],'role':ro,'face_start':st,'face_end':len(F),'min_source_uv_area2':float(mn),'rotated_bounds':[pos.min(0).tolist(),pos.max(0).tolist()]});rec.append(q)
 um={a:i+1 for i,a in enumerate(dict.fromkeys(Uv))};nm={a:i+1 for i,a in enumerate(dict.fromkeys(N))}
 fmt=lambda a:' '.join(f'{x:.8f}'.rstrip('0').rstrip('.') if x else '0' for x in a)
 with path.open('w')as o:
  o.write(f'# Original passive formed civic environment sheet-metal geometry, exact shared material atlas, SI.\no {p["name"]}_{lod}\n')
  for v in V:o.write('v '+fmt(v)+'\n')
  for u in um:o.write('vt '+fmt(u)+'\n')
  for n in nm:o.write('vn '+fmt(n)+'\n')
  for q in rec:
   o.write('# component: '+q['component']+'\n')
   for row in F[q['face_start']:q['face_end']]:o.write('f '+' '.join(f'{i}/{um[Uv[j]]}/{nm[N[k]]}'for i,j,k in row)+'\n')
 return {'asset_id':id,'lod':lod,'file':str(path.relative_to(HOST)),'triangles':len(F),'components':rec,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
def scene(id,p):
 f=HOST/'Map001/Props'/id/f'{id}.tscn';co=p['collision'];vec=lambda a:'Vector3('+','.join(str(x)for x in a)+')'
 s=['[gd_scene load_steps=5 format=3]',f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_Near.obj" id="n"]',f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_Far.obj" id="f"]','[ext_resource type="Material" path="../B-MAILBOX-001/FensideEnamel.tres" id="m"]','[sub_resource type="BoxShape3D" id="Body"]','size = '+vec(co[3:]),f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{id}"',f'metadata/seat_mode = "{p["seat_mode"]}"','metadata/placement = "Passive decorative nonfunctional opaque enclosure, coarse static body only; no operable systems or real installation mechanics."','metadata/status = "Source-first draft held; visual, actual target scene and approval not verified."','[node name="Near" type="MeshInstance3D" parent="."]','mesh = ExtResource("n")','material_override = ExtResource("m")',f'visibility_range_end = {p["lod"]}','[node name="Far" type="MeshInstance3D" parent="."]','mesh = ExtResource("f")','material_override = ExtResource("m")',f'visibility_range_begin = {p["lod"]}','visibility_range_end = 42.0','[node name="OpaqueStaticBody" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0','[node name="BodyEnvelope" type="CollisionShape3D" parent="OpaqueStaticBody"]','position = '+vec(co[:3]),'shape = SubResource("Body")']
 f.write_text('\n'.join(s)+'\n')
if __name__=='__main__':
 import warnings;warnings.filterwarnings('ignore',category=DeprecationWarning)
 t=time.monotonic();rows=[]
 for id,p in PROPS.items():
  for l in ['Near','Far']:rows.append(write(id,p,l))
  scene(id,p)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'existing_helper_sha256':hashlib.sha256(helper.read_bytes()).hexdigest(),'guarded_atlas_regions':UVROLES,'profiles':PROPS,'results':rows},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{id:{**{k:p[k]for k in ['name','lod','seat_mode','native_seat','receiver','recess_samples','adjacent_samples','recess_min_depth','collision']},'triangles':{r['lod']:r['triangles']for r in rows if r['asset_id']==id},'role_counts':{r['lod']:{role:sum(c['triangles'] for c in r['components'] if c['role']==role) for role in UVROLES} for r in rows if r['asset_id']==id}}for id,p in PROPS.items()},'guarded_atlas_regions':UVROLES},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['lod'],r['triangles'],len(r['components']))for r in rows])
