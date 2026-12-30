"""Three original inert unlit decorative lamp fixtures: tripod floor, ceramic
table base, wall sconce. Actual hollow linen shade surfaces, passive trim and
standoff only. No functional illumination, electrical circuitry or real install design."""
from pathlib import Path
import numpy as np,math,json,time,hashlib,os,importlib.util
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host'
def mod(name,env,path):
 p=Path(os.environ.get(env,str(path)));s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
bed=mod('existing_linen_bedroom','LINEN_BEDROOM_SOURCE_HELPER',ROOT.parent/'linen-bedroom-family-firstpass/author.py')
outdoor=mod('existing_outdoor_profiles','OUTDOOR_SOURCE_HELPER',ROOT.parent/'fenside-outdoor-furniture-firstpass/author.py')
air=outdoor.air;bed.HOST=HOST;air.fenside.HOST=HOST
rect=bed.rect;box=air.box;disc=air.disc;lathe=outdoor.lathe
def shade(n,c,profile,pleats=0,amp=0):
 return {'name':n,'kind':'shade','role':'linen','grade':'linen','center':c,'profile':profile,'thickness':.0028,'pleats':pleats,'amplitude':amp}
def leg(n,lower,upper,r1,r2):
 return {'name':n,'kind':'tripod_leg','role':'wood','grain':1,'lower':lower,'upper':upper,'r1':r1,'r2':r2,'axis':1}
def add_shade_support(P,J,tag,c,y,r,stem,lamp_shade,hub_r=.022):
 # Actual passive visible frame strips attach the decorative shade shell, not
 # a physical wiring/rating/lighting setup. Separate opaque carrier ring and three bars.
 for i in range(3):
  a=i*2*math.pi/3;lo=hub_r*.65;hi=r+.001;mid=(lo+hi)*.5;n=tag+'NonfunctionalShadeCarrier'+str(i)
  P.append(box(n,(c[0]+mid*math.cos(a),y,c[1]+mid*math.sin(a)),(hi-lo,.009,.014),1,'hardware',.0025,.001,1,a))
  J.extend([(n,stem),(n,lamp_shade)])
def floor():
 P=[];J=[];ft=[]
 for i in range(3):
  a=i*2*math.pi/3+.14;x=.219*math.cos(a);z=.219*math.sin(a);ft.append((x,z))
  p='TripodLeg'+str(i);P.append(disc(p+'GroundPad',(x,.009,z),1,.037,.018,'gasket'))
  P.append(leg(p,(x,.013,z),(.043*math.cos(a),1.062,.043*math.sin(a)),.028,.020));J.extend([(p+'GroundPad',p),(p,'SolidTripodCollar')])
 P.extend([lathe('SolidTripodCollar',(0,0,0),[(1.033,0),(1.033,.064),(1.04,.076),(1.094,.074),(1.108,.046),(1.108,0)],'shell'),
  lathe('DecorativeCentralNeck',(0,0,0),[(1.09,0),(1.09,.025),(1.107,.027),(1.18,.015),(1.34,.015),(1.36,.023),(1.363,0)],'hardware'),
  shade('TallTaperedLinenShade',(0,0,0),[(1.225,.203),(1.231,.202),(1.290,.189),(1.385,.164),(1.467,.144),(1.504,.135)])])
 J.append(('SolidTripodCollar','DecorativeCentralNeck'))
 add_shade_support(P,J,'Tall',(0,0),1.235,.200,'DecorativeCentralNeck','TallTaperedLinenShade',.015)
 return P,J,ft,{'mode':'floor','receiver':[.10,.35],'shade_center':[0,0],'shade_y':[1.225,1.504],'shade_radius':[.203,.135],'open_samples':[[.06,.06],[-.06,.06],[.06,-.06]],'shell_y':1.39,'shell_probe_z':0.,'expected_side':.162,'side_min_void':.29}
