"""Build the reusable passive Godot prefab and a four-instance real stack. Mobile static collision carries a dedicated cheaper skin with a true hand opening and all four feet; no solid box replaces open space beneath the chair. No gameplay/animation/autostacking callback is introduced."""
from geometry import *
from scipy.optimize import brentq
a=A;files=[]
V=[0,.025,.062,.12,.28,.40,.46,.49,.53,.59,.67,.74];V+=list(brentq(lambda v:fun(v)[1]-y,.7,1)for y in [710,734,762,785]);V=np.array(sorted(set(V+[.965,1.])))
U=np.array([-1.,-.73,-.40,-.287,0,.287,.40,.73,1.]);verts=[];tri=[]
def add(p):verts.append(np.array(p)/1000.);return len(verts)-1
def quad(a,b,c,d):tri.extend([[a,b,c],[a,c,d]])
si={};lo=brentq(lambda v:fun(v)[1]-734,.7,1);hi=brentq(lambda v:fun(v)[1]-762,.7,1)
for sign in [1,-1]:
 for i,u in enumerate(U):
  for j,v in enumerate(V):
   p,n=surf(u,v);si[sign,i,j]=add(p+sign*4.65*n)
 for i,u in enumerate(U[:-1]):
  for j,v in enumerate(V[:-1]):
   if u>=-.287 and U[i+1]<=.287 and v>lo-1e-7 and V[j+1]<hi+1e-7:continue
   q=[si[sign,i,j],si[sign,i,j+1],si[sign,i+1,j+1],si[sign,i+1,j]];quad(*(q if sign==1 else q[::-1]))
# Close the cheap shell boundary including handgrip edges. Do not silently fill the opening with a convex hull.
edges={}
for f in tri[:len(tri)//2]:
 for ii,ij in zip(f,[f[1],f[2],f[0]]):
  k=tuple(sorted((ii,ij)));edges.setdefault(k,[]).append((ii,ij))
delta=len(U)*len(V)
for k,pairs in edges.items():
 if len(pairs)==1:
  i,j=pairs[0];quad(i,j+delta,i+delta,i)if False else quad(i,i+delta,j+delta,j)
skin_faces=len(tri)
def rod(stations,n=6):
 pp=np.array(stations);rows=[]
 for i,c in enumerate(pp):
  direction=unit(pp[min(i+1,len(pp)-1),:3]-pp[max(0,i-1),:3]);g=np.array([1.,0.,0.])if abs(direction[0])<.8 else np.array([0.,0.,1.]);right=unit(g-g.dot(direction)*direction);up=unit(np.cross(right,direction));row=[add(c[:3]+c[3]*(cos(ang)*right+sin(ang)*up))for ang in np.arange(n)*tau/n];rows.append(row)
 for row,row2 in zip(rows,rows[1:]):
  for i,q in enumerate(row):j=(i+1)%n;quad(q,row2[i],row2[j],row[j])
 for row,i in [(rows[0],0),(rows[-1],-1)]:
  c=add(pp[i,:3])
  for h,k in zip(row,np.roll(row,-1)):tri.append([c,h,k]if i==0 else[c,k,h])
for s in [-1,1]:
 rod([(s*249,13,-240,8),(s*247,84,-226,8),(s*241,365,-170,8),(s*232,395,-159,8),(s*222,411,-144,8),(s*215,419,-120,8),(s*215,419,108,8),(s*222,412,135,8),(s*232,393,157,8),(s*241.5,365,168,8),(s*247,80,220,8),(s*248,13,237,8)],7)
 # Four small foot contacts use shared, less costly exact native cylinders below.
for z in parts_base:rod([(-214,419,z,6),(-138,430,z,6),(0,420,z,6),(138,430,z,6),(214,419,z,6)],6)
roles=['ply','frame','rubber','iron'];pref=['[gd_scene load_steps=15 format=3]']
for l in ['Near','Far']:
 for role in roles:pref.append(f'[ext_resource type="ArrayMesh" path="res://Map001/Props/C-CHAIR-005/meshes/SM_Valwen_{role}_{l}.obj" id="{l}{role}"]')
for k in roles:pref.append(f'[ext_resource type="Material" path="res://Map001/Props/C-CHAIR-005/materials/MAT_Valwen_{k}.tres" id="M{k}"]')
pref+=['[sub_resource type="ConcavePolygonShape3D" id="FittedStatic"]','backface_collision = true','data = PackedVector3Array('+','.join(f'{q:.6f}'for f in tri for ix in f for q in verts[ix])+')','[sub_resource type="CylinderShape3D" id="GlideSole"]','radius = 0.00845','height = 0.013','margin = 0.0002','[node name="ValwenWorksChair" type="Node3D"]','[node name="StackNext" type="Marker3D" parent="."]','position = Vector3(0,0.064,-0.044)','[node name="Passive" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','[node name="FittedStatic" type="CollisionShape3D" parent="Passive"]','shape = SubResource("FittedStatic")']
for s in [-1,1]:
 for label,x,z in [('front',.249,-.240),('rear',.248,.237)]:pref += [f'[node name="Glide_{label}_{str(s).replace("-","L")}" type="CollisionShape3D" parent="Passive"]','shape = SubResource("GlideSole")',f'position = Vector3({s*x},0.0065,{z})']
for l in ['Near','Far']:
 for k in roles:pref += [f'[node name="{l}_{k}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{l}{k}")',f'material_override = ExtResource("M{k}")','custom_aabb = AABB(-0.262,0,-0.251,0.524,0.83,0.511)',f'visibility_range_begin = {0. if l=="Near" else 5.}',f'visibility_range_end = {5. if l=="Near" else 36.}']
(a/'PF_ValwenWorksChair.tscn').write_text('\n'.join(pref)+'\n')
st=['[gd_scene load_steps=2 format=3]','[ext_resource type="PackedScene" path="res://Map001/Props/C-CHAIR-005/PF_ValwenWorksChair.tscn" id="V"]','[node name="ValwenFourChairStack" type="Node3D"]']
for i in range(4):st+=['[node name="Chair'+str(i+1)+'" parent="." instance=ExtResource("V")]',f'position = Vector3(0,{i*.064:.6f},{i*-.044:.6f})']
(a/'PF_ValwenFourChairStack.tscn').write_text('\n'.join(st)+'\n')
(R/'production/project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 | Valwen passive breakroom witness"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n')
(R/'proof/collision-construction.json').write_text(json.dumps({'scope':'One fitted passive concave skin plus four shared native cylinder glides for stable small foot contacts. Shell with real open slot, shaped main runners, glides and cross-saddles. Max 36 m/5 m transition is an author setting, not hardware certification.','native_collision_triangles':len(tri),'collision_shell_triangles':skin_faces,'visual_triangles_by_tier':{k:x['triangles']for k,x in json.loads((R/'proof/topology.json').read_text())['levels'].items()},'stack_pitch_m':[0,.064,-.044]},indent=2)+'\n');print('VALWEN COLLISION',len(tri),skin_faces)
