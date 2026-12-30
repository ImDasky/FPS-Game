"""Original environmental domestic wall art: inlaid timber relief, layered woven textile
hanging, open three-ellipse metal sculpture. Existing original materials only;
no external artwork, no commercial texture extraction or new picture texture."""
from pathlib import Path
import numpy as np,math,json,hashlib,time,os,importlib.util
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host'
def load_module(name,env,default):
 path=Path(os.environ.get(env,str(default)));s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
bed=load_module('existing_linen_bedroom','LINEN_BEDROOM_SOURCE_HELPER',ROOT.parent/'linen-bedroom-family-firstpass/author.py')
air=load_module('existing_fenside_air','FENSIDE_AIR_SOURCE_HELPER',ROOT.parent/'fenside-air-utility-fixtures-firstpass/author.py')
bed.HOST=HOST;air.fenside.HOST=HOST
rect=bed.rect;poly=bed.U.wood_make.__globals__.get('poly')
def timber_poly(n,pts,center,thick,g,bevel=.001):
 return {'name':n,'kind':'poly','points':pts,'axis':2,'ax_center':center,'thickness':thick,'grain':g,'bevel':bevel,'role':'wood'}
def pad(n,x,y,role='wood'):
 if role=='metal':return air.box(n,(x,y,.006),(.050,.038,.012),2,'gasket',.004,.001)
 return rect(n,(x,y,.006),(.047,.041,.012),2,0,.005,.0012)
def frame_parts(w,h,inset,z,thick):
 x=w/2;y=h/2;a=x-inset;b=y-inset
 return [timber_poly('MiterTop',[(-x,y),(x,y),(a,b),(-a,b)],z,thick,0),
 timber_poly('MiterBottom',[(-x,-y),(-a,-b),(a,-b),(x,-y)],z,thick,0),
 timber_poly('MiterLeft',[(-x,-y),(-x,y),(-a,b),(-a,-b)],z,thick,1),
 timber_poly('MiterRight',[(x,-y),(a,-b),(a,b),(x,y)],z,thick,1)]
def relief():
 P=frame_parts(.704,.528,.045,.027,.038)
 J=[('MiterTop','MiterLeft'),('MiterTop','MiterRight'),('MiterBottom','MiterLeft'),('MiterBottom','MiterRight')]
 back=bed.linen('OriginalLinenBacker',(0,0,.019),(.644,.468,.022),2,.010);P.append(back)
 for p in ['MiterTop','MiterBottom','MiterLeft','MiterRight']:J.append((p,'OriginalLinenBacker'))
 feet=[(-.281,-.175),(.281,-.175),(-.281,.175),(.281,.175)]
 for i,(x,y)in enumerate(feet):
  n='RearFeltLikeWoodSeat'+str(i);P.append(pad(n,x,y));J.append((n,'OriginalLinenBacker'))
 # Original abstract "river contours" wood inlay: deliberately curated asymmetric
 # peaks and two narrow bottom horizon pieces, not copied art or image.
 tops=[.026,.109,.163,.132,.066,.015,.083,.148,.102]
 bases=[-.109,-.135,-.150,-.142,-.104,-.070,-.103,-.128,-.089]
 for i,(t,b)in enumerate(zip(tops,bases)):
  x=-.257+i*.0642;l=x-.030;r=x+.030;u=t+.013*math.sin(i*1.27);v=t-.012*math.cos(i*1.6);z=.034+(.005 if i in [1,2,7]else .0015 if i in [0,4,8]else .003)
  n='IndividuallyCutRiverRelief'+str(i);P.append(timber_poly(n,[(l,b),(r,b+.008),(r,v),(l,u)],z,.019,1,.0008));J.append((n,'OriginalLinenBacker'))
 for i,(x,w,y) in enumerate([(-.159,.248,-.181),(.152,.245,-.182)]):
  n='LowHorizonInlay'+str(i);P.append(rect(n,(x,y,.035),(w,.023,.016),2,0,.003,.001));J.append((n,'OriginalLinenBacker'))
 return P,J,feet,{'type':'relief','peaks':[[-.128,.086],[-.193,.045],[.192,.06]],'flat':[[.0,.195],[.0,.062]],'mount':[.74,1.55]}
def drape_shape(x,t):
 # physically modeled original broad textile folds, narrowed fabric at the header;
 # small irregular hem hanging silhouette without stochastic noise.
 u=(x+.285)/.57;a=2*math.pi*(5*u+.10*math.sin(math.pi*t))
 y=-.309+.018*math.sin(2*math.pi*u)*((1-t)**2)+.613*t
 z=.031+(.013*(1-.74*t))*math.cos(a)+.003*math.sin(2*math.pi*t+1.3*u)
 return y,z
def drape_part(n,xextent,low,high,zshift,thick,main=False):
 return {'name':n,'kind':'drape','role':'linen','grade':'linen','extent':xextent,'low':low,'high':high,'zshift':zshift,'thick':thick,'main':main}