def table():
 P=[disc('CeramicBaseIsolationFoot',(0,.005,0),1,.088,.010,'gasket'),
  lathe('OriginalBulgedCeladonBase',(0,0,0),[(.008,0),(.008,.083),(.014,.089),(.027,.093),(.053,.098),(.082,.100),(.112,.091),(.151,.073),(.188,.055),(.208,.039),(.219,.039),(.221,0)],'ceramic'),
  lathe('ShortPassiveMetalNeck',(0,0,0),[(.212,0),(.212,.029),(.225,.03),(.232,.021),(.282,.018),(.323,.020),(.325,0)],'shell'),
  shade('GatheredBellLinenShade',(0,0,0),[(.274,.150),(.279,.150),(.298,.147),(.333,.138),(.381,.117),(.422,.112)],12,.0018)]
 J=[('CeramicBaseIsolationFoot','OriginalBulgedCeladonBase'),('OriginalBulgedCeladonBase','ShortPassiveMetalNeck')]
 add_shade_support(P,J,'Desk',(0,0),.282,.149,'ShortPassiveMetalNeck','GatheredBellLinenShade',.018)
 return P,J,[(0,0)],{'mode':'table','receiver':[.11,.04],'shade_center':[0,0],'shade_y':[.274,.422],'shade_radius':[.150,.112],'open_samples':[[.05,.05],[-.05,.05],[.05,-.05]],'shell_y':.370,'shell_probe_z':0.,'expected_side':.122,'side_min_void':.20}
def sconce():
 P=[];J=[];ft=[(-.041,-.081),(.041,-.081),(-.041,.081),(.041,.081)]
 for i,(x,y)in enumerate(ft):
  n='OpaqueRearPad'+str(i);P.append(box(n,(x,y,.006),(.034,.032,.012),2,'gasket',.005,.001));J.append((n,'RoundedWallPlate'))
 P.extend([box('RoundedWallPlate',(0,0,.023),(.126,.220,.026),2,'shell',.025,.003),
  box('PassiveOffsetHorizontalArm',(0,-.045,.087),(.039,.036,.132),2,'shell',.006,.0017),
  lathe('PassiveUpturnedShadeStem',(0,0,.150),[(-.064,0),(-.064,.024),(-.056,.027),(-.007,.018),(.095,.015),(.122,.018),(.123,0)],'hardware'),
  shade('UpliftShortFlaredLinenShade',(0,0,.150),[(.020,.076),(.026,.077),(.071,.087),(.126,.098),(.179,.107),(.211,.113)])])
 J.extend([('RoundedWallPlate','PassiveOffsetHorizontalArm'),('PassiveOffsetHorizontalArm','PassiveUpturnedShadeStem')])
 add_shade_support(P,J,'Wall',(0,.150),.028,.078,'PassiveUpturnedShadeStem','UpliftShortFlaredLinenShade',.018)
 return P,J,ft,{'mode':'wall','receiver':[1.03,1.69],'shade_center':[0,.150],'shade_y':[.020,.211],'shade_radius':[.076,.113],'open_samples':[[.035,.185],[-.035,.185],[.035,.115]],'shell_y':.143,'shell_probe_z':.150,'expected_side':.101,'side_min_void':.17}
PROPS={}
for aid,name,fn,desc in [
 ('C-LAMP_FIXTURE-001','WestfieldTripodFloorLampArt',floor,'Original unlit tall domestic floor lamp with three physically splayed wood supports, distinct central metal carrier and hollow tapered linen shade. Passive fixed decorative piece only.'),
 ('C-LAMP_FIXTURE-002','CeladonBedsideLampArt',table,'Original shorter tabletop ornamental lamp with sculpted full rounded celadon stoneware base, actual short metal stem and gathered bell-shaped hollow linen shade. No operating components.'),
 ('C-LAMP_FIXTURE-003','BriarfordUpliftWallSconceArt',sconce,'Original compact passive wall sconce with physically separated wall plate, offset decorative arm and upward flared hollow linen shade. No lighting system or functional mounting design.')]:
 P,J,ft,feature=fn()
 if feature['mode']=='table':seats=[[0,0],[.05,0],[-.05,0],[0,.05],[0,-.05]]
 else:seats=[[x+dx,y+dy]for x,y in ft for dx,dy in [(0,0),(.012,0),(-.012,0),(0,.009),(0,-.009)]]
 PROPS[aid]={'name':name,'purpose':desc,'components':P,'joins':J,'seats':seats,'feature':feature,'lod':7.0 if feature['mode']=='floor'else 4.5,'far_cull':32.0}
