"""Original distinct fixed interior cabinets. Reuses exact Sella Wood092 face
and cut-end construction recipe; original clear glass role. No operating doors,
hinges or construction engineering. Metric editable closed-source bodies."""
from pathlib import Path
import importlib.util,os,math,time,json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host'
hp=Path(os.environ.get('SELLA_HELPER',str(ROOT.parent/'sella-shelving-family-firstpass/author.py')))
sp=importlib.util.spec_from_file_location('exact_sella',hp);s=importlib.util.module_from_spec(sp);sp.loader.exec_module(s);s.HOST=HOST
def R(n,c,size,axis,grain,r=.004,b=.0015,role='wood'):return s.rect(n,c,size,axis,grain,r,b,role)
def B(n,c,size):return s.box_proxy(n,c,size)
# A substantial sideboard has fixed ribbed front/sliding appearance and open display niche, not drawers.
def sideboard():
 P=[];J=[];feet=[(-.486,-.14),(.486,-.14),(-.486,.14),(.486,.14)]
 for i,(x,z) in enumerate(feet):
  n='ShortTaperedBlockFoot'+str(i);P.append(R(n,(x,.057,z),(.064,.114,.064),1,1,.007,.002));J.append((n,'ThickBottomDeck'))
 P += [R('ThickBottomDeck',(0,.127,0),(1.13,.032,.404),1,0),
 R('OakLeftGable',(-.554,.447,0),(.029,.614,.404),0,1),R('OakRightGable',(.554,.447,0),(.029,.614,.404),0,1),
 R('RecessedBackPanel',(0,.447,-.194),(1.082,.614,.020),2,1),
 R('FullOverhungCap',(0,.769,0),(1.18,.036,.438),1,0,.008,.0025),
 R('OffsetTallPartition',(.122,.447,0),(.028,.614,.404),0,1),
 R('OpenNicheMiddleShelf',(.342,.445,.006),(.414,.025,.370),1,0),
 R('FixedSlidingLeafBacking',(-.226,.446,.184),(.657,.586,.019),2,1),
 R('LowerRecessedFixedLeafTrack',(-.226,.151,.18),(.668,.019,.054),1,0),
 R('UpperRecessedFixedLeafTrack',(-.226,.742,.18),(.668,.022,.054),1,0)]
 J += [('ThickBottomDeck',n)for n in ['OakLeftGable','OakRightGable','RecessedBackPanel','OffsetTallPartition','LowerRecessedFixedLeafTrack']]
 J += [('FullOverhungCap',n)for n in ['OakLeftGable','OakRightGable','RecessedBackPanel','OffsetTallPartition','UpperRecessedFixedLeafTrack']]
 J += [('OpenNicheMiddleShelf','OffsetTallPartition'),('OpenNicheMiddleShelf','OakRightGable'),('FixedSlidingLeafBacking','LowerRecessedFixedLeafTrack'),('FixedSlidingLeafBacking','UpperRecessedFixedLeafTrack')]
 for i in range(14):
  n='SeparateRaisedLeafTongue'+str(i);x=-.526+i*.045
  P.append(R(n,(x,.445,.198),(.033,.555,.016),2,1,.0025,.001));J.append((n,'FixedSlidingLeafBacking'))
 # small projecting pull shaped as a separate deep handle, physically attached to the slat
 for tag,y in [('L',.382),('U',.508)]:
  n='PullStandoff'+tag;P.append(R(n,(.059,y,.223),(.024,.025,.035),2,2,.003,.001));J.extend([(n,'SeparateRaisedLeafTongue13'),(n,'FixedPullRail')])
 P.append(R('FixedPullRail',(.059,.445,.243),(.026,.149,.022),2,1,.004,.0014))
 return P,J,feet,{'mode':'floor','receiver':[.03,-.55],'front':[[-.48,.35,.19,.25],[-.30,.37,.19,.25]],'open':[[.35,.30,-.18],[.35,.59,-.18]],'relief':[[-.526,.32,-.503,.32,.010]],'top':[.1,.0,.786,.7875],'back_mesh_z':-.204},[B('Envelope',(0,.447,0),(1.13,.65,.40)),B('PlinthEnvelope',(0,.065,0),(1.06,.13,.34))]
