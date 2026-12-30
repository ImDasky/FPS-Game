"""Original inert indoor desktop/display props: modern landscape dual foot,
portrait central pedestal, thick legacy convex-front service-room receiver.
Actual inert decorative opaque backing and separate static glass geometry, no UI,
screen content, circuitry, electronic internals, operation or working hardware."""
from pathlib import Path
import numpy as np,math,json,hashlib,time,os,importlib.util
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host'
helper=Path(os.environ.get('AIR_SOURCE_HELPER',str(ROOT.parent/'fenside-air-utility-fixtures-firstpass/author.py')))
sp=importlib.util.spec_from_file_location('exact_existing_air_profile_helper',helper);air=importlib.util.module_from_spec(sp);sp.loader.exec_module(air);air.fenside.HOST=HOST
box=air.box
def panel(n,c,size,r,bulge,role='glass'):
 return {'name':n,'kind':'curve_panel','center':c,'size':size,'radius':r,'bulge':bulge,'role':role,'axis':2}
def case(n,c,profile,role='shell'):
 return {'name':n,'kind':'case_loft','center':c,'profile':profile,'role':role,'axis':2}
def frame(P,J,y,w,h,border,z,depth,back,glass):
 # Four physically separate edge pieces with true cavity; no printed bezel.
 for tag,x,yy,s in [('L',-w/2+border/2,y,(border,h-2*border+.004,depth)),('R',w/2-border/2,y,(border,h-2*border+.004,depth)),('T',0,y+h/2-border/2,(w,border,depth)),('B',0,y-h/2+border/2,(w,border,depth))]:
  n='RaisedBezel'+tag;P.append(box(n,(x,yy,z),s,2,'liner',min(border*.27,.007),.0015));J.extend([(n,back),(n,glass)])
 J.extend([('RaisedBezelL','RaisedBezelT'),('RaisedBezelR','RaisedBezelT'),('RaisedBezelL','RaisedBezelB'),('RaisedBezelR','RaisedBezelB')])
def tv():
 y=.330
 P=[case('TaperedSteppedRearMetalHousing',(0,y,0),[(-.046,.704,.402,.016),(-.041,.727,.420,.015),(-.020,.748,.436,.016),(.008,.753,.443,.014),(.013,.749,.439,.013)]),
  box('OpaqueDarkInactivePanel',(0,y,.018),(.736,.414,.016),2,'liner',.006,.0012),
  panel('SeparateFlatGlassCover',(0,y,.031),(.742,.420,.0068),.010,0.)]
 J=[('TaperedSteppedRearMetalHousing','OpaqueDarkInactivePanel')]
 frame(P,J,y,.782,.459,.026,.017,.039,'TaperedSteppedRearMetalHousing','SeparateFlatGlassCover')
 feet=[(-.286,.006),(.286,.006)]
 for i,(x,z)in enumerate(feet):
  n='LowSplayedFoot'+str(i);P.append(box(n+'Sole',(x,.008,z),(.103,.016,.232),1,'gasket',.011,.0018))
  P.append(box(n+'Stem',(x,.061,-.009),(.048,.119,.064),1,'shell',.009,.0018))
  J.extend([(n+'Sole',n+'Stem'),(n+'Stem','TaperedSteppedRearMetalHousing')])
 return P,J,feet,{'screen_y':y,'screen_z_nom':.0344,'glass_depth_min':.0060,'glass_depth_max':.0075,'expected_screen_width':.742,'flatness_max':.00035,'mode':'flat','receiver':[.0,.025],'screen_samples':[[-.20,y],[0,y],[.20,y]],'bezel_samples':[[.379,y],[-.379,y],[0,y+.218]],'body_lower_min_y':.0}
