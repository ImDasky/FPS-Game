"""Two distinct original native static kitchen-counter source siblings. 002 high open-sided prep island with authentic slatted lower shelf; 003 jointed true L return corner with independent open front bays. No operation/plumbing/engineering. Shared original stock and exact solid bevel/grain helper."""
from pathlib import Path
import os,hashlib,importlib.util,json,numpy as np,warnings
D=Path(__file__).resolve().parents[1];assets=D.parents[2]/'assets';pins=json.load(open(D/'author/source-pins.json'));hp=Path(os.environ['COUNTER_WOOD_HELPER']);b=hp.read_bytes();assert len(b)==pins['shared_helper']['bytes'] and hashlib.sha256(b).hexdigest()==pins['shared_helper']['sha256']
spec=importlib.util.spec_from_file_location('exact_sella_original',hp);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h);warnings.filterwarnings('ignore',category=DeprecationWarning)
def init(n,purpose,seat):
 return {'name':n,'purpose':purpose,'components':[],'joins':[],'collision':[],'lod':7.,'seat_mode':'Detached original Harecroft native floor; local ground zero.','sole_points':seat,'receiver_position':[0,.61]}
def board(p,n,c,s,ax,g,r=.003,b=.001,role='wood'):
 p['components'].append(h.rect(n,c,s,ax,g,r,b,role));return n
def join(p,x,y,ax):p['joins'].append({'a':x,'b':y,'expected_butt_axis':ax})
def box(p,n,c,s):p['collision'].append(h.box_proxy(n,c,s))
# Freestanding prep island. Four real posts, separate rails surround all open
# sides; full slatted lower storage shelf with visible 30mm gaps in both LODs.
seats=[[x+dx,z+dz]for x in [-.49,.49]for z in [-.23,.23]for dx in [-.020,0,.020]for dz in [-.020,0,.020]]
island=init('BramwickOpenPrepIsland','Original high freestanding two-sided residential/service prep worktop, open cross-under space, structurally distinct four post frame, genuine separate slatted lower storage shelf, separate pressed laminate cap and solid wood substrate. No appliances or plumbing.',seats)
for s,x in [('L',-.49),('R',.49)]:
 for k,z in [('B',-.23),('F',.23)]:board(island,'Post'+s+k,(x,.426,z),(.070,.852,.070),1,1,.006,.0022)
for level,y,ht in [('Upper',.818,.068),('Lower',.2025,.065)]:
 for k,z in [('B',-.23),('F',.23)]:
  n=board(island,level+'LongRail'+k,(0,y,z),(.910,ht,.070),2,0,.004,.0013)
  for s in ['L','R']:join(island,n,'Post'+s+k,0)
 for s,x in [('L',-.49),('R',.49)]:
  n=board(island,level+'EndRail'+s,(x,y,0),(.070,ht,.390),0,2,.004,.0013)
  for k in ['B','F']:join(island,n,'Post'+s+k,2)
for i in range(8):
 n=board(island,'ShelfSlat%02d'%(i+1),(-.385+.11*i,.246,0),(.080,.022,.540),1,2,.003,.001)
 for s in ['B','F']:join(island,n,'LowerLongRail'+s,1)
board(island,'WorktopSubstrate',(0,.876,0),(1.200,.048,.680),1,0,.012,.0023)
for n in ['PostLB','PostLF','PostRB','PostRF','UpperLongRailB','UpperLongRailF','UpperEndRailL','UpperEndRailR']:join(island,n,'WorktopSubstrate',1)
board(island,'ThinPressedLaminateCap',(0,.9015,0),(1.200,.003,.680),1,0,.011,.0005,'laminate');join(island,'WorktopSubstrate','ThinPressedLaminateCap',1)
# True L plan: main top z [-.02,.58]; shorter perpendicular return x [-.76,-.14],
# z [-.82,-.02]. Separate realistic cabinet bases underneath, no geometry in
# plan cutout, actual direct butt join takes the top/finish through same full seam.
corner_seats=[[x+dx,.27+dz]for x in [-.65,0,.65]for dx in [-.02,0,.02]for dz in [-.17,0,.17]]+[[ -.45+dx,z+dz]for z in [-.70,-.12]for dx in [-.20,0,.20]for dz in [-.02,0,.02]]
corner=init('CairnwickJointedLReturn','Original accessible right-angle L return wall/corner counter, distinct long open two-bay front base and perpendicular open return facing +X, genuinely joined L substrate/cap with empty central cutout, separate real cabinet bases. No plumbing, devices, operation or wall installation engineering.',corner_seats)
for s,x in [('L',-.65),('M',0),('R',.65)]:
 n=board(corner,'MainRunner'+s,(x,.060,.27),(.080,.120,.440),1,2,.004,.0015)
