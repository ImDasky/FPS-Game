"""Original static cabinet-backed worktop, not an operational kitchen or furniture load design. Source-first exact Sella solid/face-cut helper and Linton 0.48m original laminate projection."""
from pathlib import Path
import os,hashlib,importlib.util,json,numpy as np,warnings
P=Path(__file__).resolve().parents[1];pins=json.load(open(P/'author/source-pins.json'));hp=Path(os.environ['COUNTER_WOOD_HELPER']);b=hp.read_bytes();assert len(b)==pins['shared_helper']['bytes'] and hashlib.sha256(b).hexdigest()==pins['shared_helper']['sha256']
spec=importlib.util.spec_from_file_location('exact_sella_original',hp);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h);h.HOST=P/'production'
a='C-KITCHEN_COUNTER-001';p={'name':'AshwickOpenBayWorktop','purpose':'Original 1.2m compact static residential/service counter, recessed foot space, two physically open left storage bays, separate fixed right faces with true recess, layered warm pressed laminate cap and wood substrate, separate rear return. No plumbing, appliance, functional drawer, or load design.','components':[],'joins':[],'collision':[],'lod':7.,'seat_mode':'Original detached Harecroft native source floor; local 0 ground datum.'}
def board(n,c,s,ax,g,r=.003,b=.001,role='wood'):
 p['components'].append(h.rect(n,c,s,ax,g,r,b,role));return n
def join(x,y,ax):p['joins'].append({'a':x,'b':y,'expected_butt_axis':ax})
def box(n,c,s):p['collision'].append(h.box_proxy(n,c,s))
# Floor sole runners are horizontal with actual 110mm recessed toe. Front is +Z.
for side,x in [('L',-.50),('R',.50)]:
 board('PlinthRunner'+side,(x,.055,-.025),(.083,.110,.420),1,2,.004,.0015)
 board('OuterSide'+side,(-.564 if side=='L' else .564,.4885,-.020),(.024,.757,.500),0,1,.004,.0013)
board('BottomDeck',(0,.121,-.020),(1.104,.022,.500),1,0,.003,.001)
for side in ['L','R']:
 join('PlinthRunner'+side,'BottomDeck',1);join('OuterSide'+side,'BottomDeck',0)
board('RearPanel',(0,.4995,-.258),(1.104,.735,.024),2,1,.003,.001);join('RearPanel','BottomDeck',1)
for side in ['L','R']:join('OuterSide'+side,'RearPanel',0)
board('BayDivider',(.060,.4995,-.008),(.022,.735,.476),0,1,.003,.001);join('BayDivider','BottomDeck',1);join('BayDivider','RearPanel',2)
board('LeftOpenShelf',(-.2515,.427,-.008),(.601,.024,.476),1,0,.004,.0012);join('LeftOpenShelf','OuterSideL',0);join('LeftOpenShelf','BayDivider',0);join('LeftOpenShelf','RearPanel',2)
# Independent fixed right fronts on visible decorative reveal rails. No operating hardware.
for n,y in [('RightLowerBackingRail',.161),('RightMiddleBackingRail',.652),('RightUpperBackingRail',.832)]:
 board(n,(.3115,y,.210),(.481,.038,.040),2,0,.0025,.0008);join(n,'BayDivider',0);join(n,'OuterSideR',0)
# Real .004m reveal between lower face top .681 and fixed upper face bottom .685.
board('RightLowerFixedFront',(.3115,.4115,.244),(.475,.539,.028),2,1,.003,.001)
board('RightUpperFixedFront',(.3115,.7645,.244),(.475,.159,.028),2,0,.003,.001)
join('RightLowerFixedFront','RightLowerBackingRail',2);join('RightLowerFixedFront','RightMiddleBackingRail',2);join('RightUpperFixedFront','RightUpperBackingRail',2)
for n,y in [('LowerStaticGrip',.636),('UpperStaticGrip',.762)]:
 board(n,(.3115,y,.267),(.174,.020,.018),2,0,.004,.001)