def monitor():
 y=.408
 P=[box('WideRoundedPedestalSole',(0,.009,0),(.242,.018,.225),1,'gasket',.025,.003),
  box('SculptedStaticWeightedDeskStand',(0,.026,0),(.237,.024,.220),1,'shell',.025,.004),
  box('SeparateRearStandPost',(0,.147,-.067),(.064,.238,.052),1,'shell',.010,.002),
  box('FixedRearAttachmentBlock',(0,.251,-.041),(.087,.079,.084),2,'hardware',.008,.002),
  case('PortraitSteppedOpaqueRearFrame',(0,y,0),[(-.060,.312,.471,.016),(-.048,.336,.501,.015),(-.019,.346,.527,.014),(.011,.347,.535,.013),(.017,.339,.528,.014)]),
  box('SeparateOpaqueInactivePortraitPanel',(0,y,.021),(.323,.510,.014),2,'liner',.008,.0014),
  panel('SeparatePortraitFlatGlassCover',(0,y,.033),(.327,.514,.0072),.012,0.)]
 J=[('WideRoundedPedestalSole','SculptedStaticWeightedDeskStand'),('SculptedStaticWeightedDeskStand','SeparateRearStandPost'),('SeparateRearStandPost','FixedRearAttachmentBlock'),('FixedRearAttachmentBlock','PortraitSteppedOpaqueRearFrame'),('PortraitSteppedOpaqueRearFrame','SeparateOpaqueInactivePortraitPanel')]
 frame(P,J,y,.363,.554,.021,.020,.041,'PortraitSteppedOpaqueRearFrame','SeparatePortraitFlatGlassCover')
 return P,J,[(0,0),(.070,0),(-.070,0),(0,.075),(0,-.075)],{'screen_y':y,'screen_z_nom':.0366,'glass_depth_min':.0065,'glass_depth_max':.008,'expected_screen_width':.327,'flatness_max':.00035,'mode':'flat','receiver':[.14,.045],'screen_samples':[[-.09,y],[0,y],[.09,y]],'bezel_samples':[[.170,y],[-.170,y],[0,y+.269]],'body_lower_min_y':.0}
def legacy():
 y=.280
 P=[case('DeepTaperedLegacyOpaqueHousing',(0,y,0),[(-.230,.420,.340,.034),(-.222,.435,.355,.034),(-.183,.454,.370,.031),(-.109,.487,.395,.032),(-.045,.527,.434,.030),(.056,.550,.466,.027),(.103,.546,.460,.026)]),
  panel('PhysicallyCurvedDarkPanelBacking',(0,y,.106),(.495,.392,.011),.039,.023,'liner'),
  panel('SeparateConvexGlassCover',(0,y,.115),(.502,.399,.008),.043,.024,'glass')]
 J=[('DeepTaperedLegacyOpaqueHousing','PhysicallyCurvedDarkPanelBacking')]
 frame(P,J,y,.559,.474,.040,.112,.052,'DeepTaperedLegacyOpaqueHousing','SeparateConvexGlassCover')
 feet=[(-.195,-.126),(.195,-.126),(-.195,.073),(.195,.073)]
 for i,(x,z)in enumerate(feet):
  n='ShortSeparateCabinetSole'+str(i)
  P.extend([box(n,(x,.010,z),(.066,.020,.070),1,'gasket',.010,.002),box(n+'BodySeat',(x,.049 if i<2 else .036,z),(.058,.064 if i<2 else .038,.065),1,'shell',.008,.002)])
  J.extend([(n,n+'BodySeat'),(n+'BodySeat','DeepTaperedLegacyOpaqueHousing')])
 # Static decorative body casting inset trim on lower panel only; not controls or ventilation internals.
 P.append(box('LowSeparateCastTrim',(0,.068,.139),(.333,.023,.012),2,'shell',.004,.0013));J.append(('LowSeparateCastTrim','RaisedBezelB'))
 return P,J,feet,{'screen_y':y,'screen_z_nom':.139,'glass_depth_min':.0070,'glass_depth_max':.0095,'expected_screen_width':.502,'min_bulge_m':.014,'mode':'curved','receiver':[.025,.045],'screen_samples':[[-.195,y],[0,y],[.195,y]],'bezel_samples':[[.265,y],[-.265,y],[0,y+.221]],'body_lower_min_y':.0}
PROPS={}
for aid,name,fn,desc in [
 ('C-TV_MONITOR-001','AlderwickLandscapeDisplayArt',tv,'Original contemporary low-bezel landscape unpowered display shell with actual separate glass cover/dark blank panel, stepped rear opaque casing, two independently supported floor-facing table feet; no media or working equipment.'),
 ('C-TV_MONITOR-002','WestwayPortraitDeskMonitorArt',monitor,'Original narrow upright portrait desk monitor form with distinct weighted low stand, central rear neck and physically separate blank screen glass and opaque backing; no electronics or operating display.'),
 ('C-TV_MONITOR-003','HenswickLegacyConvexDisplayArt',legacy,'Original legacy service-room bulky display housing with progressively modeled wide front/narrow rear casing, actual curved thick glass with convex front, dark curved substrate, four independent feet, inert fixed art; no circuits or functional controls.')]:
 P,J,ft,feature=fn()
 seats=[[x+dx,z+dz]for x,z in ft for dx,dz in [(0,0),(.012,0),(-.012,0),(0,.009),(0,-.009)]] if feature['mode']!='flat'or len(ft)!=5 else ft
 PROPS[aid]={'name':name,'purpose':desc,'components':P,'joins':J,'seats':seats,'feature':feature,'lod':4.8 if aid.endswith('001')else 4.2,'far_cull':28.0}
