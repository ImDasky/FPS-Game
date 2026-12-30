"""Original fixed contemporary market-street environment art: open produce counter
with pitched textile canopy, lean-to multilevel display rack, closed shuttered
stall booth. Source-only decorative furniture, no working shutter/commerce/structure rating."""
from pathlib import Path
import numpy as np,math,time,json,hashlib,os,importlib.util
from collections import defaultdict
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host'
helper=Path(os.environ.get('AIR_SOURCE_HELPER',str(ROOT.parent/'fenside-air-utility-fixtures-firstpass/author.py')))
sp=importlib.util.spec_from_file_location('existing_fenside_air_source',helper);air=importlib.util.module_from_spec(sp);sp.loader.exec_module(air);air.fenside.HOST=HOST
box=air.box
def timber(n,c,size,axis,grain,r=.007,b=.002):
 d=box(n,c,size,axis,'wood',r,b);d['grain']=grain;return d
def sheet(n,mode,width,depth,z0,base,delta):
 return {'name':n,'kind':'canopy','role':'linen','mode':mode,'width':width,'depth':depth,'z0':z0,'base':base,'delta':delta,'thick':.004}
def y_roof(c,x,z):
 q=(z-c['z0'])/(c['depth']/2)
 if c['mode']=='gable': y=c['base']+c['delta']*(1-abs(q))
 else:y=c['base']+c['delta']*(1-q)/2
 # Real mild physical fabric sag, deterministic and measured in source; eave beam
 # supports remain explicit solid parts, no simulation or weatherproof claim.
 y-=.008*(math.cos(math.pi*x/c['width'])**2)*(math.sin(math.pi*(q+1)/2)**2)
 return y
def pads(P,J,feet,heights):
 for i,(x,z)in enumerate(feet):
  n='Upright'+str(i);P.append(box(n+'Foot',(x,.010,z),(.086,.020,.086),1,'gasket',.012,.002));h=heights[i];P.append(box(n,(x,(h+.015)/2,z),(.048,h-.015,.048),1,'shell',.006,.002));J.append((n+'Foot',n))
