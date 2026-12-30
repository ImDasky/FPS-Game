"""Distinct original double bedroom bed, static bunk furniture and folded guest futon.
Exact existing Wood092/Sella source + Rough Linen (CC0 actual 270.708x271.300mm tile)
+ original Idra felt-only material branch. No real construction strength or operation."""
from pathlib import Path
import numpy as np,math,json,hashlib,time,os,sys,importlib.util
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host'
helper=Path(os.environ.get('IDRA_UPHOLSTERY_SOURCE_HELPER',str(ROOT.parent/'idra-upholstered-family-firstpass/author.py')))
sys.path.insert(0,str(helper.parent));sp=importlib.util.spec_from_file_location('exact_existing_upholstery_author',helper);U=importlib.util.module_from_spec(sp);sp.loader.exec_module(U)
rect=U.rect;box_proxy=U.box_proxy;REPEAT=(.270708139,.271299988)
def linen(n,c,size,ax,r,kind='soft'):
 q=U.soft(n,c,size,ax,r);q['kind']=kind;q['role']='linen';return q
def bedding(P,J,n,c,size,ax,r,kind='soft'):
 P.append(linen(n,c,size,ax,r,kind))
 w=U.welt(n+'SewnPiping',c,size,ax,r,.0028);w['role']='linen';P.append(w);J.append((n,n+'SewnPiping'))
def feet(P,J,coords,attached,y=.22):
 for i,(x,z) in enumerate(coords):
  n='SupportFoot'+str(i);U0=U.soft(n+'Felt',(x,.003,z),(.069,.006,.069),1,.011,'felt');P.append(U0)
  P.append(rect(n,(x,(y+.005)/2,z),(.077,y-.005,.077),1,1,.011,.0025))
  J.extend([(n+'Felt',n),(n,attached if isinstance(attached,str)else attached[i])])
def double():
 P=[];J=[];ft=[(-.724,-.905),(.724,-.905),(-.724,.905),(.724,.905)]
 P.extend([rect('LowTimberPlatform',(0,.273,0),(1.592,.092,1.986),1,2,.021,.005),
  rect('OuterSideRailL',(-.774,.283,0),(.061,.163,2.042),0,2,.018,.003),
  rect('OuterSideRailR',(.774,.283,0),(.061,.163,2.042),0,2,.018,.003),
  rect('FootEndRail',(0,.283,.992),(1.598,.163,.061),2,0,.018,.003),
  rect('HeadEndRail',(0,.283,-.992),(1.598,.163,.061),2,0,.018,.003),
  rect('HeadUprightL',(-.726,.690,-.993),(.086,.797,.081),2,1,.015,.003),
  rect('HeadUprightR',(.726,.690,-.993),(.086,.797,.081),2,1,.015,.003),
  rect('HeadTopCap',(0,1.073,-.993),(1.559,.073,.087),2,0,.015,.003),
  rect('HeadLowerRail',(0,.474,-.993),(1.547,.063,.072),2,0,.011,.002)])
 feet(P,J,ft,'LowTimberPlatform',.235)
 J.extend([('LowTimberPlatform',n)for n in ['OuterSideRailL','OuterSideRailR','FootEndRail','HeadEndRail']])
 for x in ['L','R']:
  J.extend([('OuterSideRail'+x,'HeadEndRail'),('OuterSideRail'+x,'FootEndRail'),('HeadUpright'+x,'HeadEndRail'),('HeadUpright'+x,'HeadTopCap'),('HeadUpright'+x,'HeadLowerRail')])
 for i,x in enumerate([-.53,-.177,.177,.53]):
  n='IndividuallyFramedHeadPanel'+str(i)
  P.append(rect(n,(x,.770,-.991),(.338,.548,.034),2,1,.012,.003))
  J.extend([(n,'HeadTopCap'),(n,'HeadLowerRail')])
 bedding(P,J,'ThickMattress',(0,.402,.008),(1.493,.172,1.935),1,.083)
 J.append(('LowTimberPlatform','ThickMattress'))
 # Substantial separate folded linen throw section and two physically domed pillows.
 P.append(linen('FoldedFootThrow',(0,.492,.575),(1.467,.058,.684),1,.067,'dome'));J.append(('FoldedFootThrow','ThickMattress'))
 for i,x in enumerate([-.371,.371]):
  n='DomedPillow'+str(i);bedding(P,J,n,(x,.526,-.631),(.626,.102,.476),1,.089,'dome');J.append((n,'ThickMattress'))
 col=[box_proxy('Platform',(0,.272,0),(1.56,.085,1.945)),box_proxy('Mattress',(0,.402,.008),(1.46,.165,1.90)),box_proxy('Headboard',(0,.77,-.993),(1.53,.641,.07)),box_proxy('FootRail',(0,.283,.992),(1.56,.155,.055))]
 return P,J,ft,col,{'top':[0,.10,.486,.493],'open_horizontal':[0,.105],'mode':'feet','receiver':[.00,.07]}
