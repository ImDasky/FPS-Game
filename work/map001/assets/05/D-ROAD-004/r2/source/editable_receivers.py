"""Retain original verified R1 shaders and source imagery; replace whole LODs from real R2 engine meshes and use the project's 128mm Merrow protected cast-iron stock. Standalone editable authoring file plus reopened hash proof."""
import bpy,hashlib,sys,argparse,json
from pathlib import Path
ap=argparse.ArgumentParser()
for k in ['original','iron','production','out']:ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert H(a.original)=='40e8588a1bb52ffd665333b6e4250e68af8cff9186e61a1f217b065673676b0f';bpy.ops.wm.open_mainfile(filepath=str(a.original.resolve()));sc=bpy.context.scene;r=json.loads((a.production/'geometry-register.json').read_bytes());mats={k:bpy.data.materials['Map001 '+k]for k in ['Asphalt','AsphaltDetail','RepairAggregate','WeatheredTread']};m=bpy.data.materials.new('Map001 ProtectedIron');mats['ProtectedIron']=m;m.use_nodes=True;ns=m.node_tree.nodes;nk=m.node_tree.links;bs=ns.get('Principled BSDF');bs.inputs['Specular IOR Level'].default_value=.42
expected={}
def tex(n,data):
 f=a.iron/('Merrow_Skin_'+n+'.png');tx=ns.new('ShaderNodeTexImage');im=bpy.data.images.load(str(f.resolve()),check_existing=True);im.colorspace_settings.name='Non-Color' if data else'sRGB';im.pack();tx.image=im;tx.label='Verified native 128mm Merrow '+n;expected[im.name]=H(f);return tx.outputs['Color']
nk.new(tex('BaseColor',False),bs.inputs['Base Color']);sep=ns.new('ShaderNodeSeparateColor');nk.new(tex('AO_Rough_Metal',True),sep.inputs[0]);nk.new(sep.outputs['Green'],bs.inputs['Roughness']);nk.new(sep.outputs['Blue'],bs.inputs['Metallic']);no=ns.new('ShaderNodeNormalMap');nk.new(tex('NormalGL',True),no.inputs['Color']);nk.new(no.outputs[0],bs.inputs['Normal'])
for im in bpy.data.images:
 if im.packed_file and (im.name.startswith('Asphalt033_') or im.name.startswith('metal_plate_')):expected[im.name]=hashlib.sha256(im.packed_file.data).hexdigest()
for ob in list(bpy.data.objects):
 if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
for ob in list(bpy.data.texts):
 if ob.name=='Hollis production source':bpy.data.texts.remove(ob)
roles={}
for tier in ['Near','Far']:
 src=a.production/('Hollis-'+tier+'.glb');assert H(src)==r['tiers'][tier]['sha256'];coll=bpy.data.collections.get('Editable Hollis / '+tier);before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(src.resolve()),import_pack_images=False);mesh=[o for o in bpy.data.objects if o not in before and o.type=='MESH'];assert len(mesh)==len(r['tiers'][tier]['roles'])
 for ob in mesh:
  nm=ob.name.split('.')[0];fam=r['tiers'][tier]['roles'][nm]
  for cl in list(ob.users_collection):cl.objects.unlink(ob)
  coll.objects.link(ob);ob.name=nm+' | '+tier;ob.data.name=nm+' Hollis R2 '+tier;ob.data.materials[0]=mats[fam['material']];assert len(ob.data.uv_layers)==2;ob.data.uv_layers[0].name='Native surface UV';ob.data.uv_layers[1].name='Authored lightmap';ob.data.calc_loop_triangles();roles[ob.name]=len(ob.data.loop_triangles);assert roles[ob.name]==fam['triangles'];ob['Verified_Role']=nm;ob['Native_LOD']=tier;ob['Asset']='D-ROAD-004'
  if tier=='Far':ob.hide_render=True;ob.hide_set(True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
for im in bpy.data.images:
 if im.name not in expected:continue
 logical='//textures/'+im.name;im.filepath_raw=logical
 for pi in im.packed_files:pi.filepath=logical
tx=bpy.data.texts.new('Hollis production source');tx.write('Hollis dual-cover repair bay R2 optical revision. Native R1 actual tread, base carriageway and seams were retained. Formed 27 mm cast receivers with new sloping asphalt fill replace the R1 bright 46 mm zinc shoulder. Grey optical test is not a performance/release result. Existing editable original-source Merrow graphite stock is art-authored rather than claimed photogrammetry; the actual tread and asphalt remain licensed physical scans. All 11 source textures remain packed.\n'+json.dumps({'roles':roles,'source_textures':expected},indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(a.out.resolve()));actual={}
for im in bpy.data.images:
 if im.name in expected:assert im.packed_file and im.filepath_raw.startswith('//textures/');actual[im.name]=hashlib.sha256(im.packed_file.data).hexdigest()
assert actual==expected and len(actual)==11 and len(bpy.data.libraries)==0
n={}
for ob in bpy.data.objects:
 if ob.type=='MESH':ob.data.calc_loop_triangles();n[ob.name]=len(ob.data.loop_triangles);assert len(ob.data.uv_layers)==2 and all(x.material for x in ob.material_slots)
assert n==roles and len(n)==17
j={'asset':'D-ROAD-004 existing R1 -> R2 revision','bytes':a.out.stat().st_size,'sha256':H(a.out),'reopened_meshes':n,'reopened_and_verified_11_images':actual,'linked_blends':0,'original_referenced_native':{k:t['sha256']for k,t in r['tiers'].items()}};a.out.with_suffix('.reopen.json').write_text(json.dumps(j,indent=2)+'\n');print('R2_EDITABLE_VERIFIED',j['bytes'],j['sha256'])
