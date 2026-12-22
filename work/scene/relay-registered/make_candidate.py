"""Reopen a SHA-checked Relay control; make one reversible in-context test in a new file only."""
import argparse, pathlib, hashlib, json, sys, bpy
P=argparse.ArgumentParser();P.add_argument('--module',type=pathlib.Path,required=True);P.add_argument('--sha',required=True);P.add_argument('--output',type=pathlib.Path,required=True)
a=P.parse_args(sys.argv[sys.argv.index('--')+1:]);out=a.output.resolve(); parent=out.parent;baseline=pathlib.Path(bpy.data.filepath).resolve()
assert out!=baseline and not out.exists() and baseline.is_file()
assert hashlib.file_digest(baseline.open('rb'),'sha256').hexdigest()==a.sha
assert hashlib.sha256(a.module.read_bytes()).hexdigest()=='2f69e9484caba953204d69be8de41322a0feee46eaefb1636972ce5df8bef170'
assert len(bpy.data.scenes)==1
s=bpy.context.scene
assert s.name=='Relay • Contact' and s.objects.get('Relay / Low screen') and s.objects.get('05 Detail')
assert not bpy.data.libraries
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.type=='IMAGE')
sys.path.insert(0,str(a.module.resolve().parent));import junction as J
c=J.fixture_collection();before=(len(s.objects),len(c.objects),sum(len(o.data.polygons) for o in c.objects if o.type=='MESH'))
host,cut=J.install(s);J.switch(host,True)
assert before[1:]==(31,2928) and len(s.objects)==before[0]+1
s['review / source']='Source-regenerated, not the original LFS binary. Experimental 05-PJ-01; HOLD.'
s['review / base hash']=a.sha;s['review / base commit']=J.BASE_COMMIT
bpy.context.preferences.filepaths.save_version=0;parent.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
r=dict(scene=s.name,rendered_control=baseline.name,baseline_sha256=a.sha,unmodified_production_objects=before[0],facade_objects=before[1],facade_base_polygons=before[2],host=host.name,host_material=host.data.materials[0].name,modifier_names=[m.name for m in host.modifiers],candidate_helper=cut.name,hidden_render=cut.hide_render,original_camera=s.camera.name,bytes=out.stat().st_size,sha256=hashlib.file_digest(out.open('rb'),'sha256').hexdigest())
(parent/'candidate-reopen.json').write_text(json.dumps(r,indent=2));print(r)
