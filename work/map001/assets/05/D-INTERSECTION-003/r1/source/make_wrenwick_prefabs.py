"""Actual Godot prefab, level angular footprint, curved variable-width physical curb support and narrower matching branch fixture. Main terminal hosts are original exact existing street modules."""
import math,sys,json
from pathlib import Path
import numpy as np
r=Path(sys.argv[1]);d=r/'production'
def num(v):return ('%.8f'%v).rstrip('0').rstrip('.') if abs(v)>5e-10 else '0'
def coords(a):return ', '.join(num(float(x))for x in a)
def node(n,t,p=None):return f'[node name="{n}" type="{t}"'+(f' parent="{p}"'if p else '')+']'
def inst(n,ref,p):return f'[node name="{n}" parent="{p}" instance=ExtResource("{ref}")]'
def ext(kind,path,id):return f'[ext_resource type="{kind}" path="{path}" id="{id}"]'
def shape_resource(n,pts):return [f'[sub_resource type="ConcavePolygonShape3D" id="{n}"]','backface_collision = true','data = PackedVector3Array('+coords(np.asarray(pts).ravel())+')','']
def polygon(vertices,center):
 v=[(x,0,z)for x,z in vertices];return sum(([center,a,b]for a,b in zip(v,v[1:]+v[:1])),[])
def footprint(fixture=False):
 if fixture:return polygon([(16,-4),(20,-4),(20,-8),(16,-8)],(18,0,-6))
 return polygon([(0,0),(8,0),(8,-2),(10,-4),(16,-4),(16,-8),(10,-8),(8,-10),(8,-12),(0,-12)],(5,0,-6))
def chain(P,var=True,reflect=False):
 P=np.asarray(P,float);D=np.diff(P,axis=0);length=np.linalg.norm(D,axis=1);ed=np.r_[0,np.cumsum(length)];u=D/length[:,None];n=np.column_stack((-u[:,1],u[:,0]));M=[n[0]]
 for k in range(1,len(n)):
  a=n[k-1]+n[k];M.append(a/np.dot(a,n[k]))
 M=np.array(M+[n[-1]])
 q=np.unique(np.r_[np.linspace(0,ed[-1],int(np.ceil(ed[-1]/.10))+1),ed])
 def pos(a,s,y):
  z=np.clip(s/(2+np.sqrt(8)),0,1);w=2-z*z*(3-2*z)if var else 1.;qq=a if a<=.2 else .2+(a-.2)*(w-.2)/1.8;k=np.searchsorted(ed[1:-1],s,side='right');f=(s-ed[k])/length[k];v=P[k]+f*D[k]+qq*((1-f)*M[k]+f*M[k+1]);return (v[0],y,-12-v[1] if reflect else v[1])
 return pos,q
def sweep(pos,stations,cast):
 parts=[(.2,.1),(2.,.1),(2.,-.03),(.2,-.03)]if cast else [(0,.066),(.001,.076),(.006,.087),(.015,.095),(.027,.1),(.182,.1),(.2,.1),(.2,-.15),(0,-.15)]
 faces=[]
 for t0,t1 in zip(stations,stations[1:]):
  for j,(a,h)in enumerate(parts):
   b,k=parts[(j+1)%len(parts)];A=pos(a,t0,h);B=pos(a,t1,h);C=pos(b,t1,k);D=pos(b,t0,k);faces.extend((A,B,C,A,C,D))
 for t in [stations[0],stations[-1]]:
  c=pos(sum(x[0]for x in parts)/len(parts),t,sum(x[1]for x in parts)/len(parts))
  for j,a in enumerate(parts):
   b=parts[(j+1)%len(parts)];faces.extend((c,pos(a[0],t,a[1]),pos(b[0],t,b[1])))
 return faces
def shapes(fix=False):
 p=[[16,-4],[20,-4]]if fix else [[8,0],[8,-2],[10,-4],[16,-4]];result={'Road' : footprint(fix)}
 for name,refl in [('North',False),('South',True)]:
  pos,q=chain(p,not fix,refl)
  result[name+'Curb']=sweep(pos,q,False);result[name+'Walk']=sweep(pos,q,True)
 if not fix:
  def west(q,s,y):return(-q,y,-s)
  z=np.array([0,4,8,12.]);result['WestCurb']=sweep(west,z,False);result['WestWalk']=sweep(west,z,True)
 return result
