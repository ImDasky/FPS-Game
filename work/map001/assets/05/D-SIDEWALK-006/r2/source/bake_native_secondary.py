"""One cold native bake of the authored auxiliary UV mesh resources using Godot SurfaceTool. The
intermediate JSON is local only. Shipping .tres are original usable game assets, not opaque archives."""
import argparse, subprocess, tempfile, shutil, os
from pathlib import Path
r=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('--godot',default='godot');a.add_argument('--output',type=Path,default=r/'production');q=a.parse_args();q.output.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory()as td:
 h=Path(td);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Larkspur lossless auxiliary UV mint"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');shutil.copy2(r/'source/save_lid_native.gd',h/'save.gd');shutil.copy2(r/'source/read_native_identity.gd',h/'read.gd')
 for role,author in [('RemovableAggregate','author_lid_lightmap.py'),('LidSockets','author_socket_lightmap.py')]:
  for tier in ['Near','Far']:
   stem=role+'-'+tier;src=r/'production'/(stem+'.obj');b=h/(stem+'.json');ev=r/'evidence'/('uv2-'+stem+'.json')
   subprocess.run(['python3',str(r/'source'/author),str(src),str(b),str(ev)],check=True)
   subprocess.run([q.godot,'--headless','--path',str(h),'--script','res://save.gd','--',str(b),str((q.output/(stem+'.tres')).resolve())],check=True)
   subprocess.run([q.godot,'--headless','--path',str(h),'--script','res://read.gd','--',str(b),str((q.output/(stem+'.tres')).resolve()),str((r/'evidence'/('native-identity-'+stem+'.json')).resolve())],check=True)