board(corner,'MainDeck',(0,.1325,.27),(1.460,.025,.520),1,0,.003,.001)
for s in ['L','M','R']:join(corner,'MainRunner'+s,'MainDeck',1)
for s,x in [('L',-.718),('R',.718)]:
 n=board(corner,'MainOuterSide'+s,(x,.5085,.27),(.024,.727,.520),0,1,.004,.0013);join(corner,n,'MainDeck',1)
board(corner,'MainBack',(0,.5085,.022),(1.412,.727,.024),2,1,.003,.001);join(corner,'MainBack','MainDeck',1)
for s in ['L','R']:join(corner,'MainOuterSide'+s,'MainBack',0)
board(corner,'MainDivider',(-.14,.5085,.282),(.022,.727,.496),0,1,.003,.001);join(corner,'MainDivider','MainDeck',1);join(corner,'MainDivider','MainBack',2)
for s,x,w,y in [('L',-.4285,.555,.43),('R',.2885,.835,.51)]:
 n=board(corner,'MainOpenShelf'+s,(x,y,.282),(w,.027,.496),1,0,.004,.0012);join(corner,n,'MainOuterSide'+s,0);join(corner,n,'MainDivider',0);join(corner,n,'MainBack',2)
for s,z in [('B',-.70),('F',-.12)]:
 n=board(corner,'ReturnRunner'+s,(-.45,.060,z),(.500,.120,.080),1,0,.004,.0015)
board(corner,'ReturnDeck',(-.45,.1325,-.4125),(.570,.025,.755),1,2,.003,.001)
for s in ['B','F']:join(corner,'ReturnRunner'+s,'ReturnDeck',1)
for s,z in [('B',-.778),('F',-.047)]:
 n=board(corner,'ReturnEnd'+s,(-.45,.5085,z),(.570,.727,.024),2,1,.004,.0013);join(corner,n,'ReturnDeck',1)