orig_bed_make=bed.make
def make(c,lod):
 if c['kind'] not in ['shade','tripod_leg']:return orig_bed_make(c,lod)
 V=[];F=[];Q=[]
 if c['kind']=='tripod_leg':
  lo=np.asarray(c['lower']);hi=np.asarray(c['upper']);ra=c['r1'];rb=c['r2'];N=28 if lod=='Near'else 16
  a=lo+np.asarray([0.,.000,0.]);b=hi
  for t,r in [(0,0),(0,ra*.86),(.014,ra),(.32,ra*.86),(.70,rb*1.18),(.985,rb),(1,rb*.84),(1,0)]:
   ctr=a+(b-a)*t;row=[]
   for i in range(N if r>0 else 1):
    th=2*math.pi*i/N;row.append(len(V));V.append(ctr+np.asarray([r*math.cos(th),0,r*math.sin(th)]))
   Q.append(row)
  for a,b in zip(Q,Q[1:]):
   if len(a)==1:
    for i in range(N):F.append([a[0],b[(i+1)%N],b[i]])
   elif len(b)==1:
    for i in range(N):F.append([a[i],a[(i+1)%N],b[0]])
   else:
    for i in range(N):j=(i+1)%N;F.extend([[a[i],a[j],b[j]],[a[i],b[j],b[i]]])
  return bed.U.solid_finish(V,F,c)
 N=80 if lod=='Near'else 40;C=np.asarray(c['center']);profile=c['profile'];thick=c['thickness']
 for side,y,r in [(0,y,r)for y,r in profile]+[(1,y,r)for y,r in profile[::-1]]:
  row=[]
  for i in range(N):
   a=2*math.pi*i/N;rad=r+c['amplitude']*math.cos(a*c['pleats'])-side*thick
   row.append(len(V));V.append(C+np.asarray([rad*math.cos(a),y,rad*math.sin(a)]))
  Q.append(row)
 for a,b in zip(Q,Q[1:]+Q[:1]):
  for i in range(N):j=(i+1)%N;F.extend([[a[i],a[j],b[j]],[a[i],b[j],b[i]]])
 q={**c,'kind':'welt'};v,f,n,adj,rec=bed.U.solid_finish(V,F,q);rec['role']='linen';return v,f,n,adj,rec