def hanging():
 P=[rect('SolidHeaderRail',(0,.300,.022),(.644,.070,.032),2,0,.009,.002)]
 J=[];feet=[(-.261,.30),(.261,.30)]
 for i,(x,y)in enumerate(feet):
  n='RearHeaderPad'+str(i);P.append(pad(n,x,y));J.append((n,'SolidHeaderRail'))
 P.append(drape_part('OriginalPleatedHanging',.285,[0.,0.],[1.,0.],0.,.005,True));J.append(('OriginalPleatedHanging','SolidHeaderRail'))
 P.extend([drape_part('SeparateRaisedDiagonalRibbon_A',.252,[.24,.17],[.29,.17],.003,.004),drape_part('SeparateRaisedDiagonalRibbon_B',.252,[.48,-.13],[.53,-.13],.003,.004),drape_part('SeparateSewnLowerHem',.276,[.015,0.],[.075,0.],.002,.004)])
 J.extend([(n,'OriginalPleatedHanging')for n in ['SeparateRaisedDiagonalRibbon_A','SeparateRaisedDiagonalRibbon_B','SeparateSewnLowerHem']])
 return P,J,feet,{'type':'textile','fold_ray_y':-.145,'mount':[1.14,1.51]}
def elliptical(n,c,r,tube=.007):
 return {'name':n,'kind':'ellipse_ring','role':'hardware','axis':2,'center':c,'radii':r,'tube':tube}
def sculpture():
 P=[];J=[];feet=[(-.213,-.105),(.213,-.105),(-.213,.105),(.213,.105)]
 for tag,y in [('Top',.105),('Bottom',-.105)]:P.append(air.box('RearOpenCarrier'+tag,(0,y,.014),(.584,.025,.014),2,'shell',.004,.001))
 for i,(x,y)in enumerate(feet):
  n='NonprintedRearSupportPad'+str(i);P.append(pad(n,x,y,'metal'));J.append((n,'RearOpenCarrierTop'if y>0 else'RearOpenCarrierBottom'))
 for i,(x,y,z,rx,ry) in enumerate([(-.152,.018,.033,.132,.198),(0.,-.022,.049,.148,.172),(.153,.035,.066,.132,.158)]):
  n='DistinctRaisedEllipse'+str(i);P.append(elliptical(n,(x,y,z),(rx,ry),.007))
  for tag,yy in [('Top',.105),('Bottom',-.105)]:
   xx=x+((-1 if i==0 else 1 if i==2 else (-1 if tag=='Top'else 1))*rx*math.sqrt(1-((yy-y)/ry)**2))
   # actual passive geometric mount with Z protrusion to each ellipse; no active hardware.
   k=n+tag+'Seat';P.append(air.box(k,(xx,yy,(.015+z)/2),(.020,.020,z-.015+.010),2,'shell',.003,.001))
   J.extend([(k,n),(k,'RearOpenCarrier'+tag)])
 return P,J,feet,{'type':'sculpture','void_tests':[[0,.035],[-.217,.025],[.217,.075]],'solid_tests':[[-.284,.018],[.0,.150],[.285,.035]],'mount':[.94,1.57]}
PROPS={}
for aid,name,fn,desc in [
 ('C-PICTURE_ART-001','RiverfoldMiteredTimberRelief',relief,'Original framed domestic abstract river-contour wood inlay with physically cut unequal-depth pieces, actual mitered timber frame and textured linen backing. No copied artwork or signage.'),
 ('C-PICTURE_ART-002','HarewickPleatedWovenWallHanging',hanging,'Original unframed rectangular domestic wall textile, real broad hanging folds and irregular hem, physically raised intersecting textile ribbons, fixed timber header with passive rear support pads.'),
 ('C-PICTURE_ART-003','OrbitsThreeOpenMetalEllipses',sculpture,'Original open wall sculpture with three differently sized and offset raised ellipse rings, two rear slim carriers and actual separate mount fittings; visible voids and layered depth, not a plaque/sign or printed picture.')]:
 P,J,ft,feat=fn();seats=[[x+dx,y+dy]for x,y in ft for dx,dy in [(0,0),(.012,0),(-.012,0),(0,.009),(0,-.009)]]
 PROPS[aid]={'name':name,'purpose':desc,'components':P,'joins':J,'seats':seats,'feature':feat,'lod':6.0}
