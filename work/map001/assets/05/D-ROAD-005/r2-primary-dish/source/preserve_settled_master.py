"""Keep all existing authored layers in the exact editable R1. Replace only Cast03's mesh, put a physically clipped water surface in each same LOD, and preserve every original packed photograph. Transparent+Fresnel softgloss models a thin dielectric; actual game Godot material is a simpler transparent PBR approximation without screen-space refraction."""
import bpy,sys
from pathlib import Path
a=Path(sys.argv[-2]);out=Path(sys.argv[-1]);w=bpy.data.materials.new('Wickmarsh | Retained fresh rain, IOR 1.333');w.use_nodes=True;tree=w.node_tree;tree.nodes.clear();f=tree.nodes.new('ShaderNodeFresnel');f.inputs['IOR'].default_value=1.333
outp=tree.nodes.new('ShaderNodeOutputMaterial');tr=tree.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.935,.956,.965,1);gl=tree.nodes.new('ShaderNodeBsdfGlossy');gl.inputs['Color'].default_value=(.97,.99,1,1);gl.inputs['Roughness'].default_value=.085;m=tree.nodes.new('ShaderNodeMixShader');tree.links.new(f.outputs[0],m.inputs[0]);tree.links.new(tr.outputs[0],m.inputs[1]);tree.links.new(gl.outputs[0],m.inputs[2]);tree.links.new(m.outputs[0],outp.inputs['Surface'])
for tier in ['Near','Far']:
 old=bpy.data.objects.get(tier+' | GutterCast03');assert old and old.type=='MESH';holder=old.users_collection[0];before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(a/f'WickmarshRecoveryBasin-{tier}.glb'));incoming=list(set(bpy.data.objects)-before)
 cast=next(o for o in incoming if o.name.startswith('SettledCast03'));wet=next(o for o in incoming if o.name.startswith('GravityWater'));original_material=old.material_slots[0].material;old.data=cast.data;old.data.materials.clear();old.data.materials.append(original_material)
 wet.data.materials.clear();wet.data.materials.append(w)
 for col in list(wet.users_collection):col.objects.unlink(wet)
 holder.objects.link(wet);wet.name=tier+' | PhysicalRainLens';wet.data.name=wet.name;wet.hide_render=(tier=='Far');wet.hide_set(tier=='Far')
 for o in incoming:
  if o!=wet:bpy.data.objects.remove(o,do_unlink=True)
for m in list(bpy.data.materials):
 if not m.users:bpy.data.materials.remove(m)
bpy.context.scene['settled_revision']='R2, localized exterior concrete gutter revision: one originally continuous R1 casting and precisely level rain catchment from actual relief, five source roles unchanged per LOD.';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=False);print('WICKMARSH_R2',out.stat().st_size)