bed.make=make
def write_ceramic(aid,p,lod):
 target=HOST/'Map001/Props'/aid/'meshes'/f'SM_{p["name"]}_ceramic_{lod}.obj';target.parent.mkdir(parents=True,exist_ok=True);V=[];UV=[];N=[];F=[];records=[]
 for c in p['components']:
  if c['role']!='ceramic':continue
  pos,v,f,n,adj,R,rec=outdoor.geom(c,lod);off=len(V);V.extend(pos);start=len(F);mn=1e9;lower=v.min(0);extent=np.maximum(v.max(0)-lower,1.e-9)
  for i,row in enumerate(f):
   dom=int(np.argmax(abs(n[i])));a,b=[k for k in range(3)if k!=dom];uv=[];corn=[]
   for j in row:
    dt=(v[j]-lower)/extent;u=.205+.103*dt[a];q=.31+.25*dt[b]
    normals=n[adj[j]];nn=normals[(normals@n[i])>.82].sum(0);nn/=np.linalg.norm(nn)
    uv.append((u,q));UV.append((round(float(u),8),round(float(q),8)));N.append(tuple(round(float(x),7)for x in nn));corn.append((off+int(j)+1,len(UV)-1,len(N)-1))
   a,b,z=np.asarray(uv);ar=abs((b[0]-a[0])*(z[1]-a[1])-(b[1]-a[1])*(z[0]-a[0]));assert ar>1e-13;mn=min(mn,ar);F.append(corn)
  rec.update({'component':c['name'],'role':'ceramic','face_start':start,'face_end':len(F),'min_source_uv_area2':float(mn)});records.append(rec)
 um={q:i+1 for i,q in enumerate(dict.fromkeys(UV))};nm={q:i+1 for i,q in enumerate(dict.fromkeys(N))}
 fmt=lambda a:' '.join(f'{x:.8f}'.rstrip('0').rstrip('.')if x else '0'for x in a)
 with target.open('w')as o:
  o.write(f'# Actual original rounded closed ceramic profile, exact guarded celadon source role.\no {p["name"]}_ceramic_{lod}\n')
  for q in V:o.write('v '+fmt(q)+'\n')
  for q in um:o.write('vt '+fmt(q)+'\n')
  for q in nm:o.write('vn '+fmt(q)+'\n')
  for rec in records:
   o.write('# component: '+rec['component']+'\n')
   for f in F[rec['face_start']:rec['face_end']]:o.write('f '+' '.join(f'{i}/{um[UV[j]]}/{nm[N[k]]}'for i,j,k in f)+'\n')
 return {'asset_id':aid,'lod':lod,'role':'ceramic','file':str(target.relative_to(HOST)),'triangles':len(F),'components':records,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
def scene(aid,p,roles):
 path=HOST/'Map001/Props'/aid/f'{aid}.tscn';out=['[gd_scene format=3]'];mats={'wood':'../C-TABLE-003/MAT_SellaWood.tres','linen':'../../Shared/K-FABRIC-001/MAT_URB_CurtainLinen_SharedBinding.tres','metal':'../B-MAILBOX-001/FensideEnamel.tres','ceramic':'../C-PLATE_CUP_BOTTLE-001/RookStoneware.tres'}
 for role in roles:
  out.append(f'[ext_resource type="Material" path="{mats[role]}" id="m_{role}"]')
  for lod in ['Near','Far']:out.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{role}_{lod}.obj" id="{lod}_{role}"]')
 # Passive geometric bulky floor fixture gets a limited static envelope; table
 # and wall fixtures intentionally cosmetic/nonblocking.
 if p['feature']['mode']=='floor':out.extend(['[sub_resource type="CylinderShape3D" id="FloorLowerEnvelope"]','radius = 0.220','height = 1.08'])
 out.extend([f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{aid}"','metadata/status = "Passive unlit source-first held decorative fixture; no illumination, electrical or working components, no visual/GPU approval."'])
 for lod in ['Near','Far']:
  for role in roles:
   out.extend([f'[node name="{lod}_{role}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{lod}_{role}")',f'material_override = ExtResource("m_{role}")',f'visibility_range_end = {p["lod"]if lod=="Near"else p["far_cull"]}'])
   if lod=='Far':out.append(f'visibility_range_begin = {p["lod"]}')
 if p['feature']['mode']=='floor':out.extend(['[node name="StaticDecorativeEnvelope" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0','[node name="FootprintAndLegs" type="CollisionShape3D" parent="StaticDecorativeEnvelope"]','position = Vector3(0,0.54,0)','shape = SubResource("FloorLowerEnvelope")'])
 path.write_text('\n'.join(out)+'\n')
if __name__=='__main__':
 import warnings;warnings.filterwarnings('ignore',category=DeprecationWarning)
 t=time.monotonic();rows=[]
 for aid,p in PROPS.items():
  roles=sorted(set('metal' if q['role'] in air.UVROLES else q['role']for q in p['components']))
  for lod in ['Near','Far']:
   for role in roles:
    if role=='metal':
     r=air.fenside.write(aid,{**p,'name':p['name']+'_metal','components':[c for c in p['components']if c['role']in air.UVROLES]},lod);r['role']='metal';rows.append(r)
    elif role=='ceramic':rows.append(write_ceramic(aid,p,lod))
    else:rows.append(bed.write(aid,p,lod,role))
  scene(aid,p,roles)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'profiles':PROPS,'results':rows,'metal_roles':air.UVROLES,'linen_source_repeat_m':bed.REPEAT,'ceramic_guarded_rectangle':[.205,.308,.31,.56]},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{aid:{**{k:p[k]for k in ['name','seats','feature','lod','far_cull']},'mesh_results':[{k:r[k]for k in ['role','lod','triangles','components']}for r in rows if r['asset_id']==aid]}for aid,p in PROPS.items()},'guarded_metal_roles':air.UVROLES},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['role'],r['lod'],r['triangles'],len(r['components']))for r in rows])