from collections import defaultdict
def outline(w,h,r,s):
 return air.fenside.old.outline_rect(w,h,r,s)
def finish(V,F,c):
 v=np.asarray(V);f=np.asarray(F);vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 if vol<0:f=f[:,::-1];vol=-vol
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);a=np.linalg.norm(n,axis=1);assert a.min()>1e-12 and vol>0
 n/=a[:,None];edges=defaultdict(list);adj=defaultdict(list)
 for j,row in enumerate(f):
  for i in row:adj[i].append(j)
  for i,k in zip(row,np.roll(row,-1)):edges[tuple(sorted((i,k)))].append(i<k)
 e=len(v)-len(edges)+len(f);assert e==2 and all(len(q)==2 and q[0]!=q[1]for q in edges.values()),(c['name'],e)
 return v.copy(),v,f,n,adj,np.eye(3),{'component':c['name'],'role':c['role'],'triangles':len(f),'vertices':len(v),'Euler':e,'closed_edges':len(edges),'volume_m3':float(vol),'bounds':[v.min(0).tolist(),v.max(0).tolist()]}
orig=air.geom
def geom(c,lod):
 if c['kind']not in ['curve_panel','case_loft']:return orig(c,lod)
 C=np.asarray(c['center']);V=[];F=[];Q=[];s=12 if lod=='Near'else 6
 def add(a,b,z):
  V.append(C+np.asarray([a,b,z]));return len(V)-1
 if c['kind']=='case_loft':
  # closed convex rounded profiles follow actual differing Z section envelopes.
  for z,w,h,r in c['profile']:Q.append([add(x,y,z)for x,y in outline(w/2,h/2,r,s)])
  N=len(Q[0]);a=add(0,0,c['profile'][0][0]);b=add(0,0,c['profile'][-1][0])
  for i in range(N):F.append([a,Q[0][(i+1)%N],Q[0][i]])
  for q,w in zip(Q,Q[1:]):
   for i in range(N):j=(i+1)%N;F.extend([[q[i],q[j],w[j]],[q[i],w[j],w[i]]])
  for i in range(N):F.append([b,Q[-1][i],Q[-1][(i+1)%N]])
 else:
  w,h,t=c['size'];r=c['radius'];bulge=c['bulge'];a0=outline(w/2,h/2,r,s);N=len(a0);front=[];back=[]
  # Actual front/back concentric physical surface mesh. At the perimeter front
  # edge z=0 (relative), centre real bulge, back separate thickness. Fully closed perimeter.
  rs=[.16,.34,.52,.70,.86,1.]if lod=='Near'else[.25,.51,.77,1.]
  a=add(0,0,bulge+t/2);b=add(0,0,bulge-t/2)
  for scale in rs:
   zz=bulge*(1-scale*scale)
   front.append([add(x*scale,y*scale,zz+t/2)for x,y in a0]);back.append([add(x*scale,y*scale,zz-t/2)for x,y in a0])
  for i in range(N):F.append([a,front[0][i],front[0][(i+1)%N]]);F.append([b,back[0][(i+1)%N],back[0][i]])
  for sec in [front,back]:
   for l,r0 in zip(sec,sec[1:]):
    for i in range(N):
     j=(i+1)%N
     F.extend([[l[i],r0[i],r0[j]],[l[i],r0[j],l[j]]]if sec is front else [[l[i],r0[j],r0[i]],[l[i],l[j],r0[j]]])
  for i in range(N):j=(i+1)%N;a=front[-1][i];b=front[-1][j];c0=back[-1][j];d=back[-1][i];F.extend([[a,c0,b],[a,d,c0]])
 return finish(V,F,c)