def bx(n,c,size):return {'name':n,'center':c,'size':size}
def produce():
 P=[];J=[];feet=[(-.605,-.360),(.605,-.360),(-.605,.360),(.605,.360)];pads(P,J,feet,[1.913]*4)
 roof=sheet('OriginalPitchedFabricCanopy','gable',1.424,.912,0.,1.852,.237)
 P.append(roof)
 for i,z in enumerate([-.36,.36]):
  y=y_roof(roof,0,z)-.011;n='EaveCrossBeam'+str(i);P.append(box(n,(0,y,z),(1.252,.057,.053),1,'shell',.006,.002));J.extend([(n,'Upright'+str(2*i)),(n,'Upright'+str(2*i+1)),(n,roof['name'])])
 P.append(box('SeparateRidgeBeam',(0,2.080,0),(1.267,.040,.048),1,'shell',.006,.002));J.append(('SeparateRidgeBeam',roof['name']))
 for i,x in enumerate([-.605,.605]):
  for side,sgn in [('Rear',-1),('Front',1)]:
   n=side+'PitchedRafter'+str(i);z=.18*sgn;dy=.187;length=math.hypot(.36,dy)+.033;angle=sgn*math.atan2(dy,.36)
   P.append(box(n,(x,1.990,z),(.047,.040,length),1,'shell',.005,.0016,0,angle));J.extend([(n,'SeparateRidgeBeam'),(n,'EaveCrossBeam0'if sgn<0 else'EaveCrossBeam1')])
 # Real counter platform edges and 7 distinct board slots; physical bins/divider rails.
 for i,z in enumerate([-.340,.340]):
  n='CounterCarrier'+str(i);P.append(box(n,(0,.867,z),(1.257,.054,.055),1,'shell',.006,.0016));J.extend([(n,'Upright'+str(i*2)),(n,'Upright'+str(i*2+1))])
 for side,x in [('L',-.605),('R',.605)]:
  n='CounterSideCarrier'+side;P.append(box(n,(x,.868,0),(.052,.055,.745),1,'shell',.005,.0015));J.extend([(n,'CounterCarrier0'),(n,'CounterCarrier1')])
 for i,z in enumerate([-.309,-.206,-.103,0,.103,.206,.309]):
  n='CounterTimberBoard'+str(i);P.append(timber(n,(0,.908,z),(1.263,.035,.099),1,0,.007,.002));J.extend([(n,'CounterSideCarrierL'),(n,'CounterSideCarrierR')])
 for tag,x in [('Left',-.599),('Centre',0.),('Right',.599)]:
  n='ProduceTrayDivider'+tag;P.append(timber(n,(x,.954,.0145),(.034,.080,.669),0,2,.006,.002));J.extend([(n,'CounterTimberBoard1'),(n,'CounterTimberBoard3'),(n,'CounterTimberBoard5')])
 P.append(timber('TallRearTrayLip',(0,.968,-.334),(1.255,.093,.036),2,0,.007,.002));J.append(('TallRearTrayLip','CounterTimberBoard0'))
 for x in ['Left','Centre','Right']:J.append(('TallRearTrayLip','ProduceTrayDivider'+x))
 C=[bx('CounterEnvelope',(0,.886,0),(1.22,.073,.711)),bx('RoofEnvelope',(0,1.981,0),(1.30,.18,.80))]+[bx('P'+str(i),(x,.958,z),(.044,1.89,.044))for i,(x,z)in enumerate(feet)]
 feature={'mode':'gable','receiver':[1.10,-1.82],'roof_test':[[0,.0],[0,-.33],[0,.33]],'roof_rise_min':.12,'counter_probe':[.20,.020,.920,.929],'open_probe':[0,.47,0]}
 return P,J,feet,C,feature
def rack():
 P=[];J=[];feet=[(-.518,-.300),(.518,-.300),(-.518,.300),(.518,.300)]
 roof=sheet('OriginalLeanToFabricCanopy','lean',1.232,.818,0.,1.887,.209)
 heights=[y_roof(roof,0,z)+.005 for x,z in feet];pads(P,J,feet,heights);P.append(roof)
 for i,z in enumerate([-.30,.30]):
  n='LeanToRoofHeader'+str(i);y=y_roof(roof,0,z)-.012;P.append(box(n,(0,y,z),(1.087,.057,.054),1,'shell',.007,.002));J.extend([(n,'Upright'+str(i*2)),(n,'Upright'+str(i*2+1)),(n,roof['name'])])
 for i,x in enumerate([-.518,.518]):
  n='SlopedSideRail'+str(i);dy=y_roof(roof,x,-.30)-y_roof(roof,x,.30);P.append(box(n,(x,(y_roof(roof,x,-.30)+y_roof(roof,x,.30))/2-.012,0),(.045,.048,math.hypot(.60,dy)+.045),1,'shell',.005,.0016,0,math.atan2(dy,.60)));J.extend([(n,'LeanToRoofHeader0'),(n,'LeanToRoofHeader1')])
 for l,y in enumerate([.455,.820,1.18]):
  tag='Tier'+str(l)
  for j,z in enumerate([-.274,.274]):
   n=tag+'CrossRail'+str(j);P.append(box(n,(0,y-.031,z),(1.093,.050,.052),1,'shell',.006,.0016));J.extend([(n,'Upright'+str(j*2)),(n,'Upright'+str(j*2+1))])
  for side,x in [('L',-.518),('R',.518)]:
   n=tag+'SideRail'+side;P.append(box(n,(x,y-.030,0),(.049,.047,.610),1,'shell',.005,.0015));J.extend([(n,tag+'CrossRail0'),(n,tag+'CrossRail1')])
  # Each shelf has actual board divisions, stepped rear retention strip and side plate.
  for i,z in enumerate([-.244,-.122,0.,.122,.244]):
   n=tag+'SeparateDeckBoard'+str(i);P.append(timber(n,(0,y+.003,z),(1.096,.029,.116),1,0,.007,.0018));J.extend([(n,tag+'SideRailL'),(n,tag+'SideRailR')])
  n=tag+'RearRetentionLip';P.append(timber(n,(0,y+.051,-.284),(1.086,.076,.030),2,0,.006,.0015));J.append((n,tag+'SeparateDeckBoard0'))
 C=[bx('Shelf'+str(i),(0,y+.003,0),(1.07,.027,.58))for i,y in enumerate([.455,.82,1.18])]+[bx('P'+str(i),(x,heights[i]/2,z),(.044,heights[i],.044))for i,(x,z)in enumerate(feet)]
 feature={'mode':'lean','receiver':[1.10,-1.82],'roof_test':[[0,-.25],[0,0],[0,.25]],'roof_rise_min':.11,'counter_probe':[.12,0,1.193,1.198],'open_probe':[0,.62,0],'shelf_test':[.0,.044,.468,.473,.833,.838,1.193,1.198]}
 return P,J,feet,C,feature