join('RightLowerFixedFront','LowerStaticGrip',2);join('RightUpperFixedFront','UpperStaticGrip',2)
board('FullWorktopSubstrate',(0,.8805,.005),(1.200,.027,.620),1,0,.010,.002)
for n in ['OuterSideL','OuterSideR','BayDivider','RearPanel']:join(n,'FullWorktopSubstrate',1)
board('ThinLaminateFace',(0,.8955,.005),(1.200,.003,.620),1,0,.010,.00045,'laminate');join('FullWorktopSubstrate','ThinLaminateFace',1)
board('RearReturnWood',(0,.919,-.275),(1.184,.044,.034),2,0,.004,.001);join('RearReturnWood','ThinLaminateFace',1)
board('RearReturnLaminate',(0,.943,-.275),(1.184,.004,.034),1,0,.004,.00045,'laminate');join('RearReturnWood','RearReturnLaminate',1)
# Native collision uses static source-aligned per-part boxes, leaving actual shelf bays and front undercut open.
for c in p['components']:box(c['name']+'Proxy',c['center'],c['size'])
warnings.filterwarnings('ignore',category=DeprecationWarning)
def laminate(lod):
 parts=[c for c in p['components'] if c['role']=='laminate'];target=h.HOST/'Map001/Props'/a/'meshes'/f'SM_{p["name"]}_laminate_{lod}.obj';target.parent.mkdir(parents=True,exist_ok=True)
 V=[];N=[];U=[];F=[];rows=[]
 for c in parts:
  v,f,n,adj,rec=h.make(c,lod);base=len(V);V.extend(v);tmp=[]
  for j,t in enumerate(f):
   ax=int(np.argmax(abs(n[j])));rem=[q for q in range(3)if q!=ax];corners=[]
   for i in t:
    vv=v[i];uv=vv[rem]/.48
    ns=n[adj[i]];sm=ns[(ns@n[j])>.82].sum(0);sm/=np.linalg.norm(sm)
    U.append(tuple(uv));N.append(tuple(sm));corners.append((base+int(i)+1,len(U),len(N)))
   assert abs(np.cross(np.array(U[-2])-U[-3],np.array(U[-1])-U[-3]))>1e-12
   tmp.append(corners)
  F.append((c['name'],tmp));rows.append(rec)
 fmt=lambda q:' '.join(f'{v:.7f}' for v in q)
 with target.open('w')as out:
  out.write('# Original separate 3mm/4mm laminate cap; existing exact registered Linton 0.48m UV.\n')
  for v in V:out.write('v '+fmt(v)+'\n')
  for u in U:out.write('vt '+fmt(u)+'\n')
  for n in N:out.write('vn '+fmt(n)+'\n')
  for g,faces in F:
   out.write('# component: '+g+'\n')
   for face in faces:out.write('f '+' '.join('/'.join(map(str,c))for c in face)+'\n')
 return {'asset_id':a,'lod':lod,'role':'laminate','file':str(target.relative_to(h.HOST)),'triangles':sum(len(f)for _,f in F),'components':rows,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
rs=[]
for lod in ['Near','Far']:
 rs.extend([h.write_mesh(a,p,lod,'wood'),laminate(lod)])
h.scene(a,p,['wood','laminate']);sc=h.HOST/'Map001/Props'/a/(a+'.tscn');s=sc.read_text().replace('../C-TABLE-003/MAT_SellaFittings.tres','../C-TABLE-006/materials/MAT_Linton_laminate.tres').replace('metadata/approval = "Source-first held draft; actual visuals/placement/performance and final acceptance not verified."','metadata/approval = "Original source-native draft only; whole visual, gameplay, performance and integration held."\nmetadata/baseline_candidate_only = true\nmetadata/integrated = false');sc.write_text(s)
for r in rs:
 q=h.HOST/r['file'];v=[];f=[];g={};name=None
 for line in q.read_text().splitlines():
  if line.startswith('v '):v.append(list(map(float,line.split()[1:4])))
  elif line.startswith('# component: '):name=line[13:];g[name]=[]
  elif line.startswith('f '):x=[int(z.split('/')[0])-1 for z in line.split()[1:]];f.append(x);g[name].append(x)
 V=np.array(v);F=np.array(f);r['actual_serialized_component_bounds']={k:[V[np.unique(x)].min(0).tolist(),V[np.unique(x)].max(0).tolist()]for k,x in g.items()};r['actual_serialized_complete_bounds']=[V.min(0).tolist(),V.max(0).tolist()];r['serialized_source_triangles']=len(f)
cfg={'asset_id':a,'source_profile':p,'actual_source_meshes':rs,'source_scene_sha256':hashlib.sha256(sc.read_bytes()).hexdigest(),'runtime_scene_path':str(sc.relative_to(h.HOST)),'receiver_position':[0,.61],'sole_points':[[x+dx,-.025+dz]for x in [-.50,.50]for dx in [-.022,0,.022]for dz in [-.17,0,.17]],'receiver_policy':{'native_foot_abs_m':.00015,'actual_visual_foot_max_gap_m':.0008,'actual_penetration_max_m':.0004,'negative_lift_m':.005},'declared_geometry_gate':'actual left top/bottom cavities and front undercut; separate right fixed fronts with backing; actual .004m reveal; separate 3mm/4mm actual laminate; original native PBR source identity. Every declared contact checked from actual imported indexed arrays.'}
(P/'proof/authored-worktop-source.json').write_text(json.dumps(cfg,indent=2)+'\n');print('source',len(p['components']),len(p['joins']),[(r['lod'],r['role'],r['triangles'],r['bytes'])for r in rs])
