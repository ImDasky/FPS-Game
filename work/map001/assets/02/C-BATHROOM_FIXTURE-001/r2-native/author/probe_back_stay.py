"""Diagnostic only: compare actual first-hit wet bowl with housing/seat solids in both native input meshes."""
import bpy,numpy as np,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
r=Path(__file__).resolve().parents[1];analysis={}
for p in (r/'project/Map001/Props/C-BATHROOM_FIXTURE-001/meshes').glob('*.obj'):
 v=[];f={};name=None
 for l in p.read_text().splitlines():
  if l.startswith('v '):v.append([float(x)*1000 for x in l.split()[1:]])
  elif l.startswith('# part '):name=l[7:];f[name]=[]
  elif l.startswith('f '):f[name].append([int(x.split('/')[0])-1 for x in l.split()[1:]])
 ts={k:BVHTree.FromPolygons(v,ff,all_triangles=True)for k,ff in f.items()if k=='vitreous_shell_and_inset_overflow' or 'wall_seat' in k or 'apron' in k}
 wet=ts.pop('vitreous_shell_and_inset_overflow');bad=[];tested=0
 for x in np.arange(-161.2,163,3.5):
  for y in np.arange(125.1,162.,1.9):
   po=(float(x),float(y),193.11);di=(0.,0.,-1.);a=wet.ray_cast(po,di,191)[0]
   if not a:continue
   tested+=1
   for k,t in ts.items():
    hp=t.ray_cast(po,di,191)[0]
    if hp and hp.z-a.z>.06:bad.append({'x':round(float(x),2),'y':round(float(y),2),'exposed_piece':k,'support_z':round(hp.z,3),'wet_z':round(a.z,3),'intrusion_mm':round(hp.z-a.z,3)})
 analysis[p.stem]={'sweep_sites':tested,'impermissible_foremost_support_sites':len(bad),'max_mm':max((v['intrusion_mm']for v in bad),default=0.),'examples':sorted(bad,key=lambda v:-v['intrusion_mm'])[:14]}
o=r/'proof/wet-side-after.json';o.write_text(json.dumps(analysis,indent=2)+'\n');print(json.dumps(analysis)[:500]);assert all(q['impermissible_foremost_support_sites']==0 for q in analysis.values()),'A rear mounting component breaks through the visible wet side'