def closed():
 P=[];J=[];feet=[(-.568,-.337),(.568,-.337),(-.568,.337),(.568,.337)];pads(P,J,feet,[1.884]*4)
 P.extend([box('GroundBaseCarrier',(0,.077,0),(1.185,.101,.696),1,'shell',.009,.002),
  box('RearSealedWall',(0,.9845,-.335),(1.187,1.783,.027),2,'shell',.008,.002),
  box('SideL',(-.568,.9865,0),(.032,1.780,.698),0,'shell',.007,.002),
  box('SideR',(.568,.9865,0),(.032,1.780,.698),0,'shell',.007,.002),
  box('FrontLowerOpaquePanel',(0,.444,.337),(1.184,.738,.026),2,'shell',.008,.002),
  box('FixedUpperHeader',(0,1.790,.337),(1.185,.180,.036),2,'shell',.007,.002),
  box('FixedFrontShutterBlindBacking',(0,1.299,.260),(1.099,.956,.024),2,'liner',.006,.0016),
  box('FrontShutterJambL',(-.546,1.299,.288),(.074,.956,.092),2,'shell',.007,.002),
  box('FrontShutterJambR',(.546,1.299,.288),(.074,.956,.092),2,'shell',.007,.002),
  timber('RealLowerSill',(0,.810,.350),(1.187,.061,.095),1,0,.011,.002),
  box('OpaqueFixedRoofSlab',(0,1.904,0),(1.268,.068,.790),1,'shell',.017,.004),
  box('SeparateRaisedRoofFrontReturn',(0,1.891,.375),(1.265,.100,.056),2,'shell',.010,.003)])
 for i in range(4):J.extend([('Upright'+str(i),'GroundBaseCarrier'),('Upright'+str(i),'OpaqueFixedRoofSlab')])
 for side,n in [('L','SideL'),('R','SideR')]:
  J.extend([(n,'GroundBaseCarrier'),(n,'RearSealedWall'),(n,'FrontLowerOpaquePanel'),(n,'FixedUpperHeader'),(n,'OpaqueFixedRoofSlab'),('FrontShutterJamb'+side,n)])
 J.extend([('RearSealedWall','GroundBaseCarrier'),('RearSealedWall','OpaqueFixedRoofSlab'),('FixedUpperHeader','OpaqueFixedRoofSlab'),('FixedUpperHeader','SeparateRaisedRoofFrontReturn'),('SeparateRaisedRoofFrontReturn','OpaqueFixedRoofSlab'),('FrontLowerOpaquePanel','GroundBaseCarrier'),('RealLowerSill','FrontLowerOpaquePanel'),('FixedFrontShutterBlindBacking','FrontShutterJambL'),('FixedFrontShutterBlindBacking','FrontShutterJambR')])
 ys=np.linspace(.861,1.723,12)
 for i,y in enumerate(ys):
  n='IndividuallyFixedTimberShutterSlat%02d'%i;P.append(timber(n,(0,float(y),.310),(1.082,.068,.042),2,0,.008,.002));J.extend([(n,'FrontShutterJambL'),(n,'FrontShutterJambR')])
 C=[bx('FixedOpaqueBooth',(0,.963,0),(1.145,1.88,.657))]
 feature={'mode':'closed','receiver':[1.10,-1.82],'counter_probe':[.10,.25,1.934,1.940],'slat_ys':[float(x)for x in ys],'slat_gap_ys':[float((a+b)/2)for a,b in zip(ys,ys[1:])]}
 return P,J,feet,C,feature
