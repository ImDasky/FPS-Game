"""Manufacture static, engine-native instances and collision for the actual single concave grade, both cast curb returns, four short leads and the 6 original unmodified 4m runs."""
from pathlib import Path
import sys,argparse,json,math
import numpy as np
from scipy.spatial import Delaunay,cKDTree
from layout import FULL,SHORT,PORTS
from author_junction import footprint,inside,R,C,NC
vec=lambda v:', '.join(f'{q:.8g}'for q in v)
def pv(xs):return 'PackedVector3Array('+', '.join(vec(p)for p in xs)+')'
def sceneh(k):return [f'[gd_scene load_steps={k} format=3]','']
def ext(n,type,id):return '[ext_resource type="'+type+'" path="'+n+'" id="'+id+'"]'
def facet(a,b,c):
 arr=np.asarray([a,b,c]);n=np.cross(arr[1]-arr[0],arr[2]-arr[0]);return arr if n[1]<=0 else arr[[0,2,1]]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);p=ap.parse_args().out
 (p/'calver_lod.gd').write_text('''@tool
extends Node3D
const ROAD=preload("res://MAT_URB_Asphalt033.tres")
const STONE=preload("res://MAT_URB_Curb_Limestone.tres")
const KERF=preload("res://MAT_URB_Curb_Joint.tres")
const WALK=preload("res://MAT_URB_Sidewalk_ConcreteShared.tres")
const JOINT=preload("res://MAT_URB_Sidewalk_Joint.tres")
func mesh_nodes(o:Node)->Array[MeshInstance3D]:
    var rr:Array[MeshInstance3D]=[]
    if o is MeshInstance3D:rr.append(o as MeshInstance3D)
    for c in o.get_children():rr.append_array(mesh_nodes(c))
    return rr
func _ready()->void:
    var lookup={}
    for t in ["Near","Far"]:
        for m in mesh_nodes(get_node(t)):
            var k=String(m.name)
            m.set_surface_override_material(0,ROAD if k=="Carriageway" else STONE if k.ends_with("CurbBody") else KERF if k.ends_with("CurbJoint") else WALK if k.ends_with("WalkBody") else JOINT)
            if t=="Near":m.visibility_range_end=20.
            else:m.visibility_range_begin=20.
            if not lookup.has(k):lookup[k]=[]
            lookup[k].append(m)
    for k in lookup:
        var pair=lookup[k]
        if pair.size()!=2:push_error("Unpaired Calver role "+k);continue
        var b:AABB=pair[0].mesh.get_aabb().merge(pair[1].mesh.get_aabb())
        pair[0].custom_aabb=b;pair[1].custom_aabb=b
''')
 entities=[('Core','CalverYard'),('Lead15','CalverLead15')]
 for node,f in entities:
  s=sceneh(6 if node=='Lead15'else 5)+[ext('res://calver/'+f+'-Near.glb','PackedScene','near'),ext('res://calver/'+f+'-Far.glb','PackedScene','far'),ext('res://calver/calver_lod.gd','Script','lod')];sh=[]
  if node=='Lead15':
   profile=[(0,-.15),(0,.066),(.001,.076),(.006,.087),(.015,.095),(.027,.10),(.182,.10),(.2,.10),(.2,-.15)]
   s+=['','[sub_resource type="ConvexPolygonShape3D" id="curb"]','points = '+pv([(x,y,-t)for t in [0,1.5]for x,y in profile]),'','[sub_resource type="BoxShape3D" id="walk"]','size = Vector3(1.8, 0.13, 1.5)']
   sh=[('Curb','curb',(0,0,0)),('Walk','walk',(1.1,.035,-.75))]
  else:
   # collision uses the same analytical curved footprint. Include a sparse interior web so every concave return boundary edge can be verified against the exact walk divisions.
   bd=footprint(False);ii=np.stack(np.meshgrid(np.arange(.5,16.,.75),np.arange(.5,16.,.75)),axis=-1).reshape(-1,2);ii=ii[inside(ii)];ii=ii[cKDTree(bd).query(ii)[0]>.26];pts=np.vstack([bd,ii]);ff=Delaunay(pts).simplices;ff=ff[inside(pts[ff].mean(1))];e=np.vstack((ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]));edge,ct=np.unique(np.sort(e,axis=1),axis=0,return_counts=True);assert {tuple(w)for w in edge[ct==1]}=={tuple(sorted((j,(j+1)%len(bd))))for j in range(len(bd))}
   pol=[];vs=np.c_[pts[:,0],pts[:,0]*0,-pts[:,1]]
   for tri in ff:pol.extend(facet(*vs[tri]))
   surface=0.0
   for i in range(0,len(pol),3):surface+=abs(np.cross(pol[i+1]-pol[i],pol[i+2]-pol[i])[1])*.5
   # Translate the actual curb cross profile around each original 2.5m radius, including low toe and fully level sidewalk walking strip; no oversimplified flat giant box extending into the missing east quadrants.
   prof=[(0.,0.),(0.,.066),(.001,.076),(.006,.087),(.015,.095),(.027,.10),(.182,.10),(.2,.10),(2.,.10)]
   shlist=[]
   for corner in ['South','North']:
    arr=[]
    def pt(theta,u,h):
     d=R-u
     return np.array((C[0]-d*math.cos(theta),h,-C[1]-d*math.sin(theta)))if corner=='South'else np.array((NC[0]-d*math.sin(theta),h,-NC[1]+d*math.cos(theta)))
    for j in range(40):
     a,b=j*math.pi/80,(j+1)*math.pi/80
     for (u,y),(v,z) in zip(prof,prof[1:]):
      i,l,m,n=pt(a,u,y),pt(b,u,y),pt(b,v,z),pt(a,v,z);arr.extend(facet(i,l,m));arr.extend(facet(i,m,n))
    shlist.append(arr)
   s[0]='[gd_scene load_steps=7 format=3]'
   for id,vs2 in [('road',pol),('south',shlist[0]),('north',shlist[1])]:s+=['','[sub_resource type="ConcavePolygonShape3D" id="'+id+'"]','data = '+pv(vs2),'backface_collision = true'];sh.append((id.title(),id,(0,0,0)))
   (p/'collider-register.json').write_text(json.dumps({'original_concave_road_footprint_m2':surface,'road_collision_triangles':len(pol)//3,'physically_graided_footway_triangles_per_corner':len(shlist[0])//3,'verified_boundary_edges':len(bd),'center_plane_y':0.,'walking_plane_y':.1,'actual_low_curb_toe_height':.066,'geo_scope':'Static game asset, not a real roadway.'},indent=2)+'\n')
  s+=['','[node name="Calver'+node+'" type="Node3D"]','script = ExtResource("lod")','','[node name="Near" parent="." instance=ExtResource("near")]','','[node name="Far" parent="." instance=ExtResource("far")]','','[node name="GradeBody" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
  for n,id,pos in sh:s+=['','[node name="Grade'+n+'" type="CollisionShape3D" parent="GradeBody"]','position = Vector3('+vec(pos)+')','shape = SubResource("'+id+'")']
  (p/('Calver'+node+'.tscn')).write_text('\n'.join(s)+'\n')
 s=sceneh(5)+[ext('res://calver/CalverCore.tscn','PackedScene','core'),ext('res://calver/CalverLead15.tscn','PackedScene','short'),ext('res://D-CURB-001.tscn','PackedScene','curb'),ext('res://D-SIDEWALK-001.tscn','PackedScene','walk'),'','[node name="CalverYard" type="Node3D"]','','[node name="Core" parent="." instance=ExtResource("core")]']
 def inst(s,n,k,x,t,a):s+=['','[node name="'+n+'" parent="." instance=ExtResource("'+k+'")]','position = Vector3('+vec((x,0.,-t))+')','rotation = Vector3(0, '+str(a)+', 0)']
 for name,x,t,y in SHORT:inst(s,'Short'+name,'short',x,t,y)
 for name,x,t,y in FULL:
  inst(s,'Original'+name+'Curb','curb',x,t,y);inst(s,'Original'+name+'Walk','walk',x,t,y)
 for name,x,t,y in PORTS:s+=['','[node name="'+name+'Port" type="Marker3D" parent="."]','position = Vector3('+vec((x,0.,-t))+')','rotation = Vector3(0, '+str(y)+', 0)']
 (p/'PF_URB_Calver_Yard_T_Junction.tscn').write_text('\n'.join(s)+'\n')
 a=sceneh(3)+[ext('res://calver/PF_URB_Calver_Yard_T_Junction.tscn','PackedScene','center'),ext('res://StreetSegment_001.tscn','PackedScene','original'),'','[node name="CalverTriplePortProof" type="Node3D"]']
 inst(a,'Junction','center',0,0,0);inst(a,'SouthApproach','original',0,-4,0);inst(a,'NorthApproach','original',0,16,0);inst(a,'EastApproach','original',16,4,-math.pi/2)
 # East orientation x_native -> +Z, so its x0 edge is t=12, not t4, after a -90 degree yaw.
 a[-2]='position = Vector3(16, 0, -12)'
 (p/'PF_Map001_Calver_Three_Port_Proof.tscn').write_text('\n'.join(a)+'\n')
if __name__=='__main__':main()