def display():
 P=[];J=[];feet=[(-.302,-.13),(.302,-.13),(-.302,.13),(.302,.13)]
 for i,(x,z) in enumerate(feet):
  n='DisplayFoot'+str(i);P.append(R(n,(x,.057,z),(.061,.114,.066),1,1,.006,.0018));J.append((n,'LowerDeck'))
 P += [R('LowerDeck',(0,.129,0),(.744,.034,.356),1,0),
 R('LeftTallSide',(-.359,.901,0),(.029,1.514,.356),0,1),R('RightTallSide',(.359,.901,0),(.029,1.514,.356),0,1),
 R('FullRearLining',(0,.900,-.168),(.698,1.516,.023),2,1),
 R('CorniceTop',(0,1.670,0),(.786,.040,.392),1,0,.008,.0025),
 R('LowerClosedPlinthPanel',(0,.330,.165),(.691,.373,.028),2,0),
 R('InternalDeckAboveSolidFront',(0,.521,-.005),(.695,.030,.340),1,0),
 R('FixedGlassLeftStile',(-.325,1.087,.164),(.051,1.106,.032),2,1),
 R('FixedGlassRightStile',(.325,1.087,.164),(.051,1.106,.032),2,1),
 R('FixedGlassSill',(0,.547,.164),(.654,.048,.032),2,0),
 R('FixedGlassHeader',(0,1.627,.164),(.654,.054,.032),2,0),
 R('ActualClearInlay',(0,1.087,.164),(.604,1.035,.0065),2,1,.004,.0005,'glass')]
 J += [('LowerDeck',n)for n in ['LeftTallSide','RightTallSide','FullRearLining','LowerClosedPlinthPanel']]
 J += [('CorniceTop',n)for n in ['LeftTallSide','RightTallSide','FullRearLining','FixedGlassHeader']]
 J += [('InternalDeckAboveSolidFront','LeftTallSide'),('InternalDeckAboveSolidFront','RightTallSide'),('InternalDeckAboveSolidFront','LowerClosedPlinthPanel'),('InternalDeckAboveSolidFront','FixedGlassSill')]
 for n in ['FixedGlassLeftStile','FixedGlassRightStile']:
  J += [(n,'FixedGlassSill'),(n,'FixedGlassHeader'),(n,'ActualClearInlay'),(n,'LeftTallSide' if 'Left' in n else 'RightTallSide')]
 J += [('ActualClearInlay','FixedGlassSill'),('ActualClearInlay','FixedGlassHeader')]
 for i,y in enumerate([.758,1.035,1.315]):
  n='InternalShelving'+str(i);P.append(R(n,(0,y,-.013),(.695,.023,.302),1,0,.003,.0012));J += [(n,'LeftTallSide'),(n,'RightTallSide'),(n,'FullRearLining')]
 return P,J,feet,{'mode':'floor','receiver':[.10,.69],'front':[[.02,.34,.17,.19]],'open':[], 'glass_samples':[[-.16,.86],[0,1.13],[.17,1.42]],'interior_shelves':[.7695,1.0465,1.3265],'back_mesh_z':-.1795,'top':[0.,0.,1.689,1.691]},[B('CaseEnvelope',(0,.901,0),(.744,1.514,.358)),B('ShortSoleEnvelope',(0,.07,0),(.66,.14,.33))]
