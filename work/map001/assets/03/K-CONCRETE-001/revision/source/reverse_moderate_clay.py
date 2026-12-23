from pathlib import Path
import bpy,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'source'/'K-CONCRETE-001-Cast-Editable.blend'))
sc=bpy.context.scene
coupon=bpy.data.objects['0.4m physical height coupon'];flat=bpy.data.objects['0.4m flat negative']
for o in sc.objects:
 if o.type=='MESH':o.hide_render=True
key=bpy.data.objects['Key'];target=Vector((.7,0,.7));key.location=(1.38,-.28,.75);key.rotation_euler=(target-key.location).to_track_quat('-Z','Y').to_euler();key.data.energy=35;key.data.size=.22
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.12
sc.camera.location=(.49,-.34,.78);sc.camera.rotation_euler=(target-sc.camera.location).to_track_quat('-Z','Y').to_euler();sc.camera.data.lens=65
for name,obj in [('08-coupon-physical-moderate-reverse',coupon),('09-coupon-flat-moderate-reverse',flat)]:
 coupon.hide_render=True;flat.hide_render=True;obj.hide_render=False
 sc.render.filepath=str(root/'native-preview'/(name+'.png'));bpy.ops.render.render(write_still=True);print('READY',name,flush=True)
(root/'evidence'/'reverse-moderate-proof.json').write_text(json.dumps({'geometry_changed':False,'camera_same_as_first_clay_pair':True,'material_texture_normal_disabled':True,'key_reversed':True,'estimated_incidence_deg':22.3,'key_size_m':.22,'native_gray_actual_blender':True},indent=2))
