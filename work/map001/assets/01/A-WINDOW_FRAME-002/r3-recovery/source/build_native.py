"""Build the Souter R3 native optical prefab and deliberately bounded static player proxy; metrical opening remains truly open.
The 0.3m receiving fixture is an authored four-part true hole through a separate test bay, NOT an additional baseline module."""
from pathlib import Path
import hashlib,math,sys
n,f=map(Path,sys.argv[1:3]);f.mkdir(parents=True,exist_ok=True);base='res://assets/map001/architecture/A-WINDOW_FRAME-002/';shared='res://assets/map001/architecture/A-DOOR_FRAME-002/material/'
mat={'cast':'res://MAT_URB_Concrete_Cast_001.tres','coat':shared+'MAT_Frame_Powder.tres','seal':shared+'MAT_Frame_Buffer.tres'};parts={'SplayedPrecast':'cast','HollowJamb':'coat','CopedOpenTransom':'coat','TwinGlazingSeals':'seal'}
def wr(root,path,s):(root/path).write_text(s.strip()+'\n')
def fm(x):return ('%.7f'%x).rstrip('0').rstrip('.') if x else '0'
def v(x):return 'Vector3('+','.join(map(fm,x))+')'
def ring(x,b,t,z,rad):
 R=[]
 for cx,cy,ang in [(1.6-x-rad,b+rad,-math.pi/2),(1.6-x-rad,.8-t-rad,0),(x+rad,.8-t-rad,math.pi/2),(x+rad,b+rad,math.pi)]:
  for i in range(3):
   a=ang+math.pi*.25*i;xx=cx+rad*math.cos(a);yy=cy+rad*math.sin(a)
   def ease(q):q=max(0,min(1,q));return q*q*(3-2*q)
   R.append((xx,yy,z+.028*ease((.143-yy)/.100)*ease((z-.123)/.170)))
 return R
pro=[(.003,.003,.003,0,.008),(0,0,0,.294,.008),(-.007,-.008,-.006,.309,.009),(-.005,-.006,-.004,.320,.01),(.032,.031,.035,.321,.014),(.040,.038,.042,.312,.017),(.092,.063,.077,.207,.018),(.131,.087,.110,.129,.012),(.137,.090,.115,.122,.010),(.144,.096,.120,.120,.009),(.144,.096,.120,.010,.009),(.139,.091,.115,0,.009)]
rs=[ring(*p) for p in pro];tri=[]
for a,b in zip(rs,rs[1:]+rs[:1]):
 for i in range(len(a)):
  j=(i+1)%len(a);tri.extend(((a[i],b[j],a[j]),(a[i],b[i],b[j]))) # Native collision winding
wr(n,'COL_URB_SouterActualSplay_002.tres','[gd_resource type="ConcavePolygonShape3D" format=3]\n[resource]\nbackface_collision = false\ndata = PackedVector3Array('+','.join(fm(a) for face in tri for p in face for a in p)+')')
S=['[gd_scene format=3]']+['[ext_resource type="Material" path="'+p+'" id="'+k+'"]' for k,p in mat.items()]
for l in ('Near','Far'):
 for p in parts:
  nm='SM_URB_Souter'+p+('_LOD1' if l=='Far' else '')+'_002.obj';assert (n/nm).is_file();url=base+nm;tar='res://.godot/imported/'+nm+'-'+hashlib.md5(url.encode()).hexdigest()+'.mesh';S.append('[ext_resource type="Mesh" path="'+url+'" id="'+l+p+'"]')
  wr(n,nm+'.import','[remap]\nimporter="wavefront_obj"\nimporter_version=1\ntype="Mesh"\npath="'+tar+'"\n[deps]\nfiles=["'+tar+'"]\nsource_file="'+url+'"\ndest_files=["'+tar+'"]\n[params]\ngenerate_tangents=true\ngenerate_lods=false\ngenerate_shadow_mesh=true\ngenerate_lightmap_uv2=true\ngenerate_lightmap_uv2_texel_size=0.2\nscale_mesh=Vector3(1,1,1)\noffset_mesh=Vector3(0,0,0)\nforce_disable_mesh_compression=true')
S.append('[ext_resource type="Shape3D" path="'+base+'COL_URB_SouterActualSplay_002.tres" id="precast_contact"]')
bars=[('Left',(.1570,.388,.096),(.036,.588,.066)),('Right',(1.443,.388,.096),(.036,.588,.066)),('Sill',(.8,.108,.096),(1.29,.034,.066)),('Head',(.8,.668,.096),(1.29,.032,.066)),('Transom',(.8,.405,.103),(1.255,.022,.050))]
for i,(nm,p,sz) in enumerate(bars):S+=['[sub_resource type="BoxShape3D" id="bar'+str(i)+'"]','size = '+v(sz)]
S+=['[node name="SouterSplayedHopperFrame" type="Node3D"]']
for l in ('Near','Far'):
 S.append('[node name="'+l+'" type="Node3D" parent="."]')
 for p,matrole in parts.items():S+=['[node name="'+p+'" type="MeshInstance3D" parent="'+l+'"]','mesh = ExtResource("'+l+p+'")','material_override = ExtResource("'+matrole+'")',('visibility_range_end = 10.0' if l=='Near' else 'visibility_range_begin = 10.0')]
S+=['[node name="FrameContact" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0','[node name="SplayedBody" type="CollisionShape3D" parent="FrameContact"]','shape = ExtResource("precast_contact")']
for i,(nm,p,sz) in enumerate(bars):S+=['[node name="'+nm+'" type="CollisionShape3D" parent="FrameContact"]','shape = SubResource("bar'+str(i)+'")','position = '+v(p)]
wr(n,'PF_URB_Splayed_Hopper_Window_002.tscn','\n'.join(S))
# Separate optical/physics receiving setting. 2m x 3m wall centered around a clear 1.6 x .8 insert; two real open lights.
S=['[gd_scene format=3]','[ext_resource type="PackedScene" path="'+base+'PF_URB_Splayed_Hopper_Window_002.tscn" id="window"]','[ext_resource type="Material" path="res://MAT_URB_Plaster_Painted_001.tres" id="plaster"]']
sur=[('Left',(-.10,.85,.15),(.2,3,.3)),('Right',(1.7,.85,.15),(.2,3,.3)),('Base',(.8,-.325,.15),(1.6,.65,.3)),('Head',(.8,1.575,.15),(1.6,1.55,.3))]
for i,(lab,p,sz) in enumerate(sur):S+=['[sub_resource type="BoxMesh" id="mesh'+str(i)+'"]','size = '+v(sz),'[sub_resource type="BoxShape3D" id="proxy'+str(i)+'"]','size = '+v(sz)]
S+=['[node name="OriginalTwoMetreInspectionBay" type="Node3D"]','[node name="Frame" parent="." instance=ExtResource("window")]','[node name="Socket" type="StaticBody3D" parent="."]','collision_layer = 2','collision_mask = 0']
for i,(lab,p,sz) in enumerate(sur):S+=['[node name="'+lab+'" type="MeshInstance3D" parent="Socket"]','mesh = SubResource("mesh'+str(i)+'")','material_override = ExtResource("plaster")','position = '+v(p),'[node name="'+lab+'Shape" type="CollisionShape3D" parent="Socket"]','shape = SubResource("proxy'+str(i)+'")','position = '+v(p)]
wr(f,'PF_Souter_In_Open_2m_Socket_002.tscn','\n'.join(S));print('SOUTER native 8 native mesh imports; cast proxy %d triangles + five bounded bars; separate receiving scene'%len(tri))