def hanging():
 P=[];J=[];pads=[(-.331,.094),(.331,.094),(-.331,.540),(.331,.540)]
 for i,(x,y) in enumerate(pads):
  n='RearCabinetMountSpacer'+str(i);P.append(R(n,(x,y,.006),(.063,.062,.012),2,1,.003,.001));J.append((n,'CarcaseRearPanel'))
 P += [R('CarcaseRearPanel',(0,.315,.020),(.844,.605,.020),2,1),
 R('BottomInsetBoard',(0,.020,.153),(.868,.040,.271),1,0,.004,.0015),
 R('TopOverhangingBoard',(0,.611,.151),(.896,.036,.278),1,0,.006,.002),
 R('LeftGable',(-.421,.315,.153),(.028,.556,.271),0,1),R('RightGable',(.421,.315,.153),(.028,.556,.271),0,1),
 R('AsymmetricCubbieDivider',(-.100,.315,.153),(.025,.556,.271),0,1),
 R('OpenLeftCubbieShelf',(-.260,.305,.153),(.306,.026,.257),1,0),
 R('RightFixedOpaqueRecessedDoor',(.163,.316,.273),(.493,.535,.026),2,1),
 R('InsetUpperDoorSlab',(.163,.316,.286),(.432,.466,.009),2,0,.006,.002)]
 J += [('BottomInsetBoard',n)for n in ['LeftGable','RightGable','CarcaseRearPanel','AsymmetricCubbieDivider' ]]
 J += [('TopOverhangingBoard',n)for n in ['LeftGable','RightGable','CarcaseRearPanel','AsymmetricCubbieDivider' ]]
 for i,y in enumerate([.12,.51]):
  n='FixedConcealedDoorPad'+str(i);P.append(R(n,(.407,y,.252),(.041,.043,.034),2,2,.003,.001));J += [(n,'RightGable'),(n,'RightFixedOpaqueRecessedDoor')]
 J += [('OpenLeftCubbieShelf','LeftGable'),('OpenLeftCubbieShelf','AsymmetricCubbieDivider'),('InsetUpperDoorSlab','RightFixedOpaqueRecessedDoor')]
 # Door remains fixed visually. Two small actual separated grip end posts act as authored ornament.
 P += [R('LowerPullMount',(-.035,.274,.300),(.025,.028,.033),2,2),R('UpperPullMount',(-.035,.360,.300),(.025,.028,.033),2,2),R('SolidDoorPull',(-.035,.317,.320),(.024,.112,.024),2,1)]
 J += [('LowerPullMount','InsetUpperDoorSlab'),('UpperPullMount','InsetUpperDoorSlab'),('LowerPullMount','SolidDoorPull'),('UpperPullMount','SolidDoorPull')]
 cc=[B('BackPanel',(0,.315,.020),(.844,.605,.020)),B('BottomBoard',(0,.020,.153),(.868,.040,.271)),B('TopBoard',(0,.611,.151),(.896,.036,.278)),B('LeftSide',(-.421,.315,.153),(.028,.556,.271)),B('RightSide',(.421,.315,.153),(.028,.556,.271)),B('Divider',(-.100,.315,.153),(.025,.556,.271)),B('OpenShelf',(-.260,.305,.153),(.306,.026,.257)),B('FixedDoor',(.163,.316,.273),(.493,.535,.026))]
 return P,J,pads,{'mode':'wall','receiver':[1.03,1.36],'front':[[.15,.22,.28,.31]],'open':[[-.26,.18,.040],[-.26,.46,.040]],'top':[-.20,.18,.628,.630],'back_mesh_z':.01},cc
PROPS={}
for aid,name,fn,desc in [
 ('C-CABINET_WARDROBE-004','AlderfoldSlattedSideboard',sideboard,'Low wide fixed ribbed leaf sideboard with real relief slats, overhung cap, offset two open shelves and four grounded feet. Distinct from existing two-panel cabinet or drawer chest.'),
 ('C-CABINET_WARDROBE-005','MereholtGlazedDisplayCabinet',display,'Tall single clear glazed fixed showcase with four wooden boundary members, separate thick clear pane, three genuine recessed interior shelves and solid lower cupboard front. No operational door.'),
 ('C-CABINET_WARDROBE-006','BriarfordWallHungCubbieCabinet',hanging,'Shallow high wall-mounted asymmetrical storage cabinet, actual rear spacers, two deep open left cubbies, contrasting fixed raised slab door, solid separate pull. Not floor wardrobe or wall open pantry shelving.')]:
 P,J,feet,feature,collision=fn()
 seats=[[x+dx,z+dz]for x,z in feet for dx,dz in [(0,0),(.013,0),(-.013,0),(0,.012),(0,-.012)]]
 PROPS[aid]={'name':name,'purpose':desc,'components':P,'joins':J,'seats':seats,'feature':feature,'collision':collision,'lod':6.5 if feature['mode']=='floor'else 5.,'far_cull':38.}