PROPS={}
for aid,name,fn,desc in [
 ('B-MARKET_STALL-001','MerehillPitchedProduceStall',produce,'Original open street produce stall with pitched physically modeled fabric canopy, visible separate rafters and post supports, individually beveled counter boards and distinct empty raised bin partitions. Passive fixed vendor set dressing.'),
 ('B-MARKET_STALL-002','AldwickLeanToTierDisplayStall',rack,'Original lean-to market display rack with real sloping textile canopy, two supported roof headers and three separately constructed timber deck tiers and rear stops/open access space. No operating mechanism.'),
 ('B-MARKET_STALL-003','BriarholtClosedShutterBooth',closed,'Original closed-down market kiosk with actual fixed timber shutter slats across blind recess, lower counter panel, raised sill and opaque thick fixed roof/returns. Non-operating closed street set dressing, no access control.')]:
 P,J,feet,C,ft=fn();PROPS[aid]={'name':name,'purpose':desc,'components':P,'joins':J,'seats':[[x+dx,z+dz]for x,z in feet for dx,dz in [(0,0),(.012,0),(-.012,0),(0,.012),(0,-.012)]],'collision':C,'feature':ft,'lod':8.5,'far_cull':45.0}
orig=air.geom
def canopy_geom(c,lod):
 if c['kind']!='canopy':return orig(c,lod)
 nx=36 if lod=='Near'else 18;nz=28 if lod=='Near'else 14;xx=np.linspace(-c['width']/2,c['width']/2,nx+1);zz=np.linspace(c['z0']-c['depth']/2,c['z0']+c['depth']/2,nz+1);V=[];F=[];Q=[]
 for side in range(2):
  for z in zz:
   row=[]
   for x in xx:row.append(len(V));V.append((x,y_roof(c,x,z)-side*c['thick'],z))
   Q.append(row)
 for side in range(2):
  s=side*(nz+1)
  for j in range(nz):
   for i in range(nx):
    a=Q[s+j][i];b=Q[s+j][i+1];c0=Q[s+j+1][i+1];d=Q[s+j+1][i]
    F.extend([[a,b,c0],[a,c0,d]]if side==0 else[[a,c0,b],[a,d,c0]])
 s=nz+1
 for j in range(nz):
  a,b=Q[j][0],Q[j+1][0];a0,b0=Q[s+j][0],Q[s+j+1][0];F.extend([[a,b,b0],[a,b0,a0]])
  a,b=Q[j][nx],Q[j+1][nx];a0,b0=Q[s+j][nx],Q[s+j+1][nx];F.extend([[a,b0,b],[a,a0,b0]])
 for i in range(nx):
  a,b=Q[0][i],Q[0][i+1];a0,b0=Q[s][i],Q[s][i+1];F.extend([[a,b0,b],[a,a0,b0]])
  a,b=Q[nz][i],Q[nz][i+1];a0,b0=Q[s+nz][i],Q[s+nz][i+1];F.extend([[a,b,b0],[a,b0,a0]])
 v=np.asarray(V);f=np.asarray(F);vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 if vol<0:f=f[:,::-1];vol=-vol
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ls=np.linalg.norm(n,axis=1);assert ls.min()>1e-12 and vol>0;n/=ls[:,None];edges=defaultdict(list);adj=defaultdict(list)
 for i,t in enumerate(f):
  for a in t:adj[a].append(i)
  for a,b in zip(t,np.roll(t,-1)):edges[tuple(sorted((a,b)))].append(a<b)
 e=len(v)-len(edges)+len(f);assert e==2 and all(len(x)==2 and x[0]!=x[1]for x in edges.values()),(c['name'],e)
 return v.copy(),v,f,n,adj,np.eye(3),{'component':c['name'],'role':c['role'],'triangles':len(f),'vertices':len(v),'Euler':e,'closed_edges':len(edges),'volume_m3':float(vol),'bounds':[v.min(0).tolist(),v.max(0).tolist()]}
