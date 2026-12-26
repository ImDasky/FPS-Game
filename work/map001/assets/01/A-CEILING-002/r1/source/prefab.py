"""Actual Game-native 4m service soffit + 116mm through-contact. No fixture or unrelated gameplay dependency."""
from pathlib import Path
import json,sys
from math import *
from make_ceiling import FULL,angles,radius_rect
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
def vec(v):return ','.join((f'{q:.7f}'.rstrip('0').rstrip('.') if q else '0') for q in v)
def write(n,s):(out/n).write_text(s.strip()+'\n')
ang=angles(48,[FULL]);rings=[]
# A separate cheap overhead contact; field offsets of ≤4.5mm are not over-modeled into gameplay physics.
# Ring seat and clear opening ARE preserved, including the deeper, larger back clearance for receiving.
for rr,y in [(FULL,0),(.0596,0),(.0580,.0016),(.0580,.0168),(.0592,.018),(.0785,.019),(.0785,.16),(FULL,.16)]:
 rings.append([(2+(radius_rect(t,FULL) if rr==FULL else rr)*cos(t),y,2+(radius_rect(t,FULL) if rr==FULL else rr)*sin(t)) for t in ang])
faces=[]
for A,B in zip(rings,rings[1:]+rings[:1]):
 for i in range(len(A)):
  k=(i+1)%len(A);faces.extend([A[i],B[k],A[k],A[i],B[i],B[k]])
write('COL_URB_ActualOpenServiceCeiling_002.tres','[gd_resource type="ConcavePolygonShape3D" format=3]\n[resource]\nbackface_collision = false\ndata = PackedVector3Array('+','.join(vec(x) for x in faces)+')')
S=['[gd_scene format=3]']
def ext(t,p,k):S.append('[ext_resource type="'+t+'" path="'+p+'" id="'+k+'"]')
ext('Material','res://MAT_URB_Plaster_Painted_001.tres','plaster');ext('Material','res://MAT_URB_Concrete_Cast_001.tres','concrete');ext('Material','res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres','coat');ext('Shape3D','COL_URB_ActualOpenServiceCeiling_002.tres','contact')
parts=[('ServiceCeilingSubstrate','concrete'),('CeilingPerimeterSeat','plaster'),('SteppedDoubleSoffitFields','plaster'),('PiercedCentralServiceCassette','plaster'),('SpunServiceSocketReturn','coat')]
for n,m in parts:
 for tg,sf in [('Near',''),('Far','_LOD1')]:ext('Mesh','SM_URB_'+n+sf+'_002.obj',n+tg)
S+=['[node name="MerrinRoundServiceCeiling002" type="Node3D"]','metadata/asset_id = "A-CEILING-002"','metadata/envelope_m = Vector3(4,0.16,4)','metadata/usage = "Static original 4m ceiling. World +Y plenum; -Y room. One genuine 116mm nominal through-seat at local (2,0,2), not an electric device. No fixture or operational gameplay systems bundled."','[node name="ActualRoundMountDatum" type="Marker3D" parent="."]','position = Vector3(2,0,2)','metadata/clear_diameter_m = 0.116']
for t in ['Near','Far']:
 S+=['[node name="'+t+'" type="Node3D" parent="."]']
 for n,m in parts:S+=['[node name="'+n+'" type="MeshInstance3D" parent="'+t+'"]','mesh = ExtResource("'+n+t+'")','material_override = ExtResource("'+m+'")',('visibility_range_end = ' if t=='Near' else 'visibility_range_begin = ')+'14.0']
S+=['[node name="StaticCeiling" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0','[node name="ActualPerforatedEnvelope" type="CollisionShape3D" parent="StaticCeiling"]','shape = ExtResource("contact")'];write('PF_URB_MerrinRoundServiceCeiling_002.tscn','\n'.join(S));print(json.dumps({'asset':'A-CEILING-002','true_through_contact_triangles':len(faces)//3,'nominal_throat_diameter_m':.116,'datum':[2,0,2],'graphics_not_measured':True},indent=2))
