"""In-engine prefab, non-overhanging native physics and matching straight terminal test fixture. Native data on road datum, real source dimensions."""
import math,json,hashlib,argparse
from pathlib import Path
from build_briarmere_turn import L, ARC, planar, ROLES, MATERIALS, PINS, exact_profile
def bent(x,y,t):a,z=planar(x,t);return(float(a),y,float(z))
def num(c):return ('%.8f'%c).rstrip('0').rstrip('.') if abs(c)>5e-10 else '0'
def coords(a):return ', '.join(num(c) for c in a)
def shape(name):
 if name in ('Road','InnerWalk','OuterWalk'):
  x0,x1,yt,yb={'Road':(0,8,0,-.12),'InnerWalk':(8.2,10,.1,-.03),'OuterWalk':(-2,-.2,.1,-.03)}[name];section=[(x0,yt),(x1,yt),(x1,yb),(x0,yb)]
 else:
  pr=[(0,.066),(.001,.076),(.006,.087),(.015,.095),(.027,.1),(.182,.1),(.2,.1)];sg=lambda dx:8+dx if name=='InnerCurb'else -dx;top=sorted([(sg(x),y)for x,y in pr]);section=top+[(top[-1][0],-.15),(top[0][0],-.15)]
 faces=[];count=192
 for i in range(count):
  t0=i*L/count;t1=(i+1)*L/count
  for j,(a,h)in enumerate(section):
   b,k=section[(j+1)%len(section)]
   A=bent(a,h,t0);B=bent(a,h,t1);C=bent(b,k,t1);D=bent(b,k,t0);faces.extend((A,B,C,A,C,D))
 for t in (0,L):
  gc=bent(sum(q[0]for q in section)/len(section),sum(q[1]for q in section)/len(section),t)
  for j,p in enumerate(section):
   a=bent(*p,t);b=bent(*section[(j+1)%len(section)],t)
   faces.extend((gc,a,b)if t==0 else(gc,b,a))
 return faces
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);O=p.parse_args().out;O.mkdir(exist_ok=True,parents=True)
 m=['Asphalt','AsphaltDetail','Limestone','CurbJoint','CastSlab','WalkJoint'];real=['Asphalt033','AsphaltDetail','Curb_Limestone','Curb_Joint','Sidewalk_ConcreteShared','Sidewalk_Joint']
 # Material roles use actual canonical TRES. Explicit true LOD files, do not invent geometry after import.
 gd='extends Node3D\nconst PROVIDED = {\n'+''.join('    "'+k+'": preload("res://MAT_URB_'+n+'.tres"),\n'for k,n in zip(m,real))+'}\n'
 gd+='''func meshes(node: Node) -> Array[MeshInstance3D]:
    var result:Array[MeshInstance3D]=[]
    for child in node.get_children():
        if child is MeshInstance3D:result.append(child)
        result.append_array(meshes(child))
    return result
func _ready() -> void:
    var by_role={}
    for layer in [$Near,$Far]:
        for m in meshes(layer):
            var key=String(m.name)
            if not by_role.has(key):by_role[key]=[]
            by_role[key].append(m)
            for i in m.mesh.get_surface_count():
                var stock=m.mesh.surface_get_material(i)
                if stock==null or not PROVIDED.has(stock.resource_name):push_error("Missing Briarmere source material role: "+key);continue
                m.set_surface_override_material(i,PROVIDED[stock.resource_name])
            if layer==$Near:m.visibility_range_end=20.
            else:m.visibility_range_begin=20.
    for key in by_role:
        var items=by_role[key]
        if items.size()==2:
            var bounds:AABB=items[0].mesh.get_aabb().merge(items[1].mesh.get_aabb())
            items[0].custom_aabb=bounds;items[1].custom_aabb=bounds
'''
 (O/'briarmere_lod.gd').write_text(gd)
 st=['[gd_scene load_steps=9 format=3]','[ext_resource type="PackedScene" path="res://briarmere/BriarmereQuarter-Near.glb" id="near"]','[ext_resource type="PackedScene" path="res://briarmere/BriarmereQuarter-Far.glb" id="far"]','[ext_resource type="Script" path="res://briarmere/briarmere_lod.gd" id="script"]'];counts={}
 for name,_,_ in ROLES:
  f=shape(name);counts[name]=len(f)//3;st+=['','[sub_resource type="ConcavePolygonShape3D" id="'+name+'"]','backface_collision = false','data = PackedVector3Array('+coords(v for p in f for v in p)+')']
 st+=['','[node name="BriarmereQuarterSixBays" type="Node3D"]','script = ExtResource("script")','','[node name="Near" parent="." instance=ExtResource("near")]','','[node name="Far" parent="." instance=ExtResource("far")]','','[node name="StreetShell" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
 for k,_,_ in ROLES:st+=['','[node name="'+k+'" type="CollisionShape3D" parent="StreetShell"]','shape = SubResource("'+k+'")']
 st+=['','[node name="EntrySnap" type="Marker3D" parent="."]','position = Vector3(4, 0, 0)','','[node name="ExitSnap" type="Marker3D" parent="."]','position = Vector3(20, 0, -16)','rotation = Vector3(0, -1.5707963267948966, 0)','']
 (O/'PF_URB_Briarmere_Quarter_Corner.tscn').write_text('\n'.join(st))
 h=['[gd_scene load_steps=5 format=3]','[ext_resource type="PackedScene" path="res://briarmere/PF_URB_Briarmere_Quarter_Corner.tscn" id="new"]'];h += ['[ext_resource type="PackedScene" path="res://'+id+'.tscn" id="'+k+'"]'for k,id in [('road','D-ROAD-001'),('curb','D-CURB-001'),('walk','D-SIDEWALK-001')]];h+=['','[node name="BriarmereQuarterTurnTerminals" type="Node3D"]','','[node name="Bend" parent="." instance=ExtResource("new")]']
 for name,loc,yaw in [('EntryNeighbor',(4,0,4),0.),('ExitNeighbor',(20.,0,-16.),-math.pi/2)]:
  h+=['','[node name="'+name+'" type="Node3D" parent="."]','position = Vector3('+coords(loc)+')','rotation = Vector3(0, '+num(yaw)+', 0)']
  for k,kind,loc,yaw in [('Road','road',(-4,0,0),0),('InsideCurb','curb',(4,0,0),0),('InsideWalk','walk',(4,0,0),0),('OutsideCurb','curb',(-4,0,-4),math.pi),('OutsideWalk','walk',(-4,0,-4),math.pi)]:
   h+=['','[node name="'+k+'" parent="'+name+'" instance=ExtResource("'+kind+'")]','position = Vector3('+coords(loc)+')','rotation = Vector3(0, '+num(yaw)+', 0)']
 (O/'PF_Map001_Briarmere_Matched_Terminals.tscn').write_text('\n'.join(h)+'\n');(O/'physics-register.json').write_text(json.dumps({'static_body_count':1,'concave_shapes':counts,'sweep_stations':193,'analytic_profile_max_station_spacing_m':L/192,'curb_profile_provenance':'actual original R2 curb physical profile; 100mm edge height, level asphalt/sidewalk. No real-world engineering use.'},indent=2)+'\n')
if __name__=='__main__':
 main()
 import numpy as np
 O=Path(__import__('sys').argv[-1]);t=np.linspace(0,L,961);x,z,ang,turn=exact_profile(t)
 (O/'center-profile.json').write_text(json.dumps({'station_spacing_m':L/960,'station_length_m':L,'true_arc_m':ARC,'center_x':x.tolist(),'center_z_advance':z.tolist()},separators=(',',':'))+'\n')