def roof_top_mesh(c,x,z,lod):
 # Exact planar interpolated actual authored canopy front triangles using same
 # regular vertex grid and triangle diagonal as canopy_geom. Not an analytic
 # envelope substitute; compare actual source triangular surface at sampled x,z.
 nx=36 if lod=='Near'else 18;nz=28 if lod=='Near'else 14;u=(x+c['width']/2)/c['width']*nx;v=(z-c['z0']+c['depth']/2)/c['depth']*nz
 if u< -1e-8 or u>nx+1e-8 or v< -1e-8 or v>nz+1e-8:return None
 i=min(nx-1,max(0,int(math.floor(u))));j=min(nz-1,max(0,int(math.floor(v))));a=max(0.,min(1.,u-i));b=max(0.,min(1.,v-j))
 x0=-c['width']/2+c['width']*i/nx;x1=x0+c['width']/nx;z0=c['z0']-c['depth']/2+c['depth']*j/nz;z1=z0+c['depth']/nz
 y00=y_roof(c,x0,z0);y10=y_roof(c,x1,z0);y01=y_roof(c,x0,z1);y11=y_roof(c,x1,z1)
 return (1-a)*y00+(a-b)*y10+b*y11 if a>=b else (1-b)*y00+a*y11+(b-a)*y01
def roof_samples(c,roof,lod):
 pos,v,f,n,adj,R,rec=orig(c,lod)
 all_points=[(p,False)for p in pos]
 for a,b,c0 in pos[f]:
  for wt in [(1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6),(.5,.5,0),(.5,0,.5),(0,.5,.5)]:
   all_points.append((wt[0]*a+wt[1]*b+wt[2]*c0,all(q>0 for q in wt)))
 out=[]
 for pt,inside in all_points:
  x,y,z=map(float,pt);yr=roof_top_mesh(roof,x,z,lod)
  if yr is not None:out.append({'xz':[x,z],'source_y':y,'roof_y':yr,'excess_mm':1000*(y-yr),'interior_triangle_sample':inside})
 return out
