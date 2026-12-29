"""Actual native oblique T physical grade and original reusable static stock receiver instances. Fictional game-art geometry only."""
from pathlib import Path
import json,math,sys
import numpy as np
from redmarsh_layout import *
r=Path(sys.argv[1]);p=r/'production';reg=json.loads((p/'Redmarsh-physical-register.json').read_text())
def num(v):return ('%.9f'%float(v)).rstrip('0').rstrip('.') if abs(v)>1e-10 else '0'
def vec(v):return ','.join(num(q)for q in v)
def node(n,t,parent=None):return '[node name="'+n+'" type="'+t+'"'+(' parent="'+parent+'"'if parent else'')+']'
def ref(n,id,parent='.'):return '[node name="'+n+'" parent="'+parent+'" instance=ExtResource("'+id+'")]'
def ext(kind,path,id):return '[ext_resource type="'+kind+'" path="'+path+'" id="'+id+'"]'
def shape(pts,n):return ['[sub_resource type="ConcavePolygonShape3D" id="'+n+'"]','backface_collision = true','data = PackedVector3Array('+vec(np.array(pts).reshape(-1))+')','']
def road_shape():
 v=np.array(reg['tiers']['Near']['actual_road_boundary_xz']);f=np.array(reg['tiers']['Near']['actual_closed_road_ear_triangles']);T=np.column_stack((v[:,0],np.zeros(len(v)),v[:,1]));B=T.copy();B[:,1]=-.12;faces=[]
 for ix in f:faces.extend(T[ix]);faces.extend(B[ix[::-1]])
 for i in range(len(v)):
  j=(i+1)%len(v);faces.extend((T[i],B[i],B[j],T[i],B[j],T[j]))
 return faces
def side_shape(chain,walk=False):
 sec=[(.2,.1),(2.,.1),(2.,-.03),(.2,-.03)]if walk else [(0,.066),(.001,.076),(.006,.087),(.015,.095),(.027,.1),(.182,.1),(.2,.1),(.2,-.15),(0.,-.15)]
 q=np.unique(np.r_[np.linspace(0,chain.total,int(np.ceil(chain.total/.10))+1),chain.l0,chain.l0+chain.la]);faces=[]
 def pt(a,s):v=chain.xz(a[0],s);return(v[0],a[1],v[1])
 for s,t in zip(q,q[1:]):
  for a,b in zip(sec,sec[1:]+sec[:1]):
   A=pt(a,s);B=pt(a,t);C=pt(b,t);D0=pt(b,s);f=(A,B,C,A,C,D0);faces.extend(f if chain.side>0 else(A,C,B,A,D0,C))
 for t in [q[0],q[-1]]:
  c=pt((sum(x[0]for x in sec)/len(sec),sum(x[1]for x in sec)/len(sec)),t)
  for a,b in zip(sec,sec[1:]+sec[:1]):
   aa=pt(a,t);bb=pt(b,t);f=(c,aa,bb) if (t==q[0])==(chain.side>0)else(c,bb,aa);faces.extend(f)
 return faces
S={'Road':road_shape(),'NorthCurb':side_shape(NORTH),'NorthWalk':side_shape(NORTH,True),'SouthCurb':side_shape(SOUTH),'SouthWalk':side_shape(SOUTH,True)}
lod='''extends Node3D
const ROAD=preload("res://MAT_URB_Asphalt033.tres")
const CURB=preload("res://MAT_URB_Curb_Limestone.tres")
const WALK=preload("res://MAT_URB_Sidewalk_ConcreteShared.tres")
const CJ=preload("res://MAT_URB_Curb_Joint.tres")
const WJ=preload("res://MAT_URB_Sidewalk_Joint.tres")
func _ready()->void:
 var near_mesh={}
 for tier in ["Near","Far"]:
  for m:MeshInstance3D in get_node(tier).find_children("*","MeshInstance3D",true,false):
   var n=String(m.name)
   if n.contains("Asphalt"):m.set_surface_override_material(0,ROAD)
   elif n.contains("Curb"):
    m.set_surface_override_material(0,CURB);m.set_surface_override_material(1,CJ)
   elif n.contains("Walk"):
    m.set_surface_override_material(0,WALK);m.set_surface_override_material(1,WJ)
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
   if tier=="Near":
    near_mesh[n]=m;m.visibility_range_end=22.0
   else:
    m.visibility_range_begin=22.0
    if near_mesh.has(n):
     var o:MeshInstance3D=near_mesh[n];var g=o.mesh.get_aabb().merge(m.mesh.get_aabb());m.custom_aabb=g;o.custom_aabb=g
'''
(p/'redmarsh_lod.gd').write_text(lod)
a=['[gd_scene load_steps='+str(6+len(S))+' format=3]',ext('PackedScene','res://redmarsh/RedmarshOblique-Near.glb','near'),ext('PackedScene','res://redmarsh/RedmarshOblique-Far.glb','far'),ext('Script','res://redmarsh/redmarsh_lod.gd','script'),ext('PackedScene','res://D-CURB-001.tscn','stockcurb'),ext('PackedScene','res://D-SIDEWALK-001.tscn','stockwalk'),'']
for n,v in S.items():a+=shape(v,n)
a+=[node('RedmarshObliqueCore','Node3D'),'script = ExtResource("script")',ref('Near','near'),ref('Far','far'),node('ActualCoreGrade','StaticBody3D','.'),'collision_layer = 1','collision_mask = 0']
for n in S:a += [node(n,'CollisionShape3D','ActualCoreGrade'),'shape = SubResource("'+n+'")']
# West is four genuine existing stock modules w/ original scenes and original material, not new GLB copy.
a+=[node('OriginalWestStockFlanks','Node3D','.')]
for i in range(4):
 for n,id in [('Curb','stockcurb'),('Walk','stockwalk')]:a+=[ref(n+str(i),id,'OriginalWestStockFlanks'),f'position = Vector3(0,0,{-4*(i+1)})','rotation = Vector3(0,3.141592653589793,0)']
