"""Independent decoded Blender BVH. Quantify the real retained edge's optical opening, original steel bearing,
grout-side bond and true fixed/floating separation, under a 3mm failure control. No GPU or engineering claim."""
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
import sys,json
r,w,out=map(Path,sys.argv[sys.argv.index('--')+1:]);result={'asset':'A-INT-007 new R2.1 optical/edge candidate','scope':'actual triangle rays, native optical datum only; no real equipment design','tiers':{}}
def tree(path,s=(0.,0.,0.)):
 V=[];F=[]
 for f in path:
  base=len(V)
  for a in f.open():
   if a.startswith('v '):V.append(tuple(float(q)+s[i] for i,q in enumerate(a[2:].split())))
   elif a.startswith('f '):F.append(tuple(base+int(q.split('/')[0])-1 for q in a[2:].split()))
 return BVHTree.FromPolygons(V,F,all_triangles=True,epsilon=0)
J=[]
for far in (False,True):
 suffix=('_LOD1' if far else '')+'_007.obj'
 def T(names,Folder=r):
  return tree([Folder/'native'/('SM_URB_Alderwick'+p+suffix) for p in names])
 lip=T(['RolledCarrierLip'],w);steel=T(['HemmedLiftoutCarrier']);bed=T(['CarrierMortar'])
 tiles=T(['NineCarrierTiles']);fw=T(['FixedGlazeRow'+str(i+1) for i in range(6)]+['FixedMortar'])
 def pnt(t,o,d):
  co=t.ray_cast(Vector(o),Vector(d),.4)[0];return co
 tip=[];bond=[];seat=[];openw=[];bad=[];nogap=[]
 for name,AX,sign,nom,start,end,coord in [('left',0,1,.6,.465,.975,.42),('right',0,-1,1.2,.465,.975,.42),('base',1,1,.42,.645,1.155,.6),('crown',1,-1,1.02,.645,1.155,.6)]:
  for i in range(26):
   track=start+(end-start)*i/25
   def ori(distance,z):
    p=[0.,0.,z];p[AX]=nom+sign*distance;p[1-AX]=track;return p
   d=[0.,0.,0.];d[AX]=sign
   for z in (.136,.1395,.142):
    P=ori(.00525,z);a=pnt(lip,P,d);b=pnt(bed,P,d);assert a is not None and b is not None
    bond.append((a-b).length*1000);bad.append(abs((a[AX]+sign*.003)-b[AX])*1000)
   p=ori(.00528,.135);a=pnt(lip,p,(0,0,-1));b=pnt(steel,p,(0,0,-1));assert a and b;seat.append(abs(a[2]-b[2])*1000)
   p=ori(.002,.153);a=pnt(lip,p,(0,0,-1));assert a;tip.append(a.z*1000)
   p=ori(-.0017,.1426);a=pnt(lip,p,d);inv=[-x for x in d];b=pnt(fw,p,inv);assert a and b;openw.append(abs(a[AX]-b[AX])*1000)
   assert pnt(lip,ori(-.003,.149),(0,0,-1)) is None;nogap.append(1)
 rec={'bond_stations':len(bond),'max_mortar_side_seat_error_mm':max(bond),'carrier_floor_seat_stations':len(seat),'max_steel_seat_error_mm':max(seat),'top_measured_z_mm':[min(tip),max(tip)],'true_fixed_edge_clearance_mm':[min(openw),max(openw)],'open_slit_sight_rays':len(nogap),'intentional_3mm_shift_rejections':sum(t>2.9 for t in bad),'lip_vs_fixed_mesh_crossings':len(lip.overlap(fw)),'lip_vs_moving_tile_crossings':len(lip.overlap(tiles))}
 result['tiers']['Far' if far else 'Near']=rec;J.append(rec)
out.write_text(json.dumps(result,indent=2)+'\n');print(J)
assert all(a['max_mortar_side_seat_error_mm']<.001 and a['max_steel_seat_error_mm']<.001 and a['lip_vs_fixed_mesh_crossings']==0 and a['lip_vs_moving_tile_crossings']==0 and a['intentional_3mm_shift_rejections']==312 for a in J)
