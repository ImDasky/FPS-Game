"""Use exactly the prior verified mesher plus edge sew. R3 files are never mutated.
Geometry is not an instanced copy: true relief/photographic regions differ in the interior."""
import json,sys,pathlib,hashlib,subprocess,shutil,os
from pathlib import Path
root=Path(__file__).resolve().parents[1];r1,r2,r3,tmp=[Path(v).resolve() for v in sys.argv[1:5]];tmp.mkdir(exist_ok=False);cache=tmp/'draft';cache.mkdir();p=cache/'production';p.mkdir();ev=cache/'evidence';ev.mkdir()
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();sv={'r1_source_make_resources':r1/'source/build_resources.py','r2_source_watertight_far':r2/'source/sew_far.py','r3_native_mesh_and_matched_slope':r3/'source/build_geometry.py','r3_registered_optical_slope':r3/'source/match_optics.py','r3_source_assembly':r3/'source/assemble_revision.py'}
assert h(sv['r3_native_mesh_and_matched_slope'])=='7449ede852bd0ae4f862c76ea5f7a1d4be84356aa761e582787da0d84fe2a33e' and h(sv['r3_source_assembly'])=='887405e7f7a0e0acc1873c2027c0c1f332337f834e07a5d557e71cb4b3ae70eb'
for f in (root/'production').glob('*.png'):shutil.copyfile(f,p/f.name)
shutil.copyfile(root/'evidence/authored-fields.json',ev/'authored-fields.json');(cache/'source').symlink_to(r3/'source',target_is_directory=True)
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1');q=subprocess.run([sys.executable,str(sv['r3_source_assembly']),str(r1),str(r2),str(cache),str(tmp/'sewing')],capture_output=True,text=True,env=env,timeout=390);(root/'evidence/native-authoring-build.log').write_text(q.stdout+q.stderr)
assert q.returncode==0,(q.stdout+q.stderr)[-800:]
for f in p.iterdir():
 # Never copy an existing A UID/import setting to a different B object. Fresh native identities are generated in the isolated host.
 if f.is_file() and not f.name.endswith('.import'):shutil.copyfile(f,root/'production'/f.name)
for name in ['true-native-shape.json','presewn-candidate.json','far-sewn-source.json','residual-optical-registration.json']:
 f=ev/name
 if f.is_file():shutil.copyfile(f,root/'evidence'/name)
ps=root/'production/PF_URB_Serrin_BoardCast_003.tscn';ss=ps.read_text().replace('name="Serrin"','name="SerrinSecondFormFace"');ps.write_text(ss)
# R3 material and native node names stay local to a distinct scope; relative resource linkage still uses B files correctly.
intake={'date':'2026-12-27','slot':'K-CONCRETE-003 secondary paired diagnostic','code_dependencies':{k:{'relative_source':str(v.relative_to(v.parents[2])),'sha256':h(v)} for k,v in sv.items()},'source_a_actual_panel_unchanged':{f.name:h(f) for f in (r3/'production').glob('*') if f.is_file() and f.suffix in ['.obj','.png']},'ordinary_source_assets':{f.name:{'bytes':f.stat().st_size,'sha256':h(f)} for f in (root/'production').glob('*') if f.is_file()}};(root/'evidence/frozen-physical-neighbor.json').write_text(json.dumps(intake,indent=2)+'\n');print(len(intake['ordinary_source_assets']),sum(x['bytes'] for x in intake['ordinary_source_assets'].values()),flush=True)
