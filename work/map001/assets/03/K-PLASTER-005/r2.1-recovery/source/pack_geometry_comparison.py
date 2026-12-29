from pathlib import Path
import sys,bpy,hashlib
r,b,out=map(lambda s:Path(s).resolve(),sys.argv[sys.argv.index('--')+1:]);bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;mat=bpy.data.materials.new('Neutral geometric comparison; live shared PBR remains in R2');mat.diffuse_color=(.45,.45,.45,1)
for f,n,hidden in [(b/'production/SM_Heathwyn_1_1_Near.obj','Original R2 control',True),(r/'production/SM_Heathwyn_1_1_CloseCombs.obj','Re-authored physical close R2.1',False)]:
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_groups=False,use_split_objects=False);o=bpy.context.selected_objects[0];o.name=n;o.data.materials.clear();o.data.materials.append(mat);o['original_obj_sha256']=hashlib.sha256(f.read_bytes()).hexdigest();o.hide_set(hidden);o.hide_render=hidden
s['slot']='K-PLASTER-005, geometry delta only, not independent inventory. Use original R2 for packed PBR and complete upper.'
for f in [r/'README.md',r/'source/restore_registered_combs.py',r/'evidence/physical-local-correction.json']:
 t=bpy.data.texts.new(f.name);t.write(f.read_text());t.use_fake_user=True
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
