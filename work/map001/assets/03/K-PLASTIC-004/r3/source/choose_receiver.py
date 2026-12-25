from pathlib import Path
import bpy,sys,json,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
r=Path(sys.argv[sys.argv.index('--')+1]);out=Path(sys.argv[sys.argv.index('--')+2]);meshes=[]
for lod in ('near','far'):
 f=r/('receiver-'+lod+'.json');row=json.loads(f.read_text())[1];v=np.array(row['p']);ix=np.array(row['indices'])[:,[0,2,1]]
 meshes.append(BVHTree.FromPolygons(v.tolist(),ix.tolist(),all_triangles=True))
best=[];xx=np.linspace(1.865,1.96,18);zz=np.concatenate([np.linspace(i+.35,i+.65,14) for i in range(4)])
for x in xx:
 for z in zz:
  vals=[]
  for t in meshes:
   for u in np.linspace(-.036,.036,6):
    for v in np.linspace(-.325,.325,14):
     pos=t.ray_cast(Vector((float(x+u),.20,float(-z+v))),Vector((0,-1,0)),.3)[0]
     vals.append(pos.y if pos else -1)
  if -1 in vals:continue
  vals=np.array(vals);best.append((round(float(np.ptp(vals)*1000),5),round(float(np.max(abs(.10-vals))*1000),5),float(x),float(-z),float(vals.min()),float(vals.max())))
best.sort();over=[k for k in best if 1.875<k[2]<1.940];best=sorted(over)
out.write_text(json.dumps({'purpose':'compare genuine existing limestone panels before choosing a locally supported cosmetic strip footprint; triangulated donor surface is not assumed perfectly flat','placements_tested':len(over),'best10':best[:10]},indent=2)+'\n');print(best[:5])
