"""Create and reopen real Fenwick editable geometry from the actual two game meshes and pack the same four original licensed images plus original 16-bit authoring height."""
from pathlib import Path
import bpy,argparse,sys,json,hashlib
from mathutils import Matrix
p=argparse.ArgumentParser()
for k in ['production','shared','height','out']:p.add_argument('--'+k,required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0;sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.;reg=json.loads((a.production/'physical-geometry-register.json').read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest();m=bpy.data.materials.new('Fenwick concrete | retained Concrete040 1.4m projection');m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF'];ng=nt.nodes.new('ShaderNodeNewGeometry');scal=nt.nodes.new('ShaderNodeVectorMath');scal.operation='SCALE';scal.inputs['Scale'].default_value=1/1.4;nt.links.new(ng.outputs['Position'],scal.inputs[0]);expected={};stock={}
for suffix in ['BaseColor','NormalGL','Roughness','AO']:
 file=a.shared/('TEX_URB_Concrete_Cast_001_'+suffix+'.png');im=bpy.data.images.load(str(file.resolve()),check_existing=True);im.colorspace_settings.name='sRGB'if suffix=='BaseColor'else'Non-Color';im.pack();im.name='Concrete040 '+suffix;expected[im.name]=sha(file.read_bytes());im.filepath_raw='//../../textures/'+file.name
 for packed in im.packed_files:packed.filepath=im.filepath_raw
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;tex.projection='BOX';tex.projection_blend=.20;tex.extension='REPEAT';nt.links.new(scal.outputs['Vector'],tex.inputs['Vector']);stock[suffix]=tex
mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs['Fac'].default_value=.18;nt.links.new(stock['BaseColor'].outputs['Color'],mix.inputs[1]);nt.links.new(stock['AO'].outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs['Color'],bs.inputs['Base Color']);nt.links.new(stock['Roughness'].outputs['Color'],bs.inputs['Roughness']);n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.65;nt.links.new(stock['NormalGL'].outputs['Color'],n.inputs['Color']);nt.links.new(n.outputs['Normal'],bs.inputs['Normal']);height=bpy.data.images.load(str(a.height.resolve()),check_existing=False);height.name='Original Concrete040 16-bit registered height (authoring)';height.colorspace_settings.name='Non-Color';height.pack();height.use_fake_user=True;expected[height.name]=sha(a.height.read_bytes());height.filepath_raw='//../source-stock/original-concrete-height.png'
for packed in height.packed_files:packed.filepath=height.filepath_raw
counts={}
for t in ['Near','Far']:
 f=a.production/('FenwickCourt-'+t+'.glb');assert sha(f.read_bytes())==reg['tiers'][t]['sha256'];before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(f.resolve()),import_pack_images=False);new=[o for o in bpy.data.objects if o not in before];msh=next(o for o in new if o.type=='MESH');assert len([o for o in new if o.type=='MESH'])==1;world=msh.matrix_world.copy();msh.parent=None;msh.matrix_world=world
 for o in new:
  if o!=msh:bpy.data.objects.remove(o,do_unlink=True)
 msh.name='Fenwick cast street partition | '+t;msh.data.name='Editable original complete manifold body '+t;msh.data.materials.clear();msh.data.materials.append(m);msh.data.calc_loop_triangles();counts[t]=len(msh.data.loop_triangles);assert counts[t]==reg['tiers'][t]['total_triangles']and len(msh.data.uv_layers)==2;msh['Native_LOD']=t;msh['Map001_ID']='D-CONCRETE_BARRIER-001';msh.hide_render=t=='Far';msh.hide_set(t=='Far')
for im in list(bpy.data.images):
 if im.name not in expected:bpy.data.images.remove(im)
bpy.ops.outliner.orphans_purge(do_recursive=True);t=bpy.data.texts.new('Fenwick Court authorship');t.write('Original decorative low urban cast partition for a fictional playable district. Independently modeled swept cast form with divided bearing feet, under-span, two physically recessed form marks and true shared height-authored grain. No real protective specification. Material acquisition and contact validation are separate. Both geometry LODs and all original image data are packed here.');bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(a.out.resolve()));rr={i.name:sha(i.packed_file.data)for i in bpy.data.images if i.packed_file};assert rr==expected and len(bpy.data.libraries)==0
r={};bounds={}
for o in bpy.data.objects:
 if o.type=='MESH':o.data.calc_loop_triangles();r[o['Native_LOD']]=len(o.data.loop_triangles);bounds[o['Native_LOD']]=list(o.dimensions);assert o.data.materials[0].use_nodes and len(o.data.uv_layers)==2
assert r==counts
j={'id':'D-CONCRETE_BARRIER-001 original Fenwick','whole_editable_bytes':a.out.stat().st_size,'whole_editable_sha256':sha(a.out.read_bytes()),'real_reopened_triangle_counts':r,'actual_dimensions_blender_xyz':bounds,'five_original_packed_body_sha256':rr,'external_linked_libraries':len(bpy.data.libraries)};a.out.with_suffix('.reopen.json').write_text(json.dumps(j,indent=2)+'\n');print('FENWICK_REOPENED',j['whole_editable_bytes'],j['whole_editable_sha256'],counts,flush=True)
