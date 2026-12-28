"""Create the editable Hollis source using the actual two authored meshes. Pack and independently reopen every referenced licensed sample; no external texture dependency for authoring."""
import argparse,sys,json,hashlib
from pathlib import Path
import bpy
p=argparse.ArgumentParser()
for key in ['production','foundation','stock','zinc','out']:p.add_argument('--'+key,required=True,type=Path)
k=p.parse_args(sys.argv[sys.argv.index('--')+1:]);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
mats={};pins={};shadeprefs={}
r=json.loads((k.production/'geometry-register.json').read_text())
for name in ['Asphalt','AsphaltDetail','RepairAggregate','WeatheredTread','FoldedRim']:
 m=bpy.data.materials.new('Map001 '+name);m.use_nodes=True;ns=m.node_tree.nodes;nk=m.node_tree.links;bs=ns.get('Principled BSDF');mats[name]=m
 def image(path,kind,world=False):
  mat=bpy.data.images.load(str(path.resolve()),check_existing=True);mat.colorspace_settings.name='sRGB' if kind=='RGB'else'Non-Color'
  if not mat.packed_file:mat.pack()
  pins[mat.name]=hashlib.sha256(path.read_bytes()).hexdigest();node=ns.new('ShaderNodeTexImage');node.image=mat;node.label='Source '+path.stem
  if world:
   pt=ns.get('Geometry')or ns.new('ShaderNodeNewGeometry');mul=ns.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(.4,-.4,.4);nk.new(pt.outputs['Position'],mul.inputs[0]);nk.new(mul.outputs[0],node.inputs[0]);node.projection='BOX';node.projection_blend=.15
  return node.outputs['Color']
 def normal(source,scale):
  n=ns.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=scale;nk.new(source,n.inputs['Color']);nk.new(n.outputs['Normal'],bs.inputs['Normal'])
 if name in ['Asphalt','AsphaltDetail','RepairAggregate']:
  wx=name!='RepairAggregate';stem='Asphalt033_2K-PNG_';get=lambda n,t:image(k.foundation/'textures'/(stem+n+'.png'),t,wx)
  c=get('Color','RGB');n=get('NormalGL','DATA');ro=get('Roughness','DATA');ao=get('AmbientOcclusion','DATA')
  if not wx:
   ab=ns.new('ShaderNodeMixRGB');ab.blend_type='MULTIPLY';ab.inputs[0].default_value=1.;ab.inputs[2].default_value=(.80,.78,.75,1.);nk.new(c,ab.inputs[1]);c=ab.outputs[0]
  nk.new(c,bs.inputs['Base Color']);nk.new(ro,bs.inputs['Roughness']);normal(n,.55 if not wx else .75);bs.inputs['Metallic'].default_value=0
 elif name=='WeatheredTread':
  get=lambda n,t:image(k.stock/('metal_plate_'+n+'_1k.png'),t);c=get('diff','RGB');arm=get('arm','DATA');n=get('nor_gl','DATA');h=get('disp','DATA');nk.new(c,bs.inputs['Base Color'])
  se=ns.new('ShaderNodeSeparateColor');nk.new(arm,se.inputs[0]);nk.new(se.outputs['Green'],bs.inputs['Roughness']);nk.new(se.outputs['Blue'],bs.inputs['Metallic']);normal(n,.28)
 else:
  pre='TEX_URB_Zinc_Weathered_001_';get=lambda n,t:image(k.zinc/(pre+n+'.png'),t);c=get('BaseColor','RGB');normal(get('NormalGL','DATA'),.68);ao=get('AO','DATA');ro=get('Roughness','DATA');me=get('Metallic','DATA');nk.new(c,bs.inputs['Base Color']);nk.new(me,bs.inputs['Metallic']);nk.new(ro,bs.inputs['Roughness'])
role={}
for tier in ['Near','Far']:
 src=k.production/('Hollis-'+tier+'.glb');assert hashlib.sha256(src.read_bytes()).hexdigest()==r['tiers'][tier]['sha256'];coll=bpy.data.collections.new('Editable Hollis / '+tier);sc.collection.children.link(coll);before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(src.resolve()),import_pack_images=False);meshes=[o for o in bpy.data.objects if o not in before and o.type=='MESH'];assert len(meshes)==len(r['tiers'][tier]['roles'])
 for ob in meshes:
  nm=ob.name.split('.')[0];info=r['tiers'][tier]['roles'][nm]
  for cl in list(ob.users_collection):cl.objects.unlink(ob)
  coll.objects.link(ob);ob.name=nm+' | '+tier;ob.data.name=nm+' game mesh '+tier;ob.data.materials[0]=mats[info['material']];assert len(ob.data.uv_layers)==2;ob.data.uv_layers[0].name='Native surface UV';ob.data.uv_layers[1].name='Authored lightmap';ob.data.calc_loop_triangles();assert len(ob.data.loop_triangles)==info['triangles'];ob['Verified_Role']=nm;ob['Native_LOD']=tier;ob['Asset']='D-ROAD-004'
  if tier=='Far':ob.hide_render=True;ob.hide_set(True)
  role[ob.name]=len(ob.data.loop_triangles)
for im in bpy.data.images:
 if im.name not in pins:continue
 logical='//textures/'+im.name;im.filepath_raw=logical
 for pi in im.packed_files:pi.filepath=logical
tx=bpy.data.texts.new('Hollis production source');tx.write('Original D-ROAD-004, Hollis dual utility cover road repair bay. Metric; +Y up / -Z forward in Godot, one 4m carriageway bay. Actual artist-made port geometries and both native game meshes are editable. Shared originally licensed samples are included, plate raised pattern comes from the same aligned Metal Plate public CC0 sheet (Poly Haven / Rob Tuytel); intentionally no real utility or structural engineering purpose. Performance, visual acceptance and playable map signoff are separate. Far is hidden for authoring; both tiers remain actual meshes. Native geometry source is reproducible using form_hollis.py.\n'+json.dumps({'mesh_triangles':role,'packed_originals':pins},indent=2))
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
bpy.ops.wm.save_as_mainfile(filepath=str(k.out.resolve()),compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(k.out.resolve()));g={};imout={}
for ob in bpy.data.objects:
 if ob.type!='MESH':continue
 ob.data.calc_loop_triangles();g[ob.name]=len(ob.data.loop_triangles);assert len(ob.data.uv_layers)==2 and all(s.material is not None for s in ob.material_slots)
for im in bpy.data.images:
 if im.name in pins:
  assert im.packed_file and im.filepath_raw.startswith('//textures/') and all(pi.filepath.startswith('//textures/')for pi in im.packed_files)
  imout[im.name]=hashlib.sha256(im.packed_file.data).hexdigest()
assert g==role and imout==pins and len(imout)==13 and len(bpy.data.libraries)==0
meta={'asset':'D-ROAD-004','bytes':k.out.stat().st_size,'sha256':hashlib.sha256(k.out.read_bytes()).hexdigest(),'reopened_native_mesh_triangles':g,'reopened_and_hash_verified_packed_images':imout,'external_image_dependencies_for_editable_source':0,'linked_blends':0};k.out.with_suffix('.reopen.json').write_text(json.dumps(meta,indent=2)+'\n');print('HOLLIS_TRUE_EDITABLE_SOURCE',meta['bytes'],meta['sha256'],len(g),len(imout),flush=True)