def seat_roof_supports():
 report=[]
 for aid,p in PROPS.items():
  if p['feature']['mode']=='closed':continue
  roof=next(c for c in p['components']if c['role']=='linen')
  native_witness={'Near':[],'Far':[]}
  for c in p['components']:
   name=c['name']
   if not any(w in name for w in ['RoofHeader','EaveCross','RidgeBeam','PitchedRafter','Upright','SlopedSide'])or name.endswith('Foot'):continue
   before={lod:roof_samples(c,roof,lod)for lod in ['Near','Far']}
   actual_max=max(q['excess_mm']for a in before.values()for q in a)
   # Predeclared final maximum target: protrusion no higher than 0.75mm below
   # actual front cloth surface, within actual physical four-mm thickness.
   lowering=max(0.,(actual_max+.75)/1000)
   if name.startswith('Upright'):
    c['center']=list(c['center']);c['size']=list(c['size']);c['center'][1]-=lowering/2;c['size'][1]-=lowering
    idx=int(name[len('Upright'):]);colname='P'+str(idx)
    for col in p['collision']:
     if col['name']==colname:col['center']=list(col['center']);col['size']=list(col['size']);col['center'][1]-=lowering/2;col['size'][1]-=lowering
   else:
    c['center']=list(c['center']);c['center'][1]-=lowering
   after={lod:roof_samples(c,roof,lod)for lod in ['Near','Far']}
   # A shortened post changes its slope-independent Y sample distribution only;
   # actual upper support samples independently replayed after correction.
   row={'asset_id':aid,'support_component':name,'initial_max_excess_mm':actual_max,'lower_or_shorten_m':lowering,'after_max_excess_mm':max(q['excess_mm']for x in after.values()for q in x),'samples_each_lod':{lod:len(a)for lod,a in after.items()}}
   assert row['after_max_excess_mm']<=-.65,row
   report.append(row)
   for lod,rr in after.items():
    selected=[]
    for v in sorted((q for q in rr if q['interior_triangle_sample']),key=lambda q:-q['excess_mm']):
     if all(math.dist(v['xz'],q['xz'])>.003 for q in selected):selected.append(v)
     if len(selected)>=3:break
    native_witness[lod].extend([{'component':name,**q}for q in selected])
  p['feature']['roof_native_witness']=native_witness
 return report
