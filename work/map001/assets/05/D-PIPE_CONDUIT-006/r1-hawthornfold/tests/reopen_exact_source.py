from pathlib import Path
import sys,bpy,hashlib,json
r=Path(sys.argv[sys.argv.index('--')+1]).resolve();p=r/'production/Hawthornfold-physical-register.json';j=json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();b=r/'source/Hawthornfold-Editable.blend';assert sha(b)==j['editable_source']['sha256'];bpy.ops.wm.open_mainfile(filepath=str(b));actual={};roles={}
for im in bpy.data.images:
 if im.source=='FILE':
  path=Path(bpy.path.abspath(im.filepath));assert path.is_file() and not im.packed_file;im.reload();assert im.size[0]==768 and im.size[1]==384;actual[path.name]=sha(path)
expected=json.loads((r/'evidence/finish-provenance.json').read_text())['output'];assert actual==expected,(actual,expected)
for c in bpy.data.collections:
 if 'production' not in c.name:continue
 role={}
 for o in c.objects:
  if o.type!='MESH':continue
  o.data.calc_loop_triangles();role[o.name]=len(o.data.loop_triangles);assert len(o.data.uv_layers)==2
 tier=c.name.split()[0];assert role==j['actual_tiers'][tier]['roles'];assert sha(r/'production'/('Hawthornfold-'+tier+'.glb'))==j['actual_tiers'][tier]['sha256'];roles[tier]=role
assert len(roles)==2
if '--update' in sys.argv:j['editable_source']['fresh_open_maps']=actual;p.write_text(json.dumps(j,indent=2)+'\n')
print('ACTUAL EDITABLE VERIFIED',actual,roles,'original geometry hash',sha(b),flush=True)