for name,pos,angle in [('MainEntry',PORTS['Entry'],0.),('MainExit',PORTS['Exit'],0.),('ObliquePort',PORTS['Oblique'],-ANGLE)]:a+=[node(name,'Marker3D','.'),'position = Vector3('+vec(pos)+')','rotation = Vector3(0,'+num(angle)+',0)']
(p/'PF_URB_Redmarsh_ObliqueT.tscn').write_text('\n'.join(a)+'\n')
b=['[gd_scene load_steps=6 format=3]',ext('PackedScene','res://redmarsh/PF_URB_Redmarsh_ObliqueT.tscn','new'),ext('PackedScene','res://D-ROAD-001.tscn','road'),ext('PackedScene','res://D-CURB-001.tscn','curb'),ext('PackedScene','res://D-SIDEWALK-001.tscn','walk'),ext('Script','res://redmarsh/optional_shared_neutral_profile.gd','profile'),'']
b+=[node('RedmarshActualThreeStockTerminals','Node3D'),'script = ExtResource("profile")',ref('Junction','new')]
for name,loc,yaw in [('EntryNeighbor',(4,0,4),0.),('ExitNeighbor',(4,0,-16),0.),('ObliqueNeighbor',(14,0,-9),-ANGLE)]:
 b +=[node(name,'Node3D','.'),'position = Vector3('+vec(loc)+')','rotation = Vector3(0, '+num(yaw)+',0)']
 for q,id,pos,localyaw in [('Road','road',(-4,0,0),0.),('RightCurb','curb',(4,0,0),0.),('RightWalk','walk',(4,0,0),0.),('LeftCurb','curb',(-4,0,-4),math.pi),('LeftWalk','walk',(-4,0,-4),math.pi)]:
  b +=[ref(q,id,name),'position = Vector3('+vec(pos)+')','rotation = Vector3(0, '+num(localyaw)+',0)']
(p/'PF_Map001_Redmarsh_Actual_Stock_Fixture.tscn').write_text('\n'.join(b)+'\n')
(p/'optional_shared_neutral_profile.gd').write_text('''extends Node3D
@export var apply_shared_neutral_profile:bool=true
const PROFILE={
 "res://MAT_URB_Curb_Limestone.tres": preload("res://shared_briarmere_r21/BriarmereR2_Limestone.tres"),
 "res://MAT_URB_Sidewalk_ConcreteShared.tres": preload("res://shared_briarmere_r21/BriarmereR2_CastSlab.tres"),
 "res://MAT_URB_Curb_Joint.tres": preload("res://shared_briarmere_r21/BriarmereR2_CurbJoint.tres"),
 "res://MAT_URB_Sidewalk_Joint.tres": preload("res://shared_briarmere_r21/BriarmereR2_WalkJoint.tres"),
}
func _ready()->void:
 if not apply_shared_neutral_profile:return
 for root_node in [$Junction,$EntryNeighbor,$ExitNeighbor,$ObliqueNeighbor]:
  for m:MeshInstance3D in root_node.find_children("*","MeshInstance3D",true,false):
   for j in range(m.mesh.get_surface_count()):
    var old=m.get_surface_override_material(j)
    if old and PROFILE.has(old.resource_path):m.set_surface_override_material(j,PROFILE[old.resource_path])
''')
# Actual controller fixture paths: true curve sidewalk centerline and extension onto existing straight stock, not a navigation mesh or tactical design.
paths={}
def record(name,pts,g):
 pts=np.asarray(pts,float);seq=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];paths[name]={'points':pts.tolist(),'grade':g,'length':float(seq[-1])}
record('MainRoad',[[4,2],[4,-18]],0.)
record('WestWalk',[[-1.10,2],[-1.10,-18]],.1)
z=PORT-((PORT[0]-4)/D[0])*D;record('ObliqueRoad',[z.tolist(),(PORT+2*D).tolist()],0.)
for name,chain in [('NorthWalk',NORTH),('SouthWalk',SOUTH)]:
 pts=chain.xz(1.10,np.unique(np.r_[np.linspace(0,chain.total,161),chain.l0,chain.l0+chain.la]))
 pts=np.vstack((pts[0]-chain.a*2,pts,pts[-1]+D*2));record(name,pts,.1)
(p/'actual-test-paths.json').write_text(json.dumps({'paths':paths,'scope':'Actual original controller walk on physical scenery, no gameplay system or tactical claims.'},separators=(',',':'))+'\n')
(p/'physics-register.json').write_text(json.dumps({'actual_native_core_collision_counts':{n:len(f)//3 for n,f in S.items()},'west_side_is_four_existing_stock_instance_pairs':True,'road_level':0.,'stock_walk_grade':.1,'north_round_return':NORTH.stats(),'south_round_return':SOUTH.stats()},indent=2)+'\n')