# Glass has explicit actual source geometry and independent metric per-face projection.
# Use the existing Sella solid shape helper only. No copied authored mesh.
def write_glass(id,p,lod):
 target=HOST/'Map001/Props'/id/'meshes'/f'SM_{p["name"]}_glass_{lod}.obj';target.parent.mkdir(parents=True,exist_ok=True)
 c=next(q for q in p['components']if q['role']=='glass');v,f,n,adj,rec=s.make(c,lod);ll=[];minuv=1.
 uv=[];nor=[];faces=[]
 for j,face in enumerate(f):
  a,b=[k for k in range(3)if k!=int(np.argmax(abs(n[j])))];z=[]
  for i in face:
   u=(v[i,a],v[i,b]);z.append(u);uv.append(u);nn=n[adj[i]];nb=nn[(nn@n[j])>.82].sum(0);nb/=np.linalg.norm(nb);nor.append(nb);ll.append(len(uv))
  ar=abs(np.cross(np.asarray(z[1])-z[0],np.asarray(z[2])-z[0]));assert ar>1e-12;minuv=min(minuv,ar)
  faces.append([f'{int(i)+1}/{ll[-3+k]}/{ll[-3+k]}'for k,i in enumerate(face)])
 fmt=lambda a:' '.join(f'{x:.7f}'for x in a)
 with target.open('w')as o:
  o.write('# Actual closed original glass pane with physical thickness, metric UV.\n')
  for a in v:o.write('v '+fmt(a)+'\n')
  for a in uv:o.write('vt '+fmt(a)+'\n')
  for a in nor:o.write('vn '+fmt(a)+'\n')
  o.write('# component: '+c['name']+'\n')
  for a in faces:o.write('f '+' '.join(a)+'\n')
 rec.update({'face_start':0,'face_end':len(f),'min_source_uv_area2':float(minuv)})
 return {'asset_id':id,'lod':lod,'role':'glass','file':str(target.relative_to(HOST)),'triangles':len(f),'components':[rec],'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
def scene(id,p,roles):
 path=HOST/'Map001/Props'/id/f'{id}.tscn';out=['[gd_scene format=3]'];mats={'wood':'../C-TABLE-003/MAT_SellaWood.tres','glass':'res://assets/map001/architecture/A-WALL-006/MAT_URB_SeatedCommercialGlass_006.tres'}
 for role in roles:
  out.append(f'[ext_resource type="Material" path="{mats[role]}" id="m_{role}"]')
  for lod in ['Near','Far']:out.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{role}_{lod}.obj" id="{lod}_{role}"]')
 vec=lambda q:'Vector3('+','.join(f'{v:.6f}'for v in q)+')'
 for c in p['collision']:
  out += [f'[sub_resource type="BoxShape3D" id="{c["name"]}"]',f'size = {vec(c["size"])}']
 out += [f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{id}"','metadata/status = "Original static fixed cupboard art; no working mechanisms; source-first held, not visual/AAA approved."']
 for lod in ['Near','Far']:
  for role in roles:
   out += [f'[node name="{lod}_{role}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{lod}_{role}")',f'material_override = ExtResource("m_{role}")',f'visibility_range_end = {p["lod"]if lod=="Near"else p["far_cull"]}']
   if lod=='Far':out.append(f'visibility_range_begin = {p["lod"]}')
 out += ['[node name="StaticFurnitureProxy" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
 for c in p['collision']:
  out += [f'[node name="{c["name"]}" type="CollisionShape3D" parent="StaticFurnitureProxy"]',f'position = {vec(c["center"])}',f'shape = SubResource("{c["name"]}")']
 path.write_text('\n'.join(out)+'\n')
if __name__=='__main__':
 import warnings;warnings.filterwarnings('ignore',category=DeprecationWarning)
 t=time.monotonic();rows=[]
 for id,p in PROPS.items():
  roles=sorted(set(c['role']for c in p['components']))
  for lod in ['Near','Far']:
   for role in roles:rows.append(s.write_mesh(id,p,lod,'wood')if role=='wood'else write_glass(id,p,lod))
  scene(id,p,roles)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'profiles':PROPS,'results':rows},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{id:{**{k:p[k]for k in ['name','seats','feature','collision','lod','far_cull']},'mesh_results':[{k:r[k]for k in ['role','lod','triangles','components']}for r in rows if r['asset_id']==id]}for id,p in PROPS.items()}},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['role'],r['lod'],r['triangles'],len(r['components']))for r in rows])
