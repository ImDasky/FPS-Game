"""Run Beryl's actual Godot cold test in a fresh folder supplied by caller. Expects original cabinet donor directory A-INT-005 with authored OBJ meshes, not a replacement box."""
import argparse,pathlib,shutil,tempfile,subprocess,os
r=pathlib.Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('original_cabinet',type=pathlib.Path);p.add_argument('receipt',type=pathlib.Path);p.add_argument('--prefix',default='Installed/Map001/Beryl');p.add_argument('--godot',default='godot')
a=p.parse_args(); receipt=a.receipt.resolve()
if receipt.exists():raise SystemExit('Refusing to overwrite existing receipt.')
with tempfile.TemporaryDirectory()as tmp:
 h=pathlib.Path(tmp);pref=pathlib.Path(a.prefix)
 if pref.is_absolute() or '..' in pref.parts:raise ValueError('Relative host location required')
 dst=h/pref;dst.mkdir(parents=True);fixture=h/'fixture';fixture.mkdir()
 for f in (r/'production').iterdir():
  if f.is_file():shutil.copyfile(f,dst/f.name)
 for n in ['SM_URB_FoldedServiceLeaf_005.obj','SM_URB_PressedPickupCup_005.obj']:shutil.copyfile(a.original_cabinet/n,fixture/n)
 shutil.copyfile(r/'source/validate_fitted.gd',h/'validate_fitted.gd')
 (h/'project.godot').write_text('[application]\nconfig/name="Beryl cold fixture"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 env=os.environ.copy()
 for k in ['XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME']:env[k]=str(h/k)
 subprocess.run([a.godot,'--headless','--editor','--path',str(h),'--import','--quit'],check=True,env=env)
 subprocess.run([a.godot,'--headless','--path',str(h),'-s','res://validate_fitted.gd','--','res://'+pref.as_posix(),'res://receipt.json'],check=True,env=env)
 shutil.copyfile(h/'receipt.json',receipt)
