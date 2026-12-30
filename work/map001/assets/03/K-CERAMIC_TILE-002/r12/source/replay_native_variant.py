from pathlib import Path
import tempfile,shutil,json,os,subprocess
r=Path(__file__).resolve().parents[1];orig=r.parent/'terracotta-r1';res=[]
for index,rel in enumerate(['materials/actual/canonical','independent/source/relocated/mat']):
 with tempfile.TemporaryDirectory(prefix='bramridge-coherent-stain-native-')as td:
  t=Path(td);d=t/rel;shutil.copytree(orig/'production',d/'r1/production');shutil.copytree(r/'production',d/'r12/production')
  shutil.copyfile(r/'source/verify_native_variant.gd',t/'verify.gd');(t/'project.godot').write_text('[application]\nconfig/name="Bramridge actual scan patch native"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,**{k:str(t/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
  def go(a):return subprocess.run(['godot','--headless','--path',str(t),*a],capture_output=True,text=True,timeout=120,env=env)
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-3000:]
  for p in (d/'r12/production').glob('*.png.import'):
   s=p.read_text().replace('mipmaps/generate=false','mipmaps/generate=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0').replace('process/fix_alpha_border=true','process/fix_alpha_border=false')
   p.write_text(s)
   if index==0:shutil.copyfile(p,r/'production'/p.name)
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-3000:]
  g=go(['--quit-after','90','-s','res://verify.gd','--','res://'+rel]);print((g.stdout+g.stderr)[-3500:],flush=True);(r/'evidence'/f'native-host-{index+1}-attempt.log').write_text(g.stdout+g.stderr);assert (t/'variant-result.json').exists(),(g.stdout+g.stderr)[-2500:];j=json.loads((t/'variant-result.json').read_text());res.append(j);(r/'evidence/actual-variant-native-hosts.json').write_text(json.dumps({'scope':'Actual cold native geometry identity and authored local patch shader bindings; no GPU pixels claimed.','hosts':res},indent=2)+'\n');assert g.returncode==0,(g.stdout+g.stderr)[-2200:]