def bunk():
 P=[];J=[];ft=[(-.431,-.889),(.431,-.889),(-.431,.889),(.431,.889)]
 for i,(x,z) in enumerate(ft):
  n='ContinuousUpright'+str(i);P.append(U.soft(n+'Felt',(x,.004,z),(.075,.008,.075),1,.012,'felt'))
  P.append(rect(n,(x,.915,z),(.086,1.822,.086),1,1,.011,.003));J.append((n+'Felt',n))
 for tier,y in [('Lower',.273),('Upper',1.349)]:
  P.extend([rect(tier+'Platform',(0,y,0),(.926,.062,1.889),1,2,.012,.003),
   rect(tier+'SideCarrierL',(-.431,y,0),(.078,.128,1.865),0,2,.010,.003),
   rect(tier+'SideCarrierR',(.431,y,0),(.078,.128,1.865),0,2,.010,.003),
   rect(tier+'EndCarrierFront',(0,y,.889),(.902,.129,.072),2,0,.010,.003),
   rect(tier+'EndCarrierRear',(0,y,-.889),(.902,.129,.072),2,0,.010,.003)])
  for side,ids in [('L',[0,2]),('R',[1,3])]:
   J.append((tier+'SideCarrier'+side,tier+'Platform'))
   for i in ids:J.append((tier+'SideCarrier'+side,'ContinuousUpright'+str(i)))
  for end,k in [('Rear',[0,1]),('Front',[2,3])]:
   J.append((tier+'EndCarrier'+end,tier+'Platform'))
   for i in k:J.append((tier+'EndCarrier'+end,'ContinuousUpright'+str(i)))
  bedding(P,J,tier+'LayeredMattress',(0,y+.091,0),(.833,.132,1.748),1,.071);J.append((tier+'LayeredMattress',tier+'Platform'))
  n=tier+'DomedPillow';bedding(P,J,n,(0,y+.187,-.587),(.608,.089,.451),1,.074,'dome');J.append((n,tier+'LayeredMattress'))
 # Actual decorative static timber outer upper guards, open lower compartment and
 # fixed end posts; no traversal/navigation system or actual engineering design.
 for i,x in enumerate([-.431,.431]):
  side='L'if i==0 else'R'
  P.append(rect('UpperGuard'+side,(x,1.679,0),(.056,.094,1.853),0,2,.012,.002))
  for u in ([0,2]if i==0 else[1,3]):J.append(('UpperGuard'+side,'ContinuousUpright'+str(u)))
  for j,z in enumerate([-.58,.0,.58]):
   n='Guard'+side+str(j);P.append(rect(n,(x,1.518,z),(.045,.280,.050),0,1,.005,.0016))
   J.extend([(n,'UpperSideCarrier'+side),(n,'UpperGuard'+side)])
 # Solid closed end rails with real separate decorative rung relief (non-climb-gameplay).
 for i,y in enumerate([.552,.755,.958,1.161,1.584]):
  n='EndPanelCrosspiece'+str(i);P.append(rect(n,(0,y,.889),(.903,.063,.054),2,0,.008,.002))
  J.extend([(n,'ContinuousUpright2'),(n,'ContinuousUpright3')])
 col=[box_proxy('LowerBed',(0,.36,0),(.824,.174,1.75)),box_proxy('UpperBed',(0,1.44,0),(.824,.174,1.75)),box_proxy('SideGuardL',(-.431,1.679,0),(.052,.090,1.83)),box_proxy('SideGuardR',(.431,1.679,0),(.052,.090,1.83))]
 for i,(x,z)in enumerate(ft):col.append(box_proxy('Post'+str(i),(x,.915,z),(.083,1.817,.083)))
 return P,J,ft,col,{'top':[0,.04,1.50,1.51],'open_horizontal':[0,.101],'mode':'feet','receiver':[.08,.12],'tier_test':[0,.14,.41,.44,1.50,1.51]}
