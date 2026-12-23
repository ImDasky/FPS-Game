"""Read only source truth for positive-x worn rut shoulder."""
import json,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
using={}
for eo in dg.object_instances:
 o=eo.object
 if o.type!="MESH" or not eo.is_instance or eo.parent is None:continue
 n=eo.parent.original.name
 if n not in ("Relay / Wheel track and seed heads","05 Approach • Drain steps","05 Terrain • Fell"):continue
 w=eo.matrix_world.copy(); mn=tuple(min((w@Vector(q))[i] for q in o.bound_box) for i in range(3)); mx=tuple(max((w@Vector(q))[i] for q in o.bound_box) for i in range(3))
 print("G77SOURCE",n,o.name,o.data.name,len(o.data.vertices),len(o.data.polygons),mn,mx,[m.name for m in o.data.materials if m],flush=True)
 if n=="Relay / Wheel track and seed heads" and len(o.data.vertices)<40000:
  if mn[0]<=4.2 and mx[0]>=4.08 and "04" in o.name:using[o.name]=(o,w)
for k,(o,w) in using.items():
 v=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",v)
 verts=[w@Vector(r) for r in v.reshape(-1,3)]
 tr=BVHTree.FromPolygons(verts,[p.vertices[:] for p in o.data.polygons],all_triangles=False)
 print("G77 GRID",k,flush=True)
 for y in (-6.00,-5.94,-5.86,-5.78,-5.70,-5.62,-5.54,-5.46,-5.38,-5.30,-5.22,-5.14,-5.08):
  vals=[]
  for x in (4.07,4.09,4.11,4.13,4.15,4.17,4.19,4.21,4.23):
   l,n,_,_=tr.ray_cast((x,y,3),(0,0,-1),5)
   hit,h,hn,_,ho,_=S.ray_cast(dg,Vector((x,y,3)),Vector((0,0,-1)),distance=5)
   vals.append((round(l.z*1000) if l else None,round(h.z*1000) if hit else None,ho.name if hit else None))
  print(y,vals,flush=True)
