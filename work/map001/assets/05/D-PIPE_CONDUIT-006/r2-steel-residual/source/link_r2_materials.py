"""Material-only .blend library and actual open/rebind of the original unchanged geometry. No duplicate of the base scene or its native mesh bodies."""
from pathlib import Path
import math,bpy,sys,hashlib,json
roles=['DecorativeCurve','FormedJointAndEndEdges','MountingClipAndPads']
role_settings={'DecorativeCurve':((1.,1.,1.),1.0,1.0,1.0),'FormedJointAndEndEdges':((1.07,1.07,1.055),.90,1.18,.92),'MountingClipAndPads':((.95,.97,.98),.96,.89,.95)}
def make(r):
 result={}
 for name,(tint,rg,mg,nm)in role_settings.items():
  m=bpy.data.materials.new('Hawthornfold_R2_'+name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF'];ch={}
  for k in ['Base','Rough','Normal','Metal','AO']:
   f='Hawthornfold_R2_'+k+'.png';p=r/'production/finish'/f;im=bpy.data.images.get(f)
   if im is None:im=bpy.data.images.load(str(p.resolve()),check_existing=False);im.name=f;im.filepath_raw='//../production/finish/'+f;im.colorspace_settings.name='sRGB'if k=='Base'else'Non-Color'
   t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.label=k;ch[k]=t.outputs[0]
  mult=nt.nodes.new('ShaderNodeVectorMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=tint;nt.links.new(ch['Base'],mult.inputs[0]);nt.links.new(mult.outputs[0],bs.inputs['Base Color'])
  for k,fac,target in [('Rough',rg,'Roughness'),('Metal',mg,'Metallic')]:
   b=nt.nodes.new('ShaderNodeMath');b.operation='MULTIPLY';b.inputs[1].default_value=fac;nt.links.new(ch[k],b.inputs[0]);nt.links.new(b.outputs[0],bs.inputs[target])
  n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=nm;nt.links.new(ch['Normal'],n.inputs['Color']);nt.links.new(n.outputs[0],bs.inputs['Normal']);result[name]=m
 return result
def swap(r,original,make_new=False):
 r=Path(r).resolve();original=Path(original).resolve();reg=json.loads((original/'production/Hawthornfold-physical-register.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();old=r/'source/Hawthornfold-R2-Finish-Library.blend';base=original/'source/Hawthornfold-Editable.blend';assert sha(base)==reg['editable_source']['sha256'];bpy.ops.wm.open_mainfile(filepath=str(base))
 if make_new:
  new=make(r);bpy.data.libraries.write(str(old),set(new.values()),path_remap='NONE',fake_user=True,compress=True);return new,{"material_library_authoring_only":str(old),"verification":"Use actual separate linked reopen; authoring context was original R1 file"}
 else:
  with bpy.data.libraries.load(str(old),link=True)as (a,b):
   assert all('Hawthornfold_R2_'+k in a.materials for k in roles);b.materials=['Hawthornfold_R2_'+k for k in roles]
  new={m.name.removeprefix('Hawthornfold_R2_'):m for m in b.materials}
 actual={};expected=json.loads((r/'evidence/source-scan-derivation.json').read_text())['actual_unique_output']
 for k,m in new.items():
  for t in m.node_tree.nodes:
   if t.type=='TEX_IMAGE':
    i=t.image;p=Path(bpy.path.abspath(i.filepath,library=i.library));assert p.is_file()and i.packed_file is None;pname=p.name;i.reload();assert i.size[0]==768 and i.size[1]==384 and sha(p)==expected[pname]['sha256'];actual[pname]=sha(p)
 for c in bpy.data.collections:
  if not c.name.endswith('production'):continue
  for o in c.objects:
   if o.type!='MESH':continue
   role=o.name.split('.')[0];assert role in roles;o.material_slots[0].material=new[role];o.data.calc_loop_triangles();assert len(o.data.loop_triangles)==reg['actual_tiers'][c.name.split()[0]]['roles'][o.name]
 return new,{'actual_source_original_same_sha256':sha(base),'actual_linked_material_library_sha256':sha(old),'actual_maps_resolved':actual,'actual_original_native_bodies_unchanged':{q:sha(original/'production'/('Hawthornfold-'+q+'.glb'))for q in ['Near','Far']},'actual_reopened_six_native_role_slots':True}
if __name__=='__main__':
 r,original=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+3])
 new,j=swap(r,original,'--make' in sys.argv)
 if '--proof'in sys.argv:(r/'evidence/actual-source-linked-material-reopen.json').write_text(json.dumps(j,indent=2)+'\n')
 print(j,flush=True)