def futon():
 P=[];J=[]
 bedding(P,J,'RearFloorSection',(0,.080,-.306),(.946,.160,.630),1,.082)
 bedding(P,J,'ForwardFloorSection',(0,.080,.306),(.946,.160,.630),1,.082)
 J.append(('RearFloorSection','ForwardFloorSection'))
 bedding(P,J,'FoldedUpperLeaf',(0,.238,-.306),(.945,.161,.630),1,.083)
 J.append(('RearFloorSection','FoldedUpperLeaf'))
 # Physical narrow folded cloth seam bridge between the two grounded sections.
 n='FoldedTextileHingeWeb';P.append(linen(n,(0,.079,0),(.846,.043,.052),1,.011));J.extend([(n,'RearFloorSection'),(n,'ForwardFloorSection')])
 # Original non-moving, stitched folded feature, no actual folding mechanism.
 col=[box_proxy('Rear',(0,.079,-.306),(.923,.155,.60)),box_proxy('Front',(0,.079,.306),(.923,.155,.60)),box_proxy('StackedFold',(0,.238,-.306),(.922,.154,.60))]
 return P,J,[],col,{'mode':'broad','receiver':[.03,.95],'top':[0,-.305,.317,.322],'front_top':[0,.306,.159,.162]}
PROPS={}
for aid,name,fn,desc in [
 ('C-BED_MATTRESS-002','WestmereDoubleBedroomBed',double,'Original wide double bed with separate timber rails, individually framed head panels, actual thick mattress seam, two domed pillows and a raised folded foot throw; distinct from 001 small single bed.'),
 ('C-BED_MATTRESS-003','HensfordStaticTwinBunk',bunk,'Two physically separated elevated mattress tiers in fixed timber bunks with separate carriers, solid open side compartment, upper safety-appearance guards and static end crosspieces. Non-operable decorative asset; no climb function or real load rating.'),
 ('C-BED_MATTRESS-004','AlderfordPartFoldedGuestFuton',futon,'Original low three-leaf folded linen guest futon: two physically grounded individual pads and one stacked folded pad, separate physical sewn edges and linking fabric bridge; no frame, no operation or moving hinge.')]:
 P,J,ft,C,features=fn()
 samples=[[x+dx,z+dz]for x,z in ft for dx,dz in [(0,0),(.013,0),(-.013,0),(0,.013),(0,-.013)]] if ft else [[x,z]for x in np.linspace(-.39,.39,9)for z in np.r_[np.linspace(-.54,-.10,7),np.linspace(.10,.54,7)]]
 PROPS[aid]={'name':name,'purpose':desc,'components':P,'joins':J,'seats':samples,'collision':C,'feature':features,'lod':7.6 if ft else 6.4}
