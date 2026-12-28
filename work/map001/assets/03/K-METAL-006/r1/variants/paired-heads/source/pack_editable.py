"""Make the native editable Blender source for Beryl. Packed, original two-stage Godot Y-up imports into default Blender Z-up in metres. No external cabinet models embedded."""
import bpy,sys,json,hashlib
from pathlib import Path
ap=sys.argv[sys.argv.index('--')+1:];w=Path(ap[0]).resolve();dest=Path(ap[1]).resolve();p=w/'production';q=w/'variants/paired-heads/production'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='MILLIMETERS';sc.unit_settings.scale_length=1.
def material(name,paths,anis):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF'); b.location=(440,20)
 b.inputs['Anisotropic'].default_value=anis
 imgs=[]
 for i,(im,cs) in enumerate(paths):
  a=n.new('ShaderNodeTexImage');a.image=bpy.data.images.load(str(im),check_existing=True);a.image.colorspace_settings.name=cs;a.label=im.stem;a.location=(-500,240-i*280);a.image.pack();a.image.filepath='//packed/'+im.name
  imgs.append(a)
 l.new(imgs[0].outputs[0],b.inputs['Base Color']);N=n.new('ShaderNodeNormalMap');N.location=(-110,-320);l.new(imgs[1].outputs[0],N.inputs['Color']);l.new(N.outputs[0],b.inputs['Normal'])
 sep=n.new('ShaderNodeSeparateColor');sep.location=(-100,-50);l.new(imgs[2].outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],b.inputs['Roughness']);l.new(sep.outputs['Blue'],b.inputs['Metallic']);b.inputs['Specular IOR Level'].default_value=.5;return m
pa=material('MAT | Beryl designed palm-contact brush',[(p/'Beryl_AlloyBase.png','sRGB'),(p/'Beryl_GLMicro.png','Non-Color'),(p/'Beryl_PackedORM.png','Non-Color')],.24)
ph=material('MAT | Beryl turned crowns',[(q/'Beryl_R11_TurnedAlloy.png','sRGB'),(q/'Beryl_R11_TurnedGL.png','Non-Color'),(q/'Beryl_R11_TurnedORM.png','Non-Color')],.0)
# These two packed source controls are NOT applied as normals or fake diffuse dirt.
for fn in ['Beryl_HandSweep.png','Beryl_AbrasionHeight16.png']:
 im=bpy.data.images.load(str(p/fn));im.colorspace_settings.name='Non-Color';im.use_fake_user=True;im.pack();im.filepath='//packed/'+fn
def makecol(name,off=False):
 c=bpy.data.collections.new(name);sc.collection.children.link(c);c.hide_render=off;c.hide_viewport=off;return c
near=makecol('01 // FITTED - near, R1.1');far=makecol('02 // FITTED - far, R1.1',True);dist=makecol('03 // FITTED - distant',True);early=makecol('04 // ORIGINAL R1 - unchanged, older continuous brush',True)
def load(path,c,mat):
 bpy.ops.wm.obj_import(filepath=str(path),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.name=path.stem;o.data.name=path.stem;o.data.materials.clear();o.data.materials.append(mat)
 for orig in list(o.users_collection):orig.objects.unlink(o)
 c.objects.link(o);return o
for tier,col in [('Near',near),('Far',far)]:
 load(p/('SM_URB_Beryl_Escutcheon_'+tier+'.obj'),col,pa)
 load(q/('SM_URB_Beryl_Heads_'+tier+'_R11.obj'),col,ph)
 load(p/('SM_URB_Beryl_Heads_'+tier+'.obj'),early,pa)
load(p/'SM_URB_Beryl_Fitted_Distant.obj',dist,pa)
text=bpy.data.texts.new('Beryl | ASSET NOTES');text.write('K-METAL-006 BERYL. Source-first editable scene. Expand 01 to inspect actual near fixture at physical scale, 68×180mm face, +Y up in Godot and +Z up in Blender. Near and far use four genuinely recessed slotted crowns, no alteration to receiver/gameplay. Godot scene and asset validation are separate repository deliverables. Set an asset to solo to avoid overlapping the LODs. Two authored materials, channel-packed AO/roughness/metallic and tangent-space normals; native bitmap sources physically packed in this scene. Mounted cabinet not embedded. Derived source finish: exterior texture samples of Rico Cilliers / Poly Haven Brass Pot 02, CC0, with original authored hand contact, grain, mounting metal and editable fixture geometry. The intended checkpoint has not been certified AAA.\n')
sc.world=bpy.data.worlds.new('Neutral editing world');sc.world.color=(.18,.18,.18)
for scr in bpy.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   import math
   from mathutils import Euler
   area.spaces.active.region_3d.view_distance=.30;area.spaces.active.region_3d.view_location=(0,0,0);area.spaces.active.region_3d.view_rotation=Euler((math.radians(88.),0.,math.radians(-6.)),'XYZ').to_quaternion()
   area.spaces.active.clip_start=.001;area.spaces.active.clip_end=50.;area.spaces.active.shading.type='SOLID';area.spaces.active.shading.light='STUDIO';area.spaces.active.shading.color_type='MATERIAL'
pa.diffuse_color=(.74,.57,.27,1.);ph.diffuse_color=(.61,.44,.18,1)
bpy.ops.object.select_all(action='DESELECT')
sc['asset_id']='K-METAL-006';sc['revision']='R1.1 proofs; no production promotion';sc['source_geometry']='Original game fixture, no vendor geometry'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
print('BERYL_EDITABLE',dest,dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())