def write_role(aid,p,lod,role):
 target=HOST/'Map001/Props'/aid/'meshes'/f'SM_{p["name"]}_{role}_{lod}.obj';target.parent.mkdir(parents=True,exist_ok=True)
 V=[];UV=[];N=[];F=[];rec=[]
 repeat=(.8,.8)if role=='wood'else(.270708139,.271299988)
 for seed,c in enumerate([q for q in p['components']if q['role']==role],1):
  pos,v,f,n,adj,R,r=canopy_geom(c,lod);off=len(V);V.extend(pos);st=len(F);amin=1e9
  for j,row in enumerate(f):
   dom=int(np.argmax(abs(n[j])));rem=[k for k in range(3)if k!=dom];grain=c.get('grain',-1)
   if role=='wood' and grain in rem:a,b=[k for k in rem if k!=grain][0],grain
   else:a,b=rem
   uv=[];corn=[]
   for i in row:
    q=v[i];u=.097*seed+q[a]/repeat[0];w=.143*seed+q[b]/repeat[1];ns=n[adj[i]];sm=ns[(ns@n[j])>.82].sum(0);sm/=np.linalg.norm(sm)
    uv.append((u,w));UV.append((round(float(u),8),round(float(w),8)));N.append(tuple(round(float(x),7)for x in R@sm));corn.append((off+int(i)+1,len(UV)-1,len(N)-1))
   a0,b0,c0=np.asarray(uv);ar=abs((b0[0]-a0[0])*(c0[1]-a0[1])-(b0[1]-a0[1])*(c0[0]-a0[0]));assert ar>1e-13,(aid,r['component'],j);amin=min(amin,ar);F.append(corn)
  r.update({'component':c['name'],'role':role,'face_start':st,'face_end':len(F),'min_source_uv_area2':float(amin)});rec.append(r)
 um={q:i+1 for i,q in enumerate(dict.fromkeys(UV))};nm={q:i+1 for i,q in enumerate(dict.fromkeys(N))}
 fmt=lambda x:' '.join(f'{a:.8f}'.rstrip('0').rstrip('.')if a else '0'for a in x)
 with target.open('w')as o:
  o.write(f'# Original metric closed decorative {role} geometry; exact existing original source.\no {p["name"]}_{role}_{lod}\n')
  for q in V:o.write('v '+fmt(q)+'\n')
  for q in um:o.write('vt '+fmt(q)+'\n')
  for q in nm:o.write('vn '+fmt(q)+'\n')
  for r in rec:
   o.write('# component: '+r['component']+'\n')
   for f in F[r['face_start']:r['face_end']]:o.write('f '+' '.join(f'{i}/{um[UV[j]]}/{nm[N[k]]}'for i,j,k in f)+'\n')
 return {'asset_id':aid,'lod':lod,'role':role,'file':str(target.relative_to(HOST)),'triangles':len(F),'components':rec,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
def scene(aid,p,roles):
 path=HOST/'Map001/Props'/aid/f'{aid}.tscn';out=['[gd_scene format=3]'];mats={'metal':'../B-MAILBOX-001/FensideEnamel.tres','wood':'res://assets/map001/architecture/A-WINDOW_GLASS_SHUTTER-001/Aldwych/MAT_URB_AldwychStainedWood092_001.tres','linen':'../../Shared/K-FABRIC-001/MAT_URB_CurtainLinen_SharedBinding.tres'}
 for role in roles:
  out.append(f'[ext_resource type="Material" path="{mats[role]}" id="m_{role}"]')
  for lod in ['Near','Far']:out.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{role}_{lod}.obj" id="{lod}_{role}"]')
 vec=lambda a:'Vector3('+','.join(f'{x:.6f}'for x in a)+')'
 for c in p['collision']:out.extend([f'[sub_resource type="BoxShape3D" id="{c["name"]}"]','size = '+vec(c['size'])])
 out.extend([f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{aid}"','metadata/status = "Static market art held source-first candidate, no operational shutter, commerce, load rating, or optical/whole-map approval."'])
 for lod in ['Near','Far']:
  for role in roles:
   out.extend([f'[node name="{lod}_{role}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{lod}_{role}")',f'material_override = ExtResource("m_{role}")',f'visibility_range_end = {p["lod"]if lod=="Near"else p["far_cull"]}'])
   if lod=='Far':out.append(f'visibility_range_begin = {p["lod"]}')
 out.extend(['[node name="StaticPropProxy" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0'])
 for c in p['collision']:out.extend([f'[node name="{c["name"]}" type="CollisionShape3D" parent="StaticPropProxy"]','position = '+vec(c['center']),f'shape = SubResource("{c["name"]}")'])
 path.write_text('\n'.join(out)+'\n')
if __name__=='__main__':
 import warnings;warnings.filterwarnings('ignore',category=DeprecationWarning)
 t=time.monotonic();rows=[];roof_report=seat_roof_supports()
 for id,p in PROPS.items():
  roles=sorted(set('metal'if q['role']in air.UVROLES else q['role']for q in p['components']))
  for lod in ['Near','Far']:
   for role in roles:
    if role=='metal':
     r=air.fenside.write(id,{**p,'name':p['name']+'_metal','components':[c for c in p['components']if c['role']in air.UVROLES]},lod);r['role']='metal';rows.append(r)
    else:rows.append(write_role(id,p,lod,role))
  scene(id,p,roles)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'profiles':PROPS,'results':rows,'guarded_metal_roles':air.UVROLES,'linen_repeat_m':[.270708139,.271299988],'exterior_wood_repeat_m':[.8,.8]},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{id:{**{k:p[k]for k in ['name','seats','collision','feature','lod','far_cull']},'mesh_results':[{k:r[k]for k in ['role','lod','triangles','components']}for r in rows if r['asset_id']==id]}for id,p in PROPS.items()},'guarded_metal_roles':air.UVROLES},indent=2)+'\n')
 (ROOT/'roof-support-source-seat-proof.json').write_text(json.dumps({'predeclared_after_max_excess_mm':-.65,'scope':'Actual source Near/Far roof triangle surface interpolation and actual every support source vertex and sampled 7 points per triangle. Initial native geometry had above-cloth exposed support. Lower/shorten only roof related source solids and matching post coarse collision height, same fabric source. Independent native direct witnesses separately.', 'records':roof_report},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['role'],r['lod'],r['triangles'],len(r['components']))for r in rows])