def make(c,lod):
 if c['kind']!='dome':
  if c['role']=='linen':
   q=U.make({**c,'role':'cloth'},lod);q[-1]['role']='linen';return q
  return U.make(c,lod)
 # Genuine rounded padded cap with closed radial contours; crown heights are real
 # mesh coordinates. No randomized noise, flat fan top or shader-only detail.
 C=np.array(c['center']);ax=c['axis'];ort=[i for i in range(3)if i!=ax];d=np.array(c['size']);th=d[ax];w,h=d[ort]/2;r=min(c['r'],w*.44,h*.44);b=min(th*.35,r*.65);s=7 if lod=='Near'else 3
 V=[];F=[];P=[]
 def add(alt,q):
  v=C.copy();v[ax]+=alt;v[ort]+=q;V.append(v);return len(V)-1
 bottom=add(-th/2,[0,0]);top=add(th/2+.006,[0,0])
 for y,e in [(-th/2,b),(-th*.43,b*.45),(-th*.21,b*.10),(0,0),(th*.23,b*.12),(th*.43,b*.48),(th*.49,b)]:
  P.append([add(y,q)for q in U.outline_rect(w-e,h-e,max(r-e,r*.40),s)])
 outline=np.array(U.outline_rect(w-b,h-b,max(r-b,r*.40),s))
 for ratio,alt in [(.73,th*.5+.002),(.44,th*.5+.0048),(.19,th*.5+.0058)]:P.append([add(alt,q*ratio)for q in outline])
 n=len(P[0])
 for i in range(n):F.append([bottom,P[0][(i+1)%n],P[0][i]])
 for a,b0 in zip(P,P[1:]):
  for i in range(n):
   j=(i+1)%n;F.extend([[a[i],a[j],b0[j]],[a[i],b0[j],b0[i]]])
 for i in range(n):F.append([top,P[-1][i],P[-1][(i+1)%n]])
 return U.solid_finish(V,F,c)