lod='''extends Node3D
const ASPHALT=preload("res://wrenwick/MAT_URB_WrenwickRegisteredAsphalt.tres")
const STONE=preload("res://MAT_URB_Curb_Limestone.tres")
const CAST=preload("res://MAT_URB_Sidewalk_ConcreteShared.tres")
const CJ=preload("res://MAT_URB_Curb_Joint.tres")
const SJ=preload("res://MAT_URB_Sidewalk_Joint.tres")
func _ready()->void:
 var near_meshes={}
 for tier in ["Near","Far"]:
  for m:MeshInstance3D in get_node(tier).find_children("*","MeshInstance3D",true,false):
   var name_txt=String(m.name)
   if name_txt.contains("Asphalt"):m.set_surface_override_material(0,ASPHALT)
   elif name_txt.contains("Curb"):
    m.set_surface_override_material(0,STONE);m.set_surface_override_material(1,CJ)
   elif name_txt.contains("Walk"):
    m.set_surface_override_material(0,CAST);m.set_surface_override_material(1,SJ)
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
   if tier=="Near":near_meshes[name_txt]=m;m.visibility_range_end=22.
   else:
    m.visibility_range_begin=22.
    if near_meshes.has(name_txt):
     var n:MeshInstance3D=near_meshes[name_txt]
     var common=n.mesh.get_aabb().merge(m.mesh.get_aabb());n.custom_aabb=common;m.custom_aabb=common
'''
(d/'wrenwick_lod.gd').write_text(lod)
reg={}
for fix,stem,prefab in [(False,'WrenwickAlley','PF_URB_WrenwickAlley_Junction'),(True,'WrenwickMatchedAlleyFixture','PF_Map001_Wrenwick_Narrow_Matched_Fixture')]:
 boxes=shapes(fix);S=[f'[gd_scene load_steps={4+len(boxes)} format=3]','',ext('PackedScene',f'res://wrenwick/{stem}-Near.glb','near'),ext('PackedScene',f'res://wrenwick/{stem}-Far.glb','far'),ext('Script','res://wrenwick/wrenwick_lod.gd','L'),''];reg[stem]={}
 for n,pts in boxes.items():S+=shape_resource(n,pts);reg[stem][n]=len(pts)//3
 S += [node(stem,'Node3D'),'script = ExtResource("L")','',inst('Near','near','.'),'',inst('Far','far','.'),'',node('StreetGrade','StaticBody3D','.'),'collision_layer = 1','collision_mask = 0','']
 for n in boxes:S += [node(n,'CollisionShape3D','StreetGrade'),f'shape = SubResource("{n}")','']
 if not fix:
  for name,p,rot in [('MainEntry',(4,0,0),0),('MainExit',(4,0,-12),0),('NarrowAlleyExit',(16,0,-6),-math.pi/2)]:S += [node(name,'Marker3D','.'),'position = Vector3('+coords(p)+')','rotation = Vector3(0, '+num(rot)+', 0)','']
 (d/(prefab+'.tscn')).write_text('\n'.join(S))
S=['[gd_scene load_steps=6 format=3]','',ext('PackedScene','res://wrenwick/PF_URB_WrenwickAlley_Junction.tscn','new'),ext('PackedScene','res://wrenwick/PF_Map001_Wrenwick_Narrow_Matched_Fixture.tscn','alley')]
for tag,id in [('R','D-ROAD-001'),('C','D-CURB-001'),('W','D-SIDEWALK-001')]:S.append(ext('PackedScene','res://'+id+'.tscn',tag))
S+=['',node('ActualWrenwickThreeTerminalAssembly','Node3D'),'',inst('Junction','new','.'),'',inst('GenuineNarrowContinuation','alley','.'),'']
for name,base in [('Entry',4.),('Exit',-12.)]:
 for role,id,loc,yaw in [('Road','R',(0,0,base),0.),('EastCurb','C',(8,0,base),0.),('EastWalk','W',(8,0,base),0.),('WestCurb','C',(0,0,base-4),math.pi),('WestWalk','W',(0,0,base-4),math.pi)]:
  S += [inst(name+role,id,'.'),'position = Vector3('+coords(loc)+')','rotation = Vector3(0, '+num(yaw)+', 0)','']
(d/'PF_Map001_Wrenwick_Actual_Three_Terminal_Assembly.tscn').write_text('\n'.join(S))
(d/'physics-register.json').write_text(json.dumps({'actual_collision_triangles':reg,'main_level':0.,'walk_grade':.1,'matching_fixture_not_second_inventory_item':True},indent=2)+'\n')