air.fenside.geom=geom
def write_glass(aid,p,lod):
 target=HOST/'Map001/Props'/aid/'meshes'/f'SM_{p["name"]}_glass_{lod}.obj';target.parent.mkdir(parents=True,exist_ok=True)
 V=[];UV=[];N=[];F=[];recs=[]
 for c in p['components']:
  if c['role']!='glass':continue
  pos,v,f,n,adj,R,rec=geom(c,lod);off=len(V);V.extend(pos);st=len(F);minimum=1e9
  for j,row in enumerate(f):
   dom=int(np.argmax(abs(n[j])));a,b=[i for i in range(3)if i!=dom];uv=[];corn=[]
   for i in row:
    q=v[i];u=q[a]/.50+.23;w=q[b]/.50+.31;nn=n[adj[i]];sm=nn[(nn@n[j])>.82].sum(0);sm/=np.linalg.norm(sm);uv.append((u,w));UV.append((round(float(u),8),round(float(w),8)));N.append(tuple(round(float(x),7)for x in sm));corn.append((off+int(i)+1,len(UV)-1,len(N)-1))
   a,b,x=np.asarray(uv);area=abs((b[0]-a[0])*(x[1]-a[1])-(b[1]-a[1])*(x[0]-a[0]));assert area>1e-13,(aid,j,area);minimum=min(minimum,area);F.append(corn)
  rec.update({'face_start':st,'face_end':len(F),'min_source_uv_area2':float(minimum)});recs.append(rec)
 um={x:i+1 for i,x in enumerate(dict.fromkeys(UV))};nm={x:i+1 for i,x in enumerate(dict.fromkeys(N))}
 fmt=lambda x:' '.join(f'{a:.8f}'.rstrip('0').rstrip('.')if a else '0'for a in x)
 with target.open('w')as o:
  o.write(f'# Actual distinct closed physical glass cover thickness and convexity where applicable.\no {p["name"]}_glass_{lod}\n')
  for q in V:o.write('v '+fmt(q)+'\n')
  for q in um:o.write('vt '+fmt(q)+'\n')
  for q in nm:o.write('vn '+fmt(q)+'\n')
  for r in recs:
   o.write('# component: '+r['component']+'\n')
   for row in F[r['face_start']:r['face_end']]:o.write('f '+' '.join(f'{i}/{um[UV[j]]}/{nm[N[k]]}'for i,j,k in row)+'\n')
 return {'asset_id':aid,'lod':lod,'role':'glass','file':str(target.relative_to(HOST)),'triangles':len(F),'components':recs,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
def scene(aid,p):
 path=HOST/'Map001/Props'/aid/f'{aid}.tscn';out=['[gd_scene format=3]'];materials={'metal':'../B-MAILBOX-001/FensideEnamel.tres','glass':'res://assets/map001/architecture/A-WALL-006/MAT_URB_SeatedCommercialGlass_006.tres'}
 for role,mat in materials.items():
  out.append(f'[ext_resource type="Material" path="{mat}" id="m_{role}"]')
  for lod in ['Near','Far']:out.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{role}_{lod}.obj" id="{lod}_{role}"]')
 out +=[f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{aid}"','metadata/status = "Static unpowered decorative blank display art; no working screen/electronics/light/content, no gameplay interaction or blocking. Source-first validation held pending visual and final."']
 for lod in ['Near','Far']:
  for role in materials:
   out +=[f'[node name="{lod}_{role}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{lod}_{role}")',f'material_override = ExtResource("m_{role}")',f'visibility_range_end = {p["lod"]if lod=="Near"else p["far_cull"]}']
   if lod=='Far':out.append(f'visibility_range_begin = {p["lod"]}')
 path.write_text('\n'.join(out)+'\n')
if __name__=='__main__':
 import warnings;warnings.filterwarnings('ignore',category=DeprecationWarning)
 t=time.monotonic();rows=[]
 for aid,p in PROPS.items():
  for lod in ['Near','Far']:
   r=air.fenside.write(aid,{**p,'name':p['name']+'_metal','components':[c for c in p['components']if c['role']!='glass']},lod);r['role']='metal';rows.append(r);rows.append(write_glass(aid,p,lod))
  scene(aid,p)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'profiles':PROPS,'results':rows,'guarded_metal_roles':air.UVROLES},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{aid:{**{k:p[k]for k in ['name','seats','feature','lod','far_cull']},'mesh_results':[{k:r[k]for k in ['lod','role','triangles','components']}for r in rows if r['asset_id']==aid]}for aid,p in PROPS.items()},'guarded_metal_roles':air.UVROLES},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['role'],r['lod'],r['triangles'],len(r['components']))for r in rows])