orig_bed_make=bed.make
def make(c,lod):
 if c['kind']!='drape':return orig_bed_make(c,lod)
 nx=40 if lod=='Near'else 24;ny=(30 if lod=='Near'else 18)if c['main'] else (8 if lod=='Near'else 5);xs=np.linspace(-c['extent'],c['extent'],nx+1);V=[];F=[];Q=[]
 for side in range(2):
  for j in range(ny+1):
   q=[]
   for i,x in enumerate(xs):
    u=(x+.285)/.57;lo=c['low'][0]+c['low'][1]*(u-.5);hi=c['high'][0]+c['high'][1]*(u-.5);t=lo+(hi-lo)*j/ny
    y,z=drape_shape(x,t);q.append(len(V));V.append((x,y,z+c['zshift']-side*c['thick']))
   Q.append(q)
 for side in range(2):
  s=side*(ny+1)
  for j in range(ny):
   for i in range(nx):
    a=Q[s+j][i];b=Q[s+j][i+1];c0=Q[s+j+1][i+1];d=Q[s+j+1][i]
    F.extend([[a,b,c0],[a,c0,d]]if side==0 else[[a,c0,b],[a,d,c0]])
 s=ny+1
 # Close each perimeter with consistent edge directions. True front/back physical thickness.
 for j in range(ny):
  a,b=Q[j][0],Q[j+1][0];a0,b0=Q[s+j][0],Q[s+j+1][0];F.extend([[a,b,b0],[a,b0,a0]])
  a,b=Q[j][nx],Q[j+1][nx];a0,b0=Q[s+j][nx],Q[s+j+1][nx];F.extend([[a,b0,b],[a,a0,b0]])
 for i in range(nx):
  a,b=Q[0][i],Q[0][i+1];a0,b0=Q[s][i],Q[s][i+1];F.extend([[a,b0,b],[a,a0,b0]])
  a,b=Q[ny][i],Q[ny][i+1];a0,b0=Q[s+ny][i],Q[s+ny][i+1];F.extend([[a,b,b0],[a,b0,a0]])
 return bed.U.solid_finish(V,F,c)
bed.make=make
orig_air_geom=air.geom
def metal_geom(c,lod):
 if c['kind']!='ellipse_ring':return orig_air_geom(c,lod)
 C=np.asarray(c['center']);rx,ry=c['radii'];r=c['tube'];N=80 if lod=='Near'else 40;S=10 if lod=='Near'else 6;V=[];F=[]
 for i in range(N):
  a=2*math.pi*i/N;p=np.asarray([rx*math.cos(a),ry*math.sin(a)]);norm=np.asarray([math.cos(a)/rx,math.sin(a)/ry]);norm/=np.linalg.norm(norm)
  for j in range(S):
   b=2*math.pi*j/S;q=p+norm*r*math.cos(b);V.append(C+np.asarray([q[0],q[1],r*math.sin(b)]))
 for i in range(N):
  for j in range(S):
   a=i*S+j;b=(i+1)%N*S+j;c0=(i+1)%N*S+(j+1)%S;d=i*S+(j+1)%S;F.extend([[a,b,c0],[a,c0,d]])
 q={**c,'kind':'welt'};v,f,n,adj,rec=bed.U.solid_finish(V,F,q);rec['role']=c['role'];return v.copy(),v,f,n,adj,np.eye(3),rec
air.fenside.geom=metal_geom
def scene(aid,p,roles):
 path=HOST/'Map001/Props'/aid/f'{aid}.tscn';out=['[gd_scene format=3]'];mats={'wood':'../C-TABLE-003/MAT_SellaWood.tres','linen':'../../Shared/K-FABRIC-001/MAT_URB_CurtainLinen_SharedBinding.tres','metal':'../B-MAILBOX-001/FensideEnamel.tres'}
 for role in roles:
  out.append(f'[ext_resource type="Material" path="{mats[role]}" id="m_{role}"]')
  for lod in ['Near','Far']:out.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{role}_{lod}.obj" id="{lod}_{role}"]')
 out.extend([f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{aid}"','metadata/status = "Native source-first held decorative asset. Not a collision obstruction or gameplay interaction. Visual/GPU/whole map approval unverified."'])
 for lod in ['Near','Far']:
  for role in roles:
   out.extend([f'[node name="{lod}_{role}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{lod}_{role}")',f'material_override = ExtResource("m_{role}")',f'visibility_range_end = {p["lod"]if lod=="Near"else 28.0}'])
   if lod=='Far':out.append(f'visibility_range_begin = {p["lod"]}')
 path.write_text('\n'.join(out)+'\n')
if __name__=='__main__':
 import warnings;warnings.filterwarnings('ignore',category=DeprecationWarning)
 t=time.monotonic();rows=[]
 for aid,p in PROPS.items():
  roles=['metal']if p['feature']['type']=='sculpture'else ['wood','linen']
  for lod in ['Near','Far']:
   for role in roles:
    if role=='metal':
     r=air.fenside.write(aid,{**p,'name':p['name']+'_metal'},lod);r['role']='metal';rows.append(r)
    else:rows.append(bed.write(aid,p,lod,role))
  scene(aid,p,roles)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'profiles':PROPS,'results':rows,'linen_source_repeat_m':bed.REPEAT,'metal_roles':air.UVROLES},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{aid:{**{k:p[k]for k in ['name','seats','feature','lod']},'mesh_results':[{k:r[k]for k in ['role','lod','triangles','components']}for r in rows if r['asset_id']==aid]}for aid,p in PROPS.items()},'guarded_metal_roles':air.UVROLES},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['role'],r['lod'],r['triangles'],len(r['components']))for r in rows])
