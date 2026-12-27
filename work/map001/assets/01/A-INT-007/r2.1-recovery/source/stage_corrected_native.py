"""Use the pure R2 asset as a donor, then add exactly the 2 true trim meshes, their imports and new prefab. Reuse all
unchanged R2 artifacts, no native cache, no mutation of source/previous prefab. New ordinary authored revision only."""
from pathlib import Path
import subprocess,sys,hashlib,shutil
original,r2,r,plaster,ceramic,host=map(Path,sys.argv[1:7]);assert not host.exists()
subprocess.run([sys.executable,str(r2/'source/stage.py'),str(original),str(r2),str(plaster),str(ceramic),str(host)],check=True)
a=host/'assets/map001/architecture/A-INT-007'
for f in sorted((r/'native').iterdir()):shutil.copyfile(f,a/f.name)
q=host/'qa.gd';s=q.read_text();assert s.count('3 if role=="Panel" else 12')==1
s=s.replace('3 if role=="Panel" else 12','4 if role=="Panel" else 12').replace('["DrawnReceiverAndLedge","HemmedLiftoutCarrier"]','["DrawnReceiverAndLedge","HemmedLiftoutCarrier","RolledCarrierLip"]').replace('A-INT-007 Alderwick R2 recovery','A-INT-007 Alderwick R2.1 rolled edge')
needle=' for mat in [(wall.get_node'
extra=''' for tier in ["Near","Far"]:
  var lip=wall.get_node("Panel/"+tier+"/RolledCarrierLip") as MeshInstance3D
  var box=lip.get_aabb()
  check(tier+" R2.1 actual forward folded lip, separate from tiles",abs(box.position.z-.134)<.00005 and abs(box.end.z-.14404)<.00005 and abs(box.size.x-.60232)<.00012,box)
  check(tier+" lip reuses actual unmodified native original powder coat",lip.material_override is StandardMaterial3D and abs((lip.material_override as StandardMaterial3D).metallic)<.0001 and abs((lip.material_override as StandardMaterial3D).normal_scale-.125)<.00001)
'''
assert needle in s;s=s.replace(needle,extra+needle);q.write_text(s)
