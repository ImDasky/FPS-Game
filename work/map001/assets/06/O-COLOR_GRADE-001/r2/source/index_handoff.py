"""Index exact source and render evidence; validate repo format policy without network writes."""
from pathlib import Path
import hashlib,json,tempfile,subprocess,os
r=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rec(p):return {'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
def gr(x):return [r/z for z in x]
prod=gr(['production/LUT_URB_NeutralCourtyard_SDR_001.tres','production/ApplySdrGradeToCopy.gd']);s=[r/'README.md',*sorted((r/'source').glob('*.py'))];qa=gr(['production/project.godot','production/inspection/verify.gd']);ev=gr(['evidence/authored-anchors.json','evidence/primary-native.json','evidence/relocated-native.json','evidence/primary-native-lut.json','evidence/actual-sdr-receiving.json']);fr=sorted((r/'previews').glob('*.*'))
for p in ev[1:3]:
 j=json.loads(p.read_text());assert j['checks']==22 and not j['failed'] and j['native_source_image_SHA256']=='3a43aa11b5fd28c8e0d003598d1e733b40c7a570a4c70466fe1743d2861a42ab'
assert (r/'evidence/relocated-native-lut.json').read_bytes()==ev[3].read_bytes()
assert set(p.name for p in fr)=={'lower-courtyard-graded-actual-lut.png','awning-graded-actual-lut.png','SDR-grade-courtyard-and-facade.jpg'}
ap=json.loads((r.parent/'O-FOG-002/evidence/attributes-policy-input.json').read_text());dest='work/map001/assets/06/O-COLOR_GRADE-001/'
paths=[dest+rec(p)['path']for p in [*prod,*s,*qa,*ev,*fr]]+[dest+'must-qualify-for-lfs.glb']
with tempfile.TemporaryDirectory()as t:
 d=Path(t);e=os.environ|{'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':os.devnull,'GIT_ATTR_NOSYSTEM':'1'};subprocess.run(['git','init','-q'],cwd=d,env=e,check=True);(d/'.gitattributes').write_text(ap['source_attributes']);(d/'.gitignore').write_text(ap['source_ignore']);a=subprocess.run(['git','check-attr','filter','--stdin'],cwd=d,env=e,input='\n'.join(paths)+'\n',text=True,capture_output=True,check=True).stdout.splitlines();assert all(s.endswith('unspecified')for s in a[:-1]) and a[-1].endswith('lfs')
src={'asset_id':'O-COLOR_GRADE-001','revision':'R2 original restrained SDR toe/shoulder (R1 max3 too close to identity)','status':'VALIDATING — detached native data and two real source-frame A/Bs; no native framebuffer/GPU/hardware/map or independent overall score','repository_target':dest,'repository_attributes_pinned':ap['source_attributes_sha'],'runtime':list(map(rec,prod)),'reproduction_sources':list(map(rec,s)),'native_checks':list(map(rec,qa)),'technical_receipts':list(map(rec,ev)),'required_runtime_external_dependencies':[],'optional_only_receiving_donors':['O-FOG-002 no-fog Blender seat and source maps','B-AWNING-001 actual mounted renderer source; immutable reference pinnings in actual-sdr-receiving.json'],'size_note':'actual native generated texture image 8192 bytes headless; not measured GPU residency/VRAM','unchanged_host':'No project.godot outside isolated test, no default native environment, no shipping map or main edits.'}
a=r/'evidence/handoff-source.json';a.write_text(json.dumps(src,indent=2)+'\n');v={'asset_id':'O-COLOR_GRADE-001','scope':src['status'],'source':rec(a),'images':list(map(rec,fr)),'metrics':rec(ev[-1]),'notes':'Only pointwise LUT changes the compared pixels, no changes in underlying art or lighting.'};b=r/'evidence/visual-handoff.json';b.write_text(json.dumps(v,indent=2)+'\n');print(rec(a),rec(b))
