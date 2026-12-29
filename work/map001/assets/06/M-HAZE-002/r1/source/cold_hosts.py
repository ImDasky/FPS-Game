"""Actual native receiver mesh transfer: run python cold_hosts.py ORIGINAL_INPUTS ORIGINAL_STREET_FOUNDATION.
Input layout is described in README. No global environment, fake collision-proof or in-game installation."""
from pathlib import Path
import json,hashlib,shutil,tempfile,subprocess,os,sys
r=Path(__file__).resolve().parents[1];root,stock=map(lambda v:Path(v).resolve(),sys.argv[1:3])
assembly=root/'overcourt/r1/source/courtyard-assembly.json'; linear=root/'raw'; wall=root/'wall'
pins=json.loads((root/'overcourt/r2/evidence/native-original-receiver-pins.json').read_text())['files']
original=json.loads((linear/'court.json').read_text())['original_geometry_fingerprints']
raw=assembly.read_bytes();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='07a90751894f0e5e110ac21b737bc8b6f8cb39f2'
actual={}
def verified(p,d,s):
 b=p.read_bytes(); digest=hashlib.sha256(b).hexdigest()
 assert len(b)==s['bytes'] and digest==s['sha256'],str(p)
 d.parent.mkdir(exist_ok=True,parents=True);d.write_bytes(b)
 actual[p.name]={'bytes':len(b),'sha256':digest}
for test,where in [('primary','work/map001/assets/06/M-HAZE-002/r1'),('relocated','independent/cold/dressed/court/mist')]:
 with tempfile.TemporaryDirectory(prefix='marshbank-') as tmp:
  h=Path(tmp);a=h/where;a.mkdir(parents=True)
  shutil.copytree(r/'production',a/'production');shutil.copy(r/'source/MarshOptics.gd',a/'MarshOptics.gd');shutil.copy(r/'inspection/native.gd',h/'inspect.gd')
  (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Detached Marshbank real courtyard mesh verification"\n[threading]\nworker_pool/max_threads=2\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  geom=h/'donor-geometry'
  for f in sorted(wall.glob('*.obj')):verified(f,geom/f.name,original[f.name])
  for k in ['D-ROAD-001','D-CURB-001','D-SIDEWALK-001']:
   for lod in ['Near','Far']:
    f=stock/k/'production'/f'{k}-{lod}.glb';verified(f,geom/f.name,pins[f.name])
  assert len(actual)==14
  profiles={}
  for name in ['court','cross','sill']:
   j=json.loads((linear/(name+'.json')).read_text());profiles[name]=dict(camera=j['camera'],probes=j['ray_probes'])
  (h/'receiver-register.json').write_bytes(raw)
  (h/'original-source-ray-probes.json').write_text(json.dumps(profiles))
  e=os.environ.copy()
  for n in ['CACHE','CONFIG','RUNTIME','DATA']:
   d=h/('test-'+n);d.mkdir(mode=0o700);e['XDG_'+n+('_DIR' if n=='RUNTIME' else '_HOME')]=str(d)
  e.update({'GODOT_SILENCE_ROOT_WARNING':'1','MARSH_ASSET':'res://'+where,'MARSH_OUT':str(r/'evidence'/(test+'-native.json'))})
  for phase in [['--editor','--import'],['--script','res://inspect.gd','--quit-after','220']]:
   z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*phase],env=e,capture_output=True,text=True,timeout=180)
   log=z.stdout+z.stderr
   if z.returncode or 'ERROR:' in log:raise RuntimeError(log[-11000:])
  proof=json.loads(Path(e['MARSH_OUT']).read_text());assert not proof['failures'];print(test,proof['checks'],proof['mesh_instances'],proof['optical_probes'],flush=True)
(r/'evidence/actual-receiver-bodies.json').write_text(json.dumps({'source':'Pinned original Overcourt receiver 75c22cea; native standalone mesh host, not native material/viewport reproduction or production gameplay collision. All six original foundation GLBs plus eight exact Ashcombe Near OBJ parts; unchanged source bytes.','geometry_bodies':actual},indent=2)+'\n')
