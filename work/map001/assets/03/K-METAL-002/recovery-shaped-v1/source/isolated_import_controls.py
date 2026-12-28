"""Test actual new residual mip generation and deliberate normal-role corruption in a detached copy.
Original material, project and source PNGs do not change. This test is optional; no device-performance claim."""
from pathlib import Path
import json,subprocess,os,sys,shutil,hashlib
src=Path(sys.argv[1]).resolve();new=Path(sys.argv[2]).resolve();root=Path(__file__).resolve().parents[1];new.mkdir(exist_ok=False);(new/'textures').mkdir()
for f in src.iterdir():
 if f.is_file() and f.suffix in ['.gd','.tscn','.tres','.obj','.mtl','.json','.godot']:shutil.copyfile(f,new/f.name)
for f in (src/'textures').iterdir():
 if f.suffix=='.png':os.link(f,new/'textures'/f.name)
 elif f.name.endswith('.png.import'):shutil.copyfile(f,new/'textures'/f.name)
t=new/'textures/TEX_URB_Corrugated_Iron_001_NormalResidualGL.png.import';s=t.read_text();s2=s.replace('mipmaps/generate=false','mipmaps/generate=true');assert s!=s2 and s2.count('mipmaps/generate=true')==1;t.write_text(s2)
src_probe=(new/'native_verify.gd').read_text();src_probe=src_probe.replace('var src_img=Image.new();','req(native_img.get_mipmap_count()==11,"new residual standard tiny-level chain");var src_img=Image.new();');(new/'native_verify.gd').write_text(src_probe)
env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CACHE_HOME=str(new/'cache'),XDG_CONFIG_HOME=str(new/'config'),XDG_DATA_HOME=str(new/'data'))
def run(tag,flags):
 q=subprocess.run(['godot','--headless','--path',str(new),*flags],capture_output=True,text=True,env=env,timeout=180);(new/(tag+'.log')).write_text(q.stdout+q.stderr);return q
q=run('import',['--editor','--import']);assert q.returncode==0 and 'ERROR:' not in q.stderr
q=run('pass',['--script','res://native_verify.gd']);assert q.returncode==0 and 'SCRIPT ERROR' not in q.stderr,(q.stdout,q.stderr);pos=json.loads((new/'native-panels/native-proof.json').read_text());assert not pos['errors']
# Do not alter the production or canonical reference material. Falsify the opted-in local copy only.
shape=new/'MAT_URB_Corrugated_Iron_Shaped_001.tres';s=shape.read_text();assert shape.read_bytes()==(src/shape.name).read_bytes();shape.write_text(s.replace('_NormalResidualGL.png','_NormalGL.png'));q=run('negative-macro-duplication',['--script','res://native_verify.gd']);wrong=json.loads((new/'native-panels/native-proof.json').read_text());assert q.returncode!=0 and ('flat and physical routes must have distinct normal inputs' in wrong['errors'])
shape.write_text(s);o={'scope':'Detached isolated restore with no mutation of either real archived flat/shaped material, original maps or authoring sidecars. Only the new residual has a generated 11-level followup mip chain in the successful trial. No GPU or transient game claim.','modified_only':'mipmaps/generate=false → true in the detached newly derived NormalResidualGL import','source_original_new_residual_sha256':hashlib.sha256((src/'textures/TEX_URB_Corrugated_Iron_001_NormalResidualGL.png').read_bytes()).hexdigest(),'successful_native_checks':pos['distinct_checks'],'level_zero_verified_rgb8_bytes':pos['compared_bytes'],'negative_wrong_raw_macro_on_physical':wrong['errors'],'unchanged_native_formed_tres_restored_after_control':(shape.read_bytes()==(src/shape.name).read_bytes())};(root/'evidence/native-detached-filter-and-negative.json').write_text(json.dumps(o,indent=2)+'\n');print(o,flush=True)