def write(aid,p,lod,role):
 target=HOST/'Map001/Props'/aid/'meshes'/f'SM_{p["name"]}_{role}_{lod}.obj';target.parent.mkdir(parents=True,exist_ok=True);V=[];UV=[];N=[];F=[];records=[]
 for seed,c in enumerate([a for a in p['components']if a['role']==role],1):
  v,f,n,adj,rec=make(c,lod);off=len(V);V.extend(v);st=len(F);cut=0;amin=1e9
  for j,row in enumerate(f):
   dom=int(np.argmax(abs(n[j])));g=c.get('grain',0);uv=[];corn=[]
   for i in row:
    a=v[i];nn=n[adj[i]];sm=nn[(nn@n[j])>.82].sum(0);sm/=np.linalg.norm(sm)
    if role=='wood':
     if dom!=g:cross=3-dom-g;u=.097*seed+a[cross]/.80;w=.143*seed+a[g]/.80
     else:
      rem=[q for q in range(3)if q!=g];u=64+(a[rem[0]]-v[:,rem[0]].min())/.095+(seed%5)*.22;w=100+(a[rem[1]]-v[:,rem[1]].min())/.095;cut+=1
    elif role=='cloth':
     px,pz=([2,1]if dom==0 else[0,2]if dom==1 else[0,1]);u=.12+(a[px]-c['center'][px])/.066;w=.25+(a[pz]-c['center'][pz])/.066+85
    else:
     px,pz=([2,1]if dom==0 else[0,2]if dom==1 else[0,1]);u=.143*seed+a[px]/REPEAT[0];w=.173*seed+a[pz]/REPEAT[1]
    uv.append((u,w));UV.append((round(float(u),8),round(float(w),8)));N.append(tuple(round(float(x),7)for x in sm));corn.append((off+int(i)+1,len(UV)-1,len(N)-1))
   a,b,z=np.asarray(uv);ar=abs((b[0]-a[0])*(z[1]-a[1])-(b[1]-a[1])*(z[0]-a[0]));assert ar>1e-13,(aid,rec['component'],j,ar);amin=min(amin,ar);F.append(corn)
  rec.update({'face_start':st,'face_end':len(F),'source_cut_end_triangles':cut//3,'min_source_uv_area2':float(amin),'role':role,'grade':c.get('grade','none')});records.append(rec)
 um={q:i+1 for i,q in enumerate(dict.fromkeys(UV))};nm={q:i+1 for i,q in enumerate(dict.fromkeys(N))}
 fmt=lambda q:' '.join(f'{x:.8f}'.rstrip('0').rstrip('.')if x else '0'for x in q)
 with target.open('w')as o:
  o.write(f'# Actual original editable metric static bedroom component solid meshes, exact shared {role} material.\no {p["name"]}_{role}_{lod}\n')
  for q in V:o.write('v '+fmt(q)+'\n')
  for q in um:o.write('vt '+fmt(q)+'\n')
  for q in nm:o.write('vn '+fmt(q)+'\n')
  for rec in records:
   o.write('# component: '+rec['component']+'\n')
   for f in F[rec['face_start']:rec['face_end']]:o.write('f '+' '.join(f'{i}/{um[UV[j]]}/{nm[N[k]]}'for i,j,k in f)+'\n')
 return {'asset_id':aid,'lod':lod,'role':role,'file':str(target.relative_to(HOST)),'triangles':len(F),'components':records,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'bytes':target.stat().st_size}
def scene(aid,p,roles):
 path=HOST/'Map001/Props'/aid/f'{aid}.tscn';out=['[gd_scene format=3]'];maps={'wood':'../C-TABLE-003/MAT_SellaWood.tres','cloth':'../C-CHAIR-003/MAT_IdraUpholstery.tres','linen':'../../Shared/K-FABRIC-001/MAT_URB_CurtainLinen_SharedBinding.tres'}
 for role in roles:
  out.append(f'[ext_resource type="Material" path="{maps[role]}" id="m_{role}"]')
  for lod in ['Near','Far']:out.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{role}_{lod}.obj" id="{lod}_{role}"]')
 vec=lambda q:'Vector3('+','.join(f'{v:.6f}'for v in q)+')'
 for c in p['collision']:out+=[f'[sub_resource type="BoxShape3D" id="{c["name"]}"]',f'size = {vec(c["size"])}']
 out+=[f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{aid}"','metadata/status = "Source first held native candidate; no visuals/target map/AAA approval."']
 for lod in ['Near','Far']:
  for role in roles:
   out+=[f'[node name="{lod}_{role}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{lod}_{role}")',f'material_override = ExtResource("m_{role}")',f'visibility_range_end = {p["lod"] if lod=="Near"else 38.0}']
   if lod=='Far':out.append(f'visibility_range_begin = {p["lod"]}')
 out+=['[node name="StaticFurnitureProxy" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
 for c in p['collision']:out+=[f'[node name="{c["name"]}" type="CollisionShape3D" parent="StaticFurnitureProxy"]',f'position = {vec(c["center"])}',f'shape = SubResource("{c["name"]}")']
 path.write_text('\n'.join(out)+'\n')
if __name__=='__main__':
 t=time.monotonic();rows=[]
 for id,p in PROPS.items():
  roles=sorted(set(q['role']for q in p['components']))
  for lod in ['Near','Far']:
   for role in roles:rows.append(write(id,p,lod,role))
  scene(id,p,roles)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'profiles':PROPS,'results':rows,'linen_source_repeat_m':REPEAT},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{id:{**{k:p[k]for k in ['name','seats','feature','collision','lod']},'mesh_results':[{k:r[k]for k in ['role','lod','triangles','components']}for r in rows if r['asset_id']==id]}for id,p in PROPS.items()}},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['role'],r['lod'],r['triangles'],len(r['components']))for r in rows])
