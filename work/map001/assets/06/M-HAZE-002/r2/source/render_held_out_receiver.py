"""Capture a NEW first-person camera that is never used for Marshbank's nine-knot calibration.
Use the pinned original corrected Blender CPU source, full original PBR maps, identical camera optics,
normal transfer, sky, geometry, exposure and clean grade. Only register/camera, probe locations and
sample count differ. Requires python render_held_out_receiver.py INPUTS ORIGINAL_STREET ARCH_MATERIAL_ROOT STREET_MAPS_DIR."""
import os,sys,shutil,json,subprocess,hashlib,tempfile
from pathlib import Path
r=Path(__file__).resolve().parents[1];src,stock,atlas,maps=map(lambda s:Path(s).resolve(),sys.argv[1:5]);out=r/'inspection-inputs';out.mkdir(exist_ok=True)
original=src/'overcourt/r2/optical-replay-verified-normals/source/render_verified_normals.py';j=json.loads((src/'raw/court.json').read_text());pins=j['original_geometry_fingerprints']
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(original)=='2236eab245c7ab514ad1634f9cf65b387a972315d0d094373522b068219e7913'
camera={'key':'opposite','eye':[3.2,1.62,-2.8],'target':[-3.5,.83,-9.3],'lens_mm':27}
with tempfile.TemporaryDirectory(prefix='marshbank-optical-holdout-') as td:
 t=Path(td);raw=t/'source';raw.mkdir();donor=t/'street';(donor/'textures').mkdir(parents=True);pic=t/'optical';pic.mkdir()
 for fn in pins:
  if fn.endswith('.obj'):p=src/'wall'/fn
  elif fn.endswith('.glb'):
   k=fn[:-len('-Near.glb')];p=stock/k/'production'/fn;(donor/fn).symlink_to(p)
  elif fn.startswith('TEX_Frame_Powder'):p=atlas/'assets/map001/architecture/A-DOOR_FRAME-002/material'/fn
  elif 'Plaster_Painted' in fn:p=atlas/'textures'/fn
  else:
   p=maps/fn;(donor/'textures'/fn).symlink_to(p)
   if 'Concrete_Cast' in fn:assert sha(atlas/'textures'/fn)==pins[fn]['sha256']
  assert sha(p)==pins[fn]['sha256'] and p.stat().st_size==pins[fn]['bytes'],fn
 oldreg=json.loads((src/'overcourt/r1/source/courtyard-assembly.json').read_text());assert camera['key'] not in [x['key'] for x in oldreg['cameras']];oldreg['cameras'].append(camera);(raw/'courtyard-assembly.json').write_text(json.dumps(oldreg));shutil.copy(src/'overcourt/r1/source/overcast-model.json',raw)
 code=original.read_text();pat='for kk,(x,y) in targets[name].items():'
 assert code.count(pat)==1 and code.count('sc.cycles.samples=48;')==1
 code=code.replace(pat,'for kk,(x,y) in targets.get(name,targets["court"]).items():').replace('sc.cycles.samples=48;','sc.cycles.samples=96;')
 s=t/'render_opposite.py';s.write_text(code)
 e=os.environ.copy();e['COURT_ORIGINAL_SOURCE']=td
 for v in ['CACHE','DATA','CONFIG','RUNTIME']:
  p=t/v;p.mkdir(0o700);e['XDG_'+v+('_DIR' if v=='RUNTIME' else '_HOME')]=str(p)
 z=subprocess.run(['blender','-b','-t','2','-P',str(s),'--',str(src/'wall'),str(atlas),str(donor),str(pic),'opposite:overcast'],env=e,text=True,capture_output=True,timeout=720)
 if z.returncode or not (pic/'opposite-overcast-receipt.json').exists():raise RuntimeError((z.stdout+z.stderr)[-7000:])
 rec=json.loads((pic/'opposite-overcast-receipt.json').read_text());assert rec['raw_linear_sha256']==sha(pic/'opposite-overcast.exr') and rec['samples']==96 and rec['camera']==camera
 for name,o in [('opposite-overcast.exr','opposite-linear.exr'),('opposite-overcast-gain3.png','opposite-baseline-gain3.png'),('opposite-overcast-receipt.json','opposite-source-receipt.json')]:shutil.copyfile(pic/name,out/o)
 (out/'README.md').write_text('Original held-out, 96-sample, undenoised scene-linear Cycles CPU frame. Same existing complete Overcourt courtyard, materials, corrected normals, sky and 3× fixed display exposure; the camera position, orientation and lens are new, and sampling increases from 48 to 96 without denoising. The same numbered detector pixels now hit different physical points. Not used in estimating incident-light knots. Scene-native GPU and live play are unproven. Normal checks and all original material/mesh dependencies are in the adjacent source receipt. This is a new view, not a recovered earlier frame.\n')
 print('verified',len(pins),'original source bodies;',out,rec['camera'],rec['raw_linear_sha256'],flush=True)
