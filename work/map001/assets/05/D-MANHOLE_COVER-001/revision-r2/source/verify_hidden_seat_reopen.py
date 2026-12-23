from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1];f=p/'production/G167-Original-Metal.glb';bpy.ops.wm.open_mainfile(filepath=str(p/'source/D-MANHOLE_COVER-001-Editable.blend'));sc=bpy.context.scene;cx=.75;cy=2.
collar=next(o for o in sc.objects if o.name.startswith('New annular'));road=next(o for o in sc.objects if o.name.startswith('New 1.5x4'));metal=[o for o in sc.objects if o.type=='MESH' and o not in (collar,road)]
# Actual geometry BVH from native Blender imported original metal/new author mesh.
cover=next(o for o in metal if len(o.data.polygons)>5000);rr=next(o for o in metal if o!=cover);dg=bpy.context.evaluated_depsgraph_get();bvs={o.name:BVHTree.FromObject(o,dg) for o in [cover,rr,road,collar]}
def hit(o,xy,sgn=-1,start=.25):
 x,y=xy;v=Vector((cx+x,cy+y,start));inv=o.matrix_world.inverted();co,_,_,_=bvs[o.name].ray_cast(inv@v,inv.to_3x3()@Vector((0,0,sgn)),2);return None if co is None else (o.matrix_world@co).z
j=json.loads((p/'donor/geometry-probe.json').read_text())['tests'];counts={}
for name in ['tapers','flange','pockets','traction','aperture','perimeter']:
 n=0
 for row in j[name]:
  xy=row if name=='aperture' else row['xy_m']
  if name=='tapers':a=hit(cover,xy,1,-.25);b=hit(rr,xy);assert a is not None and b is not None and abs(a-b)<.00001,(name,xy,a,b)
  elif name=='flange':a=hit(rr,xy,1,-.25);b=hit(collar,xy,-1,-.098);assert a is not None and b is not None and abs(a-b)<.00001,(name,xy,a,b)
  elif name=='aperture':assert all(hit(o,xy) is None for o in [rr,road,collar]),(name,xy)
  elif name=='pockets':a=hit(cover,xy);assert a is not None and abs(a-row['seat_top_m'])<.00001,(name,a)
  elif name=='traction':a=hit(cover,xy);assert a is not None and abs(a-row['candidate_top_m'])<.00001,(name,a)
  else:
   vals={k:hit(o,xy) for k,o in [('ring',rr),('collar',collar),('asphalt',road)]};k=max((k for k,v in vals.items() if v is not None),key=lambda k:vals[k]);assert k==row['dominant_expected'],(name,xy,vals,row['dominant_expected'])
  n+=1
 counts[name]=n
cover.location.z+=.028;sc.view_layers[0].update()
for row in j['tapers']:
 a=hit(cover,row['xy_m'],1,-.25);b=hit(rr,row['xy_m']);assert abs(a-b-.028)<.00001
cover.location.z-=.028
(p/'evidence/source-fit.json').write_text(json.dumps({'actual_geometry_counts':counts,'wrong_float_same_cover':192,'new_host_m':[1.5,4,.16],'source_metal_hash':hashlib.sha256(f.read_bytes()).hexdigest(),'scope':'original digital game visual-only, no actual roadway, structure, installation, physics or gameplay'},indent=2));print(counts)
