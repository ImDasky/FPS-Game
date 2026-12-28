"""Clean import of shipped Oriel profiles into an independent nested Godot host. Requires original A-WALL-006/native donor assets only."""
import argparse,tempfile,subprocess,pathlib,shutil,os
P=pathlib.Path(__file__).resolve().parents[1];p=argparse.ArgumentParser();p.add_argument('A_WALL_006_native',type=pathlib.Path);p.add_argument('receipt',type=pathlib.Path);p.add_argument('--folder',default='project_art/placed/oriel');p.add_argument('--godot',default='godot');args=p.parse_args();assert not args.receipt.exists()
with tempfile.TemporaryDirectory() as temp:
 h=pathlib.Path(temp);rel=pathlib.Path(args.folder);assert not rel.is_absolute() and '..' not in rel.parts
 (h/'fixture').mkdir();d=h/rel;d.mkdir(parents=True)
 for f in (P/'production').iterdir():
  if f.is_file():shutil.copyfile(f,d/f.name)
 for n in ['SM_URB_ThroughRibbonWall_006.obj','SM_URB_ThreeCastWeatherSills_006.obj']:shutil.copyfile(args.A_WALL_006_native/n,h/'fixture'/n)
 (h/'project.godot').write_text('[application]\nconfig/name="Oriel cold native"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 shutil.copyfile(P/'source/validate_oriel.gd',h/'validate_oriel.gd');shutil.copyfile(P/'evidence/actual-independent-depth-stations.json',h/'stations.json')
 env={**os.environ,**{k:str(h/'state'/k)for k in ['XDG_DATA_HOME','XDG_CACHE_HOME','XDG_CONFIG_HOME']}}
 subprocess.run([args.godot,'--headless','--editor','--path',str(h),'--import','--quit'],check=True,env=env)
 subprocess.run([args.godot,'--headless','--path',str(h),'-s','res://validate_oriel.gd','--','res://'+rel.as_posix(),'res://report.json'],check=True,env=env)
 shutil.copyfile(h/'report.json',args.receipt)
