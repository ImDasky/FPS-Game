from pathlib import Path
from math import *
import json
p=Path(__file__).resolve().parent;d=p/'native';mats={'CastDeck':'cast','Caps':'cast','Apron':'cast','Plaster':'plaster','Fins':'coat','Seals':'seal'}
def v(a):return 'Vector3('+','.join(f'{f:.6f}' for f in a)+')'
def node(n,t,parent=None):return f'[node name="{n}" type="{t}"'+(f' parent="{parent}"' if parent else '')+']'
def ext(t,path,k):return f'[ext_resource type="{t}" path="{path}" id="{k}"]'
def geom(ob,n,lv,par,loc=None):
 k=ob+lv;s=[node(n,'MeshInstance3D',par),'mesh = ExtResource("'+k+'")','material_override = ExtResource("'+mats[ob]+'")',(('visibility_range_end = ' if lv=='Near' else 'visibility_range_begin = ')+('7.0' if ob=='Apron' else '13.0'))]
 if loc:s+=[f'position = {v(loc)}']
 return s
common=[]
for n in mats:
 for lv in ('Near','Far'):
  common.append(ext('Mesh','SM_URB_Loggia_'+n+('_LOD1' if lv=='Far' else '')+'_002.obj',n+lv))
for k,path in {'cast':'res://MAT_URB_Concrete_Cast_001.tres','plaster':'res://MAT_URB_Plaster_Painted_001.tres','coat':'res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres','seal':'res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Buffer.tres'}.items():common.append(ext('Material',path,k))
# Static visual bounds only; no safety or real structural claims. Static collision ignores tiny finish ribs to avoid contact chatter.
parts=[]
def rect(n,x0,x1,y0,y1,z0,z1):parts.append((n,'BoxShape3D','size = '+v((x1-x0,y1-y0,z1-z0)),tuple((a+b)/2 for a,b in [(x0,x1),(y0,y1),(z0,z1)])))
def solid(n,pts):parts.append((n,'ConvexPolygonShape3D','points = PackedVector3Array('+','.join(f'{a:.6f}' for pt in pts for a in pt)+')',(0,0,0)))
# Deck physical plane runs to datum at -1.5m, then flat through rear socket. Preserve actual graded top.
solid('GradedWalkingFloor',[(x,yy,z) for x in (0,4) for z,top in [(0,-.012),(-1.5,0),(-1.65,0)] for yy in (-.179,top)])
for nm,x0,x1 in [('West',0,.153),('East',3.847,4)]:rect(nm+'Return',x0,x1,-.012,2.821,-1.5,0)
se=[(.153,.095),(.249,.276),(.249,1.5),(.153,1.5)]
for n,profile in [('West',se),('East',[(4-x,y) for x,y in se])]:solid(n+'SplayedShoulder',[(x,yy,-y) for x,y in profile for yy in (-.012,2.821)])
rect('RearWest',0,1.,0,2.821,-1.65,-1.5);rect('RearEast',2.248,4,0,2.821,-1.65,-1.5);rect('RearLintel',1.,2.248,2.224,2.821,-1.65,-1.5)
rect('GalleryApron',.153,3.847,-.012,.953,-.202,-.023);rect('PrivacySeat',2.632,3.747,-.012,.934,-.455,-.195)
rect('Threshold',1.01,2.238,0,.0117,-1.5,-1.407)
head=['[gd_scene format=3]']+common
for n,t,s,pos in parts:head+=['[sub_resource type="'+t+'" id="shape_'+n+'"]',s]
head +=[node('InsetCourtyardLoggia','Node3D'),'metadata/id = "A-BALCONY-002"','metadata/usage = "4m wide / 3m level / 1.65m depth. Datum start front +Z at finish grade. Single lower floor per level; for the final top use the supplied separate top closure, do not stack two slabs."']
for lv in ('Near','Far'):
 head+=[node(lv,'Node3D','.')]
 for ob in mats:head+=geom(ob,ob,lv,lv)
head+=[node('StructuralContact','StaticBody3D','.'),'collision_layer = 1','collision_mask = 0']
for n,t,s,pos in parts:head+=[node(n,'CollisionShape3D','StructuralContact'),'shape = SubResource("shape_'+n+'")','position = '+v(pos)]
pf='PF_URB_Shallow_Inset_Courtyard_Loggia_002.tscn'
(d/pf).write_text('\n'.join(head)+'\n')
# Closure is literally the same floor mesh at the next datum, not a hidden overlapping faux ceiling.
cap=['[gd_scene format=3]']+[q for q in common if 'CastDeck' in q or 'id="cast"' in q]+['[sub_resource type="BoxShape3D" id="shape"]','size = Vector3(4,0.165,1.65)',node('TopClosureAtOrigin','Node3D'),'metadata/role = "Only place at the last unoccupied upper-storey datum."']
for lv in ('Near','Far'):cap+=geom('CastDeck','Deck'+lv,lv,'.')
cap +=[node('CeilingContact','StaticBody3D','.'),'collision_layer = 1','collision_mask = 0',node('Closure','CollisionShape3D','CeilingContact'),'position = Vector3(2,-0.0965,-0.825)','shape = SubResource("shape")']
(d/'PF_URB_Loggia_Last_Level_Closure_002.tscn').write_text('\n'.join(cap)+'\n')
base='res://assets/map001/architecture/A-BALCONY-002/';frame='res://assets/map001/architecture/A-DOOR_FRAME-002/PF_URB_Interior_Powder_Frame_002.tscn'
h=['[gd_scene format=3]',ext('PackedScene',base+pf,'module'),ext('PackedScene',base+'PF_URB_Loggia_Last_Level_Closure_002.tscn','cap'),ext('PackedScene',frame,'door'),node('ActualFourLoggiasAndExistingDoor','Node3D')]
for j in range(2):
 for i in range(2):
  x=4.*i;y=3.*j
  h+=[f'[node name="Loggia_{i}_{j}" parent="." instance=ExtResource("module")]','position = '+v((x,y,0)),f'[node name="OpenReceiver_{i}_{j}" parent="." instance=ExtResource("door")]','position = '+v((x+1.,y,-1.65))]
  if j==1:h+=[f'[node name="FinalClosure_{i}" parent="." instance=ExtResource("cap")]','position = '+v((x,6,0))]
(p/'fixtures/PF_URB_Loggia_Four_Joined_002.tscn').write_text('\n'.join(h)+'\n')
