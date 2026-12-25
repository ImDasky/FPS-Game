from pathlib import Path
import json,hashlib,os,subprocess,tempfile
r=Path(__file__).resolve().parents[1];pr=r/'production';e=r/'evidence';sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=json.loads((e/'repository-attributes-input.json').read_text());attr=p['source_attributes'];dest='work/map001/assets/06/O-EMISSIVE_PRESET-003/r1-native'
run=[f for f in sorted((pr/'material').rglob('*')) if f.is_file() and not f.name.endswith('.uid')]
qa=[f for f in sorted((pr/'inspection').rglob('*')) if f.is_file() and f.suffix not in {'.uid','.import'}]+[pr/'project.godot']
source=[r/'README.md']+list(sorted((r/'source').glob('*.py')))
rcpt=[e/'build.json',e/'author-replay.json',e/'primary_native.json',e/'relocated_native.json',e/'repository-attributes-input.json']
def rec(f):
 rel=str(f.relative_to(r));return {'rel':rel,'sha256':sh(f),'bytes':f.stat().st_size,'repo':dest+'/'+rel}
items={k:[rec(f) for f in v] for k,v in [('runtime',run),('inspection',qa),('editable_and_repro',source),('native_proof',rcpt)]}
assert len(run)==4 and (e/'primary_native.json').read_bytes()==(e/'relocated_native.json').read_bytes()
with tempfile.TemporaryDirectory(prefix='etch-attrs-',dir=r/'fixture') as tmp:
 t=Path(tmp);subprocess.run(['git','init','-q',str(t)],check=True);(t/'.gitattributes').write_text(attr)
 paths=[i['repo'] for a in items.values() for i in a];nt=[dest+'/deliberately-not-used.glb',dest+'/deliberately-not-used.bin']
 results=subprocess.check_output(['git','-C',str(t),'check-attr','filter','--',*paths,*nt],text=True).splitlines()
 assert all(x.endswith(': unspecified') for x in results[:-2]) and all(x.endswith(': lfs') for x in results[-2:])
idx={'asset':'O-EMISSIVE_PRESET-003','revision':'R1 first native original', 'status':'VALIDATING: source/native receipts; world/hardware graphics, timing, user, visual high bar separate. Not submitted as integrated.', 'native_source_paths':items,'storage_policy_pin':p['ref'],'attribute_probe':'native direct-text OBJ and original PNG allowed under pinned existing Git attributes; deliberately-unused GLB/bin both require LFS; verify branch policy at promotion','negative_controls':results[-2:],'scope':'Load and use existing Godot bundle, not QA host globals. CPU source-equation optical witness from actual meshes; do not credit as target Godot renderer.'}
(e/'handoff-source.json').write_text(json.dumps(idx,indent=2)+'\n');print(sh(e/'handoff-source.json'),[(k,len(rows)) for k,rows in items.items()],sum(f['bytes'] for l in items.values() for f in l))
