"""Take a millimetre-scale inventory directly from the current Blender file. No geometry edits."""
import bpy, json, hashlib, sys, itertools
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
types=['Slab','Lane dash','Drain ribs','Drain recess','Wet stone']
area=[4600,-2590,5600,-1590]
def bounds(o):
 v=[1000*(o.matrix_world@Vector(p)) for p in o.bound_box]
 return [round(f(x[i] for x in v),3) for f in [min,max] for i in range(3)]
def overlap(a,b):
 return [round(max(0,min(a[3+i],b[3+i])-max(a[i],b[i])),3) for i in range(3)]
crop=[area[0],area[1],-9999,area[2],area[3],9999]
boxes={t:{} for t in types}
levels=set()
for o in s.objects:
 t=o.name.split('.')[0]
 if t not in boxes:continue
 a=bounds(o)
 if t=='Wet stone':levels.add((a[2],a[5]))
 if all(overlap(crop,a)[:2]):boxes[t][o.name]=a
top=sorted(set(x[5] for x in boxes['Slab'].values()))
pairs=[]
for (x,a),(y,b) in itertools.product(boxes['Lane dash'].items(),boxes['Drain recess'].items()):
 ov=overlap(a,b)
 if all(ov):pairs.append(dict(paint=x,cover=y,overlap_box_mm=ov))
with open(bpy.data.filepath,'rb') as f:scene=hashlib.file_digest(f,'sha256').hexdigest()
d=dict(scene=scene,xy_mm=area,slab_top_mm=top,all_wet_patch_z_ranges_mm=sorted(levels),crop_boxes_mm=boxes,bounding_box_conflicts=pairs)
Path(sys.argv[-1]).write_text(json.dumps(d,indent=2)+'\n')
print('Crop',area,'top',top,'wet levels',levels,'bounds contacts',pairs)
