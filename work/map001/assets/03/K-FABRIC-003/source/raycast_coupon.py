"""Independent normal-incidence and oblique ray probes against the actual Godot mesh export."""
import sys, math, json, hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
arg=sys.argv[sys.argv.index('--')+1:];p=Path(arg[0]);verts=[];faces=[]
for l in p.read_text().splitlines():
 q=l.split()
 if not q:continue
 if q[0]=='v':verts.append(tuple(map(float,q[1:4])))
 elif q[0]=='f':faces.append(tuple(int(s.split('/')[0])-1 for s in q[1:]))
tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
n=384; rows=[]
for degrees,along in [(0,0),(35,0),(60,0),(35,1),(60,1),(55,2)]:
 a=math.radians(degrees);ca=math.cos(a);sa=math.sin(a);vx=sa if along==0 else 0;vy=sa if along==1 else 0
 if along==2:vx=sa/math.sqrt(2);vy=sa/math.sqrt(2)
 view=Vector((vx,vy,ca));r=-view;h=0
 for y in range(n):
  py=(2+(y+.5)/n*4)*.0016
  for x in range(n):
   px=(2+(x+.5)/n*4)*.0014
   origin=Vector((px,py,0.0))+view*(.0009/ca)
   if tree.ray_cast(origin,r,.0018/ca)[3] is not None:h+=1
 # Projected width of each wire expands with slope across that wire. Fc includes captured surface as plane.
 fx=min(1.,(.00026/.0014)*math.sqrt(1+(vx/ca)**2));fy=min(1.,(.00029/.0016)*math.sqrt(1+(vy/ca)**2));theory=(1-fx)*(1-fy)
 rows.append({'degrees':degrees,'direction':['across_warp','across_weft','diagonal'][along],'slope_x':vx/ca,'slope_y':vy/ca,
              'actual_open_fraction':1-h/(n*n),'simple_cylinder_projection_open_fraction':theory,'error':(1-h/(n*n))-theory,'rays':n*n})
out={'source':'Blender BVH against untouched native Godot indexed coupon exported to OBJ; cast over inner 4x4 crossings to exclude boundary','native_mesh_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows':rows,'total_rays':sum(i['rays'] for i in rows)}
Path(arg[1]).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
