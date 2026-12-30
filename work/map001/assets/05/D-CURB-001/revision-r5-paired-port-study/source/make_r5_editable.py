"""Editable actual two new corrected isolated components. Existing stock and exact R4 interior source are not repeated."""
from pathlib import Path
import sys,json,bpy,hashlib,os,numpy as np
r,s,g=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();j=json.loads((r/'source/actual-new-paired-port-editable-components.json').read_text());dep=json.loads((g/'source/shared-dependency-register.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0;sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
m=bpy.data.materials.new('Original registered concrete mortar shared source');m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF'];tex=r/'source/textures';tex.mkdir(exist_ok=True,parents=True);refs={}
for k in ['BaseColor','NormalGL','Roughness','AO']:
 pn='TEX_URB_Concrete_Cast_001_'+k+'.png';a=s/'textures'/pn;q=dep['actual_existing_stock_PBR_photographic_texture_pins'][pn];assert h(a)==q['sha256'];b=tex/pn
 if not b.exists():os.link(a,b)
 assert h(b)==q['sha256'];im=bpy.data.images.load(str(b));im.filepath_raw='//textures/'+pn;im.colorspace_settings.name='sRGB'if k=='BaseColor'else'Non-Color';t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.projection='BOX';t.projection_blend=.15;geo=nt.nodes.get('Geometry')or nt.nodes.new('ShaderNodeNewGeometry');mu=nt.nodes.new('ShaderNodeVectorMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=(1/1.4,)*3;nt.links.new(geo.outputs['Position'],mu.inputs[0]);nt.links.new(mu.outputs[0],t.inputs['Vector']);refs[pn]=q['sha256']
 if k=='BaseColor':
  mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[2].default_value=(.76,.70,.64,1.);nt.links.new(t.outputs[0],mix.inputs[1]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
 if k=='Roughness':nt.links.new(t.outputs[0],bs.inputs['Roughness'])
 if k=='NormalGL':
  y=nt.nodes.new('ShaderNodeNormalMap');y.inputs['Strength'].default_value=.65;nt.links.new(t.outputs[0],y.inputs['Color']);nt.links.new(y.outputs[0],bs.inputs['Normal'])
def bl(x):
 a=np.asarray(x,dtype=float);v=a[:,[0,2,1]].copy();v[:,1]*=-1;return v
for z,q in j.items():
 v=bl(q['actual_positions']);n=bl(q['actual_final_normals']);uv=np.asarray(q['actual_uv0'],dtype=float);uv[:,1]=1-uv[:,1];f=q['actual_triangles'];name='Actual R5 new corrected paired half '+z;me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],f);me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);L=me.uv_layers.new(name='Exact original UV0');ix=[a.vertex_index for a in me.loops]
 for i,k in enumerate(ix):L.data[i].uv=uv[k]
 me.normals_split_custom_set([tuple(x)for x in n[ix]])
 for p in me.polygons:p.use_smooth=True
 me.materials.append(m);me.calc_loop_triangles();assert len(me.loop_triangles)==24 and len(me.vertices) in [42,44];o.select_set(True)
bpy.context.view_layer.objects.active=o;p=r/'source/CurbLipR5-Editable-New-Paired-Halves.blend';bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(p));obs=[o for o in bpy.data.objects if o.type=='MESH'];assert len(obs)==2 and sorted(len(o.data.vertices) for o in obs)==[42,44] and all(len(o.data.polygons)==24 for o in obs)
for im in bpy.data.images:
 if im.source=='FILE':
  q=Path(bpy.path.abspath(im.filepath));assert q.is_file()and h(q)==refs[q.name] and not im.packed_file;im.reload();assert min(im.size)>0
j={'scope':'Exactly the two newly corrected actual native visual port halves. Existing R4 interiors and entire original donor referenced, not duplicated.','blend_sha256':h(p),'blend_bytes':p.stat().st_size,'actual_components':2,'actual_triangles':48,'split_attribute_vertices':86,'external_exact_texture_pins':refs,'editable_reopened':True};(r/'evidence/actual-editable-r5.json').write_text(json.dumps(j,indent=2)+'\n');print(j,flush=True)