board(corner,'ReturnBack',(-.723,.5085,-.4125),(.024,.727,.707),0,1,.003,.001);join(corner,'ReturnBack','ReturnDeck',1)
for s in ['B','F']:join(corner,'ReturnBack','ReturnEnd'+s,2)
board(corner,'ReturnOpenShelf',(-.438,.46,-.4125),(.546,.027,.707),1,2,.004,.0012);join(corner,'ReturnOpenShelf','ReturnBack',0)
for s in ['B','F']:join(corner,'ReturnOpenShelf','ReturnEnd'+s,2)
board(corner,'MainSubstrate',(0,.8855,.28),(1.520,.027,.600),1,0,.009,.0014)
board(corner,'ReturnSubstrate',(-.45,.8855,-.42),(.620,.027,.800),1,2,.009,.0014)
for n in ['MainOuterSideL','MainOuterSideR','MainBack','MainDivider']:join(corner,n,'MainSubstrate',1)
for n in ['ReturnEndB','ReturnEndF','ReturnBack']:join(corner,n,'ReturnSubstrate',1)
join(corner,'MainSubstrate','ReturnSubstrate',2)
board(corner,'MainLaminateCap',(0,.9005,.28),(1.520,.003,.600),1,0,.009,.00045,'laminate')
board(corner,'ReturnLaminateCap',(-.45,.9005,-.42),(.620,.003,.800),1,2,.009,.00045,'laminate')
join(corner,'MainSubstrate','MainLaminateCap',1);join(corner,'ReturnSubstrate','ReturnLaminateCap',1);join(corner,'MainLaminateCap','ReturnLaminateCap',2)
def laminate(asset,p,lod):
 target=h.HOST/'Map001/Props'/asset/'meshes'/f'SM_{p["name"]}_laminate_{lod}.obj';target.parent.mkdir(parents=True,exist_ok=True)
 V=[];N=[];U=[];F=[];rows=[]
 for c in [c for c in p['components']if c['role']=='laminate']:
  v,f,n,adj,rec=h.make(c,lod);base=len(V);V.extend(v);tmp=[]
  for j,t in enumerate(f):
   ax=int(np.argmax(abs(n[j])));rem=[q for q in range(3)if q!=ax];corn=[]
   for i in t:
    vv=v[i];uv=vv[rem]/.48;ns=n[adj[i]];sm=ns[(ns@n[j])>.82].sum(0);sm/=np.linalg.norm(sm)
    U.append(tuple(uv));N.append(tuple(sm));corn.append((base+int(i)+1,len(U),len(N)))
   assert abs(np.cross(np.array(U[-2])-U[-3],np.array(U[-1])-U[-3]))>1e-12
   tmp.append(corn)
  F.append((c['name'],tmp));rows.append(rec)
 fmt=lambda q:' '.join(f'{v:.7f}' for v in q)
 with target.open('w')as out:
  out.write('# Original pressed laminate role current unchanged Linton .48m metric projection.\n')
  for v in V:out.write('v '+fmt(v)+'\n')
  for u in U:out.write('vt '+fmt(u)+'\n')
  for n in N:out.write('vn '+fmt(n)+'\n')
  for g,faces in F:
   out.write('# component: '+g+'\n')
   for face in faces:out.write('f '+' '.join('/'.join(map(str,c))for c in face)+'\n')
 return {'asset_id':asset,'lod':lod,'role':'laminate','file':str(target.relative_to(h.HOST)),'triangles':sum(len(f)for _,f in F),'components':rows,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
results=[]
for asset,p in [('C-KITCHEN_COUNTER-002',island),('C-KITCHEN_COUNTER-003',corner)]:
 dest=assets/'02'/asset/'r1-counter-native-draft';h.HOST=dest/'production';h.HOST.mkdir(parents=True,exist_ok=True);(dest/'author').mkdir(exist_ok=True);(dest/'proof').mkdir(exist_ok=True)
 for c in p['components']:box(p,c['name']+'Proxy',c['center'],c['size'])
 rs=[]
 for lod in ['Near','Far']:rs.extend([h.write_mesh(asset,p,lod,'wood'),laminate(asset,p,lod)])
 h.scene(asset,p,['wood','laminate']);sc=h.HOST/'Map001/Props'/asset/(asset+'.tscn');s=sc.read_text().replace('../C-TABLE-003/MAT_SellaFittings.tres','../C-TABLE-006/materials/MAT_Linton_laminate.tres').replace('metadata/approval = "Source-first held draft; actual visuals/placement/performance and final acceptance not verified."','metadata/approval = "Source-native draft only; actual optics, gameplay, performance and integration held."\nmetadata/baseline_candidate_only = true\nmetadata/integrated = false');sc.write_text(s)
 for r in rs:
  q=h.HOST/r['file'];v=[];f=[];g={};name=None
  for line in q.read_text().splitlines():
   if line.startswith('v '):v.append(list(map(float,line.split()[1:4])))
   elif line.startswith('# component: '):name=line[13:];g[name]=[]
   elif line.startswith('f '):x=[int(z.split('/')[0])-1 for z in line.split()[1:]];f.append(x);g[name].append(x)
  V=np.array(v);F=np.array(f);r['actual_serialized_component_bounds']={k:[V[np.unique(x)].min(0).tolist(),V[np.unique(x)].max(0).tolist()]for k,x in g.items()};r['actual_serialized_complete_bounds']=[V.min(0).tolist(),V.max(0).tolist()];r['serialized_source_triangles']=len(f)
 cfg={'asset_id':asset,'source_profile':p,'actual_source_meshes':rs,'source_scene_sha256':hashlib.sha256(sc.read_bytes()).hexdigest(),'runtime_scene_path':str(sc.relative_to(h.HOST)),'receiver_position':p['receiver_position'],'sole_points':p['sole_points'],'receiver_policy':{'native_foot_abs_m':.00015,'actual_visual_foot_max_gap_m':.0008,'actual_penetration_max_m':.0004,'negative_lift_m':.005},'source_geometry_scope':'Actual original distinct physical closed boards, actual declared contact groups and 2 stock PBR roles; specific native geometry gates separately.'}
 (dest/'author/layout.json').write_text(json.dumps(cfg,indent=2)+'\n');results.append(cfg);print(asset,len(p['components']),len(p['joins']),[(r['lod'],r['role'],r['triangles'],r['bytes'])for r in rs])
(D/'proof/authored-two-source-siblings.json').write_text(json.dumps({'scope':'Two distinct original static kitchen worktop source drafts; no actual visuals, operation, game integration claim. Actual native gate follows.','assets':results},indent=2)+'\n')
