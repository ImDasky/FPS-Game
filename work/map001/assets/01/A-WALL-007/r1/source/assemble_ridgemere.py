"""Build complete original fixed Ridgemere wall. Grid placement (4,3,.25)m, +Z street-facing / Y up.
Seven independent material/geometry roles. Correctly bounded structural, rail and glass collision groups,
with four removable native pane shapes separate from masonry; no invented networked destruction support."""
from pathlib import Path
import hashlib,sys,math,json
w=Path(sys.argv[1]);n=w/'native';f=w/'fixtures';p='res://assets/map001/architecture/A-WALL-007/';shared='res://assets/map001/architecture/A-DOOR_FRAME-002/material/'
roles={'PiercedRenderedShell':'paint','TwinWeatherSills':'cast','OffsetWeatherHeads':'paint','TwinRebatedLiners':'powder','SetbackSashLeaves':'powder','FourRebatedWeathergaskets':'seal','FourRealPaneLights':'glas'}
# Use the exact earlier project glass; keep source asset self-contained as a relative binding to native original shader.
materials={'paint':'res://MAT_URB_Plaster_Painted_001.tres','cast':'res://MAT_URB_Concrete_Cast_001.tres','powder':shared+'MAT_Frame_Powder.tres','seal':shared+'MAT_Frame_Buffer.tres','glas':'res://assets/map001/architecture/A-WALL-006/MAT_URB_SeatedCommercialGlass_006.tres'}
lines=['[gd_scene format=3]'];formatted=lambda t:','.join(('%.7f'%v).rstrip('0').rstrip('.') if v else '0' for v in t)
for k,url in materials.items():lines.append(f'[ext_resource type="Material" path="{url}" id="{k}"]')
for l in ['Near','Far']:
 for role in roles:
  nm='SM_URB_Ridgemere'+role+('_LOD1' if l=='Far' else '')+'_007.obj';assert (n/nm).exists();url=p+nm
  lines.append(f'[ext_resource type="Mesh" path="{url}" id="{l}{role}"]');dst='res://.godot/imported/'+nm+'-'+hashlib.md5(url.encode(),usedforsecurity=False).hexdigest()+'.mesh'
  # Minimum size for dense selected silhouettes in native 4.8 geometries. Every actual face is tested in-engine,
  # not inferred from this importer setting.
  (n/(nm+'.import')).write_text(f'[remap]\nimporter="wavefront_obj"\nimporter_version=1\ntype="Mesh"\npath="{dst}"\n[deps]\nsource_file="{url}"\ndest_files=["{dst}"]\n[params]\ngenerate_tangents=true\ngenerate_lods=false\ngenerate_shadow_mesh=true\ngenerate_lightmap_uv2=true\ngenerate_lightmap_uv2_texel_size={0.009 if l=="Near" else 0.014}\nscale_mesh=Vector3(1,1,1)\noffset_mesh=Vector3(0,0,0)\nforce_disable_mesh_compression=true\n')
solids=[]
def box(parent,tag,lo,hi):
 size=[b-a for a,b in zip(lo,hi)];assert min(size)>0;mid=[(a+b)/2 for a,b in zip(lo,hi)]
 lines.extend([f'[sub_resource type="BoxShape3D" id="{tag}"]','size = Vector3('+formatted(size)+')']);solids.append((parent,tag,mid))
# True structural player envelope in three glass-free apertures across a monolithic 4m wall.
box('Masonry','Base',(0,0,0),(4,.914,.25));box('Masonry','Head',(0,2.45,0),(4,3,.25))
for k,(x0,x1) in enumerate([(0,1.02),(1.78,2.13),(2.89,4)]):box('Masonry','Pier'+str(k),(x0,.914,0),(x1,2.45,.25))
ws=json.loads((w/'checks/original-twin-sashes.json').read_text())['Near']['windows']
for i,g in enumerate(ws):
 stem='West' if i==0 else 'East';a,b=g['street_hole_x']
 # Separate static glazed units. Both plane and join projections match the measured real exterior geometry.
 for j,d in enumerate(g['sashes']):
  a0,b0,lo,hi=d['outer_xy'];t=d['sash_front_z'];offset=.045
  for suffix,small,big in [('Left',(a0,lo,t-.024),(a0+offset,hi,t)),('Right',(b0-offset,lo,t-.024),(b0,hi,t)),('Sill',(a0+offset,lo,t-.024),(b0-offset,lo+offset,t)),('Head',(a0+offset,hi-offset,t-.024),(b0-offset,hi,t))]:
   box('SashHardware',stem+str(j)+suffix,small,big)
  x0,x1,y0,y1=d['glass_xy'];z=d['glass_front_z'];box('Glazing',stem+str(j)+'Glass',(x0,y0,z-d['glass_thickness_m']),(x1,y1,z))
 a0,b0,lo,hi=g['liner_outer_xy'];of=.043
 for fn,small,big in [('BackLeft',(a0,lo,.104),(a0+of,hi,.149)),('BackRight',(b0-of,lo,.104),(b0,hi,.149)),('BackSill',(a0+of,lo,.104),(b0-of,lo+of,.149)),('BackHead',(a0+of,hi-of,.104),(b0-of,hi,.149))]:box('SashHardware',stem+fn,small,big)
 lo=a-(.065 if i==0 else .071);hi=b+(.073 if i==0 else .067)
 box('Masonry',stem+'CastSeat',(lo,.878,.152),(hi,.927,.329))
lines.extend(['[node name="RidgemereTwoSashWall" type="Node3D"]','metadata/asset_id = "A-WALL-007"','metadata/usage = "Static two-sash residential facade; four independent pane proxies. No break replication or opening animation is implied."'])
for l in ['Near','Far']:
 lines.append(f'[node name="{l}" type="Node3D" parent="."]')
 for role,mat in roles.items():
  lines.extend([f'[node name="{role}" type="MeshInstance3D" parent="{l}"]',f'mesh = ExtResource("{l}{role}")',f'material_override = ExtResource("{mat}")','visibility_range_'+('end' if l=='Near' else 'begin')+' = 12.0'])
for group in ['Masonry','SashHardware','Glazing']:
 lines.extend([f'[node name="{group}" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0'])
 for parent,nm,pos in solids:
  if parent==group:lines.extend([f'[node name="{nm}" type="CollisionShape3D" parent="{group}"]','position = Vector3('+formatted(pos)+')',f'shape = SubResource("{nm}")'])
(n/'PF_URB_RidgemereTwinSashResidence_007.tscn').write_text('\n'.join(lines)+'\n')
(f/'project.fixture').write_text('config_version=5\n[application]\nconfig/name="Detached Ridgemere receiving fixture"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[physics]\n3d/physics_engine="GodotPhysics3D"\n[threading]\nworker_pool/max_threads=3\n')
(w/'checks/native-design.json').write_text(json.dumps({'roles':roles,'shared_originals':materials,'source_geometry_files':2*len(roles),'engine_group_shapes':{group:sum(p==group for p,nm,pos in solids) for group in ['Masonry','SashHardware','Glazing']},'all_static_bodies_gameplay_layer':1,'no_destruction_claim':True,'lod_metres':12.0},indent=2)+'\n')
