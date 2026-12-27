"""Alderwick 2m/3m Godot 4.8 native prefab. 15 individual optical forms x explicit authored LODs;
real independent carrier node (mesh + physical proxy), immutable donor paths, narrowed concave collision
behind the true nine-tile inset. Original project uses Y up, metres, +Z room, lower-left wall pivot."""
from pathlib import Path
import hashlib,sys
d=Path(sys.argv[1]);base='res://assets/map001/architecture/A-INT-007/';frame='res://assets/map001/architecture/A-DOOR_FRAME-002/material/'
mats={'plaster':'res://MAT_URB_Plaster_Painted_001.tres','ceramic':'res://MAT_URB_Ceramic_Warm_001.tres','coat':frame+'MAT_Frame_Powder.tres','rubber':frame+'MAT_Frame_Buffer.tres'}
parts={'SteppedBlindPartition':'plaster','DrawnReceiverAndLedge':'coat','FourIsolatedSeats':'rubber','HemmedLiftoutCarrier':'coat',**{'FixedGlazeRow'+str(i):'ceramic' for i in range(1,7)},'NineCarrierTiles':'ceramic','FixedMortar':'ceramic','CarrierMortar':'ceramic','GlazedUpperReturn':'ceramic','CovedFloorShoe':'ceramic'}
moving={'HemmedLiftoutCarrier','NineCarrierTiles','CarrierMortar'}
S=['[gd_scene format=3]']+['[ext_resource type="Material" path="'+p+'" id="'+k+'"]' for k,p in mats.items()]
def wr(n,s):(d/n).write_text(s.strip()+'\n')
def name(p,lod):return 'SM_URB_Alderwick'+p+('_LOD1' if lod=='Far' else '')+'_007.obj'
for lod in ('Near','Far'):
 for p in parts:
  n=name(p,lod);res=base+n;assert (d/n).is_file();S.append('[ext_resource type="Mesh" path="'+res+'" id="'+p+lod+'"]')
  target='res://.godot/imported/'+n+'-'+hashlib.md5(res.encode()).hexdigest()+'.mesh'
  wr(n+'.import','[remap]\nimporter="wavefront_obj"\nimporter_version=1\ntype="Mesh"\npath="'+target+'"\n[deps]\nfiles=["'+target+'"]\nsource_file="'+res+'"\ndest_files=["'+target+'"]\n[params]\ngenerate_tangents=true\ngenerate_lods=false\ngenerate_shadow_mesh=true\ngenerate_lightmap_uv2=true\ngenerate_lightmap_uv2_texel_size=0.2\nscale_mesh=Vector3(1,1,1)\noffset_mesh=Vector3(0,0,0)\nforce_disable_mesh_compression=true')
for role in ('Fixed','Panel'):S.append('[ext_resource type="Shape3D" path="'+base+'COL_URB_Alderwick'+role+'_007.tres" id="collider'+role+'"]')
S.append('[node name="AlderwickTileInspectionWall" type="Node3D"]')
for role in ('Fixed','Panel'):
 S.append('[node name="'+role+'" type="Node3D" parent="."]')
 for lod in ('Near','Far'):
  S.append('[node name="'+lod+'" type="Node3D" parent="'+role+'"]')
  for p,m in parts.items():
   if (p in moving) != (role=='Panel'):continue
   S+=['[node name="'+p+'" type="MeshInstance3D" parent="'+role+'/'+lod+'"]','mesh = ExtResource("'+p+lod+'")','material_override = ExtResource("'+m+'")',('visibility_range_end = 9.0' if lod=='Near' else 'visibility_range_begin = 9.0')]
 S+=['[node name="Contact" type="StaticBody3D" parent="'+role+'"]','collision_layer = 1','collision_mask = 0','[node name="Shape" type="CollisionShape3D" parent="'+role+'/Contact"]','shape = ExtResource("collider'+role+'")']
wr('PF_URB_AlderwickTileInspectionWall_007.tscn','\n'.join(S))
def tri_mesh(n):
 vv=[];ff=[]
 for ln in (d/name(n,'Far')).open():
  if ln.startswith('v '):vv.append(tuple(map(float,ln.split()[1:])))
  elif ln.startswith('f '):ff.append(tuple(vv[int(t.split('/')[0])-1] for t in ln.split()[1:]))
 return ff
def patch(x0,x1,y0,y1,z):
 a=(x0,y0,z);b=(x1,y0,z);c=(x1,y1,z);e=(x0,y1,z);return [[a,b,c],[a,c,e]]
def hull_profile(A):
 # Profile sweep ignores sub-millimetre unit butt joints intentionally: support player hull without tiny catches.
 r=[]
 for (z0,y0),(z1,y1) in zip(A,A[1:]):
  a=(0,y0,z0);b=(2,y0,z0);c=(2,y1,z1);e=(0,y1,z1);r.extend(((a,b,c),(a,c,e)))
 return r
fixed=tri_mesh('SteppedBlindPartition')+tri_mesh('DrawnReceiverAndLedge')
for rec in [(0,2,.02,.4135),(0,2,1.0265,1.218),(0,.5935,.4135,1.0265),(1.2065,2,.4135,1.0265)]:fixed+=patch(*rec,.1484)
fixed+=hull_profile([(.134,1.219),(.151,1.220),(.1578,1.226),(.1582,1.2354),(.1551,1.2424),(.1488,1.2473),(.1392,1.251),(.134,1.251)])
fixed+=hull_profile([(.134,0),(.167,0),(.1641,.00215),(.1561,.00475),(.1498,.0095),(.1476,.0157),(.1475,.01955),(.134,.01955)])
panel=tri_mesh('HemmedLiftoutCarrier')+patch(.607,1.193,.427,1.013,.1484)
for k,v in [('Fixed',fixed),('Panel',panel)]:
 VAL=[('%.7f'%x).rstrip('0').rstrip('.') if x else '0' for a,b,c in v for p in (a,c,b) for x in p]
 wr('COL_URB_Alderwick'+k+'_007.tres','[gd_resource type="ConcavePolygonShape3D" format=3]\n[resource]\nbackface_collision = false\ndata = PackedVector3Array('+','.join(VAL)+')')
print('ALDERWICK NATIVE',len(parts)*2,'mesh files;',len(fixed),'+',len(panel),'bounded collision triangles')
