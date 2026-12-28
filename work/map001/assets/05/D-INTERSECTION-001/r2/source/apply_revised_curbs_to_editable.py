"""Take the exact original, packed full scene. Exchange just four editable resources with their independently generated original R2 game geometry, leaving scene placement, materials, other native geometry and both levels intact."""
import bpy,sys,argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser()
for k in ['base','revised','out']:p.add_argument('--'+k,required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);dig=lambda x:hashlib.sha256(x).hexdigest()
assert dig(a.base.read_bytes())=='fa1a3568b7ffebd4d60d2ca00ace9abbcd99dd2a3c51f16812fa470c3e74bded'
bpy.ops.wm.open_mainfile(filepath=str(a.base.resolve()));originals={o.name:tuple(tuple(r) for r in o.matrix_world)for o in bpy.data.objects if o.type=='MESH'};stock={i.name:dig(i.packed_file.data)for i in bpy.data.images if i.packed_file};assert len(originals)==74 and len(stock)==12;changes={}
for tier in ['Near','Far']:
 before=set(bpy.data.objects);blendMesh=bpy.data.meshes;origin_names=set(m.name for m in blendMesh);raw=a.revised/('CalverYard-'+tier+'.glb');bpy.ops.import_scene.gltf(filepath=str(raw.resolve()),import_pack_images=False);added=[o for o in bpy.data.objects if o not in before]
 for role in ['SouthCurbBody','SouthCurbJoint']:
  old=bpy.data.objects['Core '+role+' | '+tier];fresh=next(o for o in added if o.type=='MESH'and o.name.split('.')[0]==role);oldmesh=old.data;revised=fresh.data;revised.materials.clear();revised.materials.append(oldmesh.materials[0]);revised.name='Calver R2 '+role+' '+tier;original_count=len(oldmesh.polygons);assert len(revised.polygons)==original_count;old.data=revised;changes[old.name]=original_count
 for o in added:bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0
bpy.data.texts.new('Calver R2 source change').write('Real radial shoulders and recessed mortar in two front-facing end joints on the south return only; use original complete, packed materials/UVs. Same four curb units; the central joint and whole second arc are negative controls. Do not count this as a distinct new asset.')
bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(a.out.resolve()));post={o.name:tuple(tuple(r)for r in o.matrix_world)for o in bpy.data.objects if o.type=='MESH'};assert originals==post and not len(bpy.data.libraries)
after={i.name:dig(i.packed_file.data)for i in bpy.data.images if i.packed_file};assert stock==after
j={'asset':'D-INTERSECTION-001 R2, complete reopened native editable assembly','original_base_sha256':dig(a.base.read_bytes()),'sha256':dig(a.out.read_bytes()),'bytes':a.out.stat().st_size,'same_real_placements':len(post),'only_replaced_mesh_resources':changes,'every_original_packed_map_unchanged':after,'external_linked_libraries':len(bpy.data.libraries)};a.out.with_suffix('.reopen.json').write_text(json.dumps(j,indent=2)+'\n');print('CALVER_R2_VERIFIED',j['sha256'],j['bytes'],len(post),len(after))
