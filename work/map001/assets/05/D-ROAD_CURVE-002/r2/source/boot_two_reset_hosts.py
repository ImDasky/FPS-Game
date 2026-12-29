"""Cold import and functionally test both actual asset packages, in independently nested native hosts. Attributing provenance to original donor paths does not itself generate a test pass."""
from pathlib import Path
import shutil,subprocess,argparse,json
p=argparse.ArgumentParser()
for k in ['out','original-test','foundation','asset','r1','stock','material']:p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();d={}
for i,q in enumerate(['simple','independent/nested']):
 h=a.out/q;h.mkdir(exist_ok=False,parents=True)
 def cp(f,p):p.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(f,p)
 for f in a.foundation.rglob('*'):
  if f.is_file() and all(not z.startswith('.') for z in f.relative_to(a.foundation).parts) and f.suffix not in ['.import','.uid']:cp(f,h/f.relative_to(a.foundation))
 for src,loc in [(a.r1,'darrow'),(a.asset,'darrow-reset')]:
  for f in (src/'production').iterdir():
   if f.suffix in ('.glb','.tscn','.gd'):cp(f,h/loc/f.name)
 for f in ['Color.png','NormalGL.png','ORM.png']:cp(a.stock/f,h/'burnet-stock/maps'/f)
 cp(a.material,h/'burnet-stock'/a.material.name);base=a.original_test.read_text()
 for before,after in [('res://darrow/PF_Map001_Darrow_Matched_Street.tscn','res://darrow-reset/PF_Map001_Darrow_Matched_Reset_Street.tscn'),('var size_pass=true','var is_granite=mat.resource_path=="res://burnet-stock/MAT_URB_BurnetGraniteFinite.tres";var expected_px=Vector2(1152,1750) if is_granite else Vector2(expected,expected);var size_pass=true'),('tex.get_size()==Vector2(expected,expected)','tex.get_size()==expected_px'),('mat.resource_path.begins_with("res://MAT_URB_")','(is_granite or mat.resource_path.begins_with("res://MAT_URB_"))'),('mat.resource_path=="res://MAT_URB_Curb_Limestone.tres" and not mat.texture_repeat','(mat.resource_path=="res://MAT_URB_Curb_Limestone.tres" or is_granite) and not mat.texture_repeat'),('Only bounded physical limestone uses registered UV0','Only the two bounded actual limestone and granite registers use authored UV0'),('tris.Near==175980 and tris.Far==43840 and mats.size()==6 and unprojected==20','tris.Near==187180 and tris.Far==46624 and mats.size()==7 and unprojected==22')]:
  assert base.count(before)==1,before;base=base.replace(before,after)
 source=(a.asset/'tests/verify_granite_patch_against_original.gd.inc').read_text();base=base.replace(' var contact=0;',source+'\n var contact=0;');(h/'check_reset.gd').write_text(base)
 for mode,cmd in [('import',['godot','--headless','--editor','--path',str(h),'--import']),('native',['godot','--headless','--fixed-fps','60','--path',str(h),'--script','res://check_reset.gd'])]:
  run=subprocess.run(cmd,capture_output=True,text=True,timeout=180);out=run.stdout+run.stderr;(a.asset/'evidence'/('godot-'+mode+'-'+str(i)+'.log')).write_text(out);assert 'ERROR:'not in out and run.returncode==0,(mode,run.returncode,out[-2800:])
 d[i]=json.loads(next(q for q in out.splitlines()if q.startswith('{')));assert not d[i]['failures']
assert d[0]==d[1];(a.asset/'evidence/actual-two-independent-cold-installs.json').write_text(json.dumps({'native_engine':'Godot 4.8.stable.official.6b1d9928d','two_real_cold_results_were_identical':True,'result':d[0],'scope':'Original unchanged collision and playable path independently checked; this does not claim measured local hardware or multiplayer matches.'},indent=2)+'\n');print(d[0]['gates'],d[0]['walks_grounded'])
