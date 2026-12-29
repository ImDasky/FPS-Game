"""Generate the engine prefab and a simplified, bounded continuous collision surface with the same registered dish. Run after make_wickmarsh; Python/scipy, Godot metre scale."""
from pathlib import Path
import numpy as np,sys,json
from scipy.interpolate import PchipInterpolator
o=Path(sys.argv[1]);reg=json.loads((o/'physical-source-register.json').read_text());ps=np.array(reg['channel_samples_m']);interp=PchipInterpolator(ps[:,0],ps[:,1])
def sm(v):v=max(0,min(1,v));return v*v*(3-2*v)
def h(x,t):return float(interp(x))*sm(min(t,4-t)/.52) if x<.6 else 0.
xs=np.r_[ps[:,0],1,4,8];ts=np.unique(np.r_[np.linspace(0,4,25),0,.065,.13,.195,.26,.325,.39,.455,.52,3.48,3.545,3.61,3.675,3.74,3.805,3.87,3.935,4]);tri=[]
for t0,t1 in zip(ts,ts[1:]):
 for x0,x1 in zip(xs,xs[1:]):
  a,b,c,d=( (float(x),h(x,t),-float(t))for x,t in [(x0,t0),(x1,t0),(x1,t1),(x0,t1)] )
  tri.extend((a,c,b,a,d,c)) # Clockwise from above for Godot concave polygon front.
def pack(q):return ', '.join('%.7g'%x if abs(x)>1e-10 else '0' for a in q for x in a)
s='''[gd_scene load_steps=5 format=3]

[ext_resource type="PackedScene" path="res://wickmarsh/Wickmarsh-Near.glb" id="N"]
[ext_resource type="PackedScene" path="res://wickmarsh/Wickmarsh-Far.glb" id="F"]
[ext_resource type="Script" path="res://wickmarsh/Wickmarsh.gd" id="S"]

[sub_resource type="ConcavePolygonShape3D" id="Grade"]
data = PackedVector3Array('''+pack(tri)+''')

[node name="WickmarshStreetGutter" type="Node3D"]
script = ExtResource("S")

[node name="Near" parent="." instance=ExtResource("N")]

[node name="Far" parent="." instance=ExtResource("F")]

[node name="Grade" type="StaticBody3D" parent="."]
collision_layer = 1
collision_mask = 0

[node name="ChannelAndRoad" type="CollisionShape3D" parent="Grade"]
shape = SubResource("Grade")

[node name="EntrySnap" type="Marker3D" parent="."]
position = Vector3(4, 0, 0)

[node name="ExitSnap" type="Marker3D" parent="."]
position = Vector3(4, 0, -4)
'''
(o/'PF_URB_Wickmarsh_Street_Gutter.tscn').write_text(s)
(o/'PF_Map001_Wickmarsh_Connected_Street.tscn').write_text('''[gd_scene load_steps=3 format=3]

[ext_resource type="PackedScene" path="res://wickmarsh/PF_URB_Wickmarsh_Street_Gutter.tscn" id="W"]
[ext_resource type="PackedScene" path="res://D-ROAD-001.tscn" id="D"]

[node name="WickmarshRealPortTest" type="Node3D"]

[node name="NorthStock" parent="." instance=ExtResource("D")]
position = Vector3(0, 0, 4)

[node name="Gutter" parent="." instance=ExtResource("W")]

[node name="SouthStock" parent="." instance=ExtResource("D")]
position = Vector3(0, 0, -4)
''')
for name,stem in [('CastFace','TEX_URB_Concrete_Cast_001_'),('DarkBed','Asphalt033_2K-PNG_')]:
 suff=['BaseColor','NormalGL','Roughness','AO']if name=='CastFace'else ['Color','NormalGL','Roughness','AmbientOcclusion']
 s='[gd_resource type="StandardMaterial3D" load_steps=5 format=3]\n\n'+''.join(f'[ext_resource type="Texture2D" path="res://textures/{stem}{q}.png" id="{i+1}"]\n'for i,q in enumerate(suff))+ '''
[resource]
albedo_texture = ExtResource("1")
metallic = 0.0
roughness = 1.0
roughness_texture = ExtResource("3")
roughness_texture_channel = 0
normal_enabled = true
normal_scale = 0.72
normal_texture = ExtResource("2")
ao_enabled = true
ao_texture = ExtResource("4")
ao_texture_channel = 0
texture_repeat = true
'''
 if name=='DarkBed':s+='albedo_color = Color(0.71, 0.69, 0.65, 1)\n'
 (o/('MAT_URB_Wickmarsh'+name+'.tres')).write_text(s)
(o/'physics-registration.json').write_text(json.dumps({'source':'registered geometry profile sampled independently at collision stations, no physics per stone seam','xs':xs.tolist(),'ts':ts.tolist(),'samples':[[x,t,h(x,t)]for x in xs for t in ts],'triangles':len(tri)//3},indent=2)+'\n')
