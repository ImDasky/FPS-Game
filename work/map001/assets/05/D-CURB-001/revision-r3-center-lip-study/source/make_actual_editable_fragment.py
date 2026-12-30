"""Editable isolated actual corrected center component only; full existing source retained by original pin and exact byte deltas."""
from pathlib import Path
import sys,json,bpy,hashlib,os,numpy as np
r,s,g=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();j=json.loads((r/'source/actual-central-editable-component.json').read_text());dep=json.loads((g/'source/shared-dependency-register.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
def bl(x):
 p=np.asarray(x,dtype=float);v=p[:,[0,2,1]].copy();v[:,1]*=-1;return v
v=bl(j['central_corrected_positions']);n=bl(j['actual_final_normals']);uv=np.asarray(j['actual_uv0'],dtype=float);uv[:,1]=1-uv[:,1];f=j['actual_triangles'];me=bpy.data.meshes.new('Exact native R3 isolated center mortar component');me.from_pydata(v.tolist(),[],f);me.update();o=bpy.data.objects.new('R3 exact corrected central mortar',me);sc.collection.objects.link(o)
L=me.uv_layers.new(name='Exact original UV0');ix=[a.vertex_index for a in me.loops]
for i,k in enumerate(ix):L.data[i].uv=uv[k]
me.normals_split_custom_set([tuple(x)for x in n[ix]])
for p in me.polygons:p.use_smooth=True
# Existing shared authentic Concrete040 referenced by relative exact donor paths, no copied donor in custody.
m=bpy.data.materials.new('Existing original concrete joint material (local editable approximation)');m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF'];textures={}
troot=r/'source/textures';troot.mkdir(exist_ok=True,parents=True)
for k in ['BaseColor','NormalGL','Roughness','AO']:
 pn='TEX_URB_Concrete_Cast_001_'+k+'.png';a=s/'textures'/pn;pp=dep['actual_existing_stock_PBR_photographic_texture_pins'][pn];assert h(a)==pp['sha256'];b=troot/pn
 if not b.exists():os.link(a,b)
 assert h(b)==pp['sha256'];im=bpy.data.images.load(str(b));im.filepath_raw='//textures/'+pn;im.colorspace_settings.name='sRGB'if k=='BaseColor'else'Non-Color';tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;tx.projection='BOX';tx.projection_blend=.15
 geo=nt.nodes.get('Geometry')or nt.nodes.new('ShaderNodeNewGeometry');mu=nt.nodes.new('ShaderNodeVectorMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=(1/1.4,)*3;nt.links.new(geo.outputs['Position'],mu.inputs[0]);nt.links.new(mu.outputs[0],tx.inputs['Vector']);textures[pn]=pp['sha256']
 if k=='BaseColor':
  t=nt.nodes.new('ShaderNodeMixRGB');t.blend_type='MULTIPLY';t.inputs[0].default_value=1.;t.inputs[2].default_value=(.76,.70,.64,1.);nt.links.new(tx.outputs[0],t.inputs[1]);nt.links.new(t.outputs[0],bs.inputs['Base Color'])
 if k=='Roughness':nt.links.new(tx.outputs[0],bs.inputs['Roughness'])
 if k=='NormalGL':
  b0=nt.nodes.new('ShaderNodeNormalMap');b0.inputs['Strength'].default_value=.65;nt.links.new(tx.outputs[0],b0.inputs['Color']);nt.links.new(b0.outputs[0],bs.inputs['Normal'])
me.materials.append(m);me.calc_loop_triangles();assert len(me.loop_triangles)==24
o.select_set(True);bpy.context.view_layer.objects.active=o;f=r/'source/CurbLip-R3-Editable-Isolated-Component.blend';bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(f));q=bpy.data.objects['R3 exact corrected central mortar'];assert len(q.data.vertices)==42 and len(q.data.polygons)==24
for im in bpy.data.images:
 if im.source=='FILE':
  p=Path(bpy.path.abspath(im.filepath));assert p.is_file()and h(p)==textures[p.name] and not im.packed_file;im.reload();assert min(im.size)>0
j={'scope':'Isolated editable actual corrected native center component only. Not a duplicate of entire original donor or a full original historical editable. Original full source reconstructed by exact binary delta or deterministic author script.','blend_bytes':f.stat().st_size,'blend_sha256':h(f),'actual_triangles':24,'actual_native_attribute_vertex_copies':42,'exact_external_texture_pins':textures,'editable_reopened':True};(r/'evidence/actual-editable-fragment.json').write_text(json.dumps(j,indent=2)+'\n');print(j,flush=True)
