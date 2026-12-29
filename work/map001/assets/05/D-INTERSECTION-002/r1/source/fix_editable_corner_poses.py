"""Correct the original Henshaw retained source's glTF importer quaternion-vs-Euler mismatch. Change only 12 instance rotations across both tiers. All geometry, actual scans, physics prefab, native GLB hashes and linked mesh ownership remain unchanged."""
import bpy,math,sys,json
from pathlib import Path
out=Path(sys.argv[-1]);c=[]
for tier in ['Near','Far']:
 for role in ['CastLanding','HewnCurb']:
  src=bpy.data.objects[f'{tier} | {role}']
  for k in range(1,4):
   ob=bpy.data.objects[f'{tier} | {role} Q{k+1}'];assert ob.data==src.data
   ob.rotation_mode='XYZ';ob.rotation_euler=(0,0,k*math.pi/2);c.append(ob.name)
assert len(c)==12;bpy.context.view_layer.update();bpy.context.scene['source_pose_revision']='R1.1 Blender linked-instance orientation parity with existing native Godot quaternions; native GLB bytes unchanged. Replaces incorrectly quaternion-mode Euler authoring in archived R1, not a new asset.';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=False)
