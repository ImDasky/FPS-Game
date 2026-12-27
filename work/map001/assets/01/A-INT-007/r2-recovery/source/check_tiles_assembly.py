"""Blender CPU direct triangle intersections/rays, not analytic cuboid checking. Evaluate the independent
nine-tile carrier, registered fixed tile field and return sweeps; both visual LODs. No in-game pixels assumed."""
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sys,json
root,out=map(Path,sys.argv[sys.argv.index('--')+1:]);j={'asset':'A-INT-007 R2-recovery','tiers':{},'scope':'actual decoded OBJ; edited metric optical + architectural geometry fit, not gameplay certification.'}
def mesh(names,far,shift=(0,0,0)):
 V=[];F=[]
 for name in names:
  f=root/('SM_URB_Alderwick'+name+('_LOD1' if far else '')+'_007.obj');off=len(V)
  for ln in f.open():
   if ln.startswith('v '):V.append(Vector(tuple(float(v)+shift[i] for i,v in enumerate(ln.split()[1:]))))
   if ln.startswith('f '):F.append(tuple(off+int(t.split('/')[0])-1 for t in ln.split()[1:]))
 return BVHTree.FromPolygons(V,F,all_triangles=True,epsilon=0.)
def get(t,x,y,z=.4,d=(0,0,-1),dist=.5):
 p=t.ray_cast(Vector((x,y,z)),Vector(d),dist)[0];return None if p is None else tuple(p)
for far in (False,True):
 fr=['FixedGlazeRow%d'%(i+1) for i in range(6)]
 names={'fixed':fr,'nine':['NineCarrierTiles'],'mortarF':['FixedMortar'],'mortarP':['CarrierMortar'],'top':['GlazedUpperReturn'],'shoe':['CovedFloorShoe'],'carrier':['HemmedLiftoutCarrier'],'core':['SteppedBlindPartition'],'tray':['DrawnReceiverAndLedge']}
 T={k:mesh(v,far) for k,v in names.items()};fin={}
 for a,b in [('fixed','nine'),('fixed','mortarF'),('fixed','mortarP'),('nine','mortarP'),('nine','mortarF'),('mortarF','mortarP'),('top','fixed'),('top','nine'),('shoe','fixed')]:fin[a+' vs '+b]=len(T[a].overlap(T[b]))
 edge=[];depth=[];seat=[];reveal=[]
 for r in range(6):
  for c in range(10):
   movable=3<=c<=5 and 2<=r<=4;piece=T['nine' if movable else 'fixed'];base=T['carrier' if movable else 'core'];wrong=T['fixed' if movable else 'nine']
   for u,v in [(.16,.2),(.50,.5),(.84,.78)]:
    x=(c+u)*.2;y=.02+(r+v)*.2;p=get(piece,x,y);b=get(piece,x,y,.095,(0,0,1),.1);s=get(base,x,y)
    assert p and b and s and get(wrong,x,y) is None
    depth.append(p[2]-b[2]);seat.append(b[2]-s[2])
 for r in range(6):
  for c in range(9):
   if group:=((3<=c<=5 and 2<=r<=4)==(3<=c+1<=5 and 2<=r<=4)):
    x=(c+1)*.2;y=.02+(r+.47)*.2;G=T['mortarP' if 3<=c<=5 and 2<=r<=4 else 'mortarF'];A=get(G,x,y);assert A;O=get(T['nine' if 3<=c<=5 and 2<=r<=4 else 'fixed'],x-.006,y);assert O;edge.append(O[2]-A[2])
 for y in [.47,.57,.74,.94]:
  for x in [.6,1.2]:
   assert get(T['fixed'],x,y) is None and get(T['nine'],x,y) is None and get(T['mortarF'],x,y) is None and get(T['mortarP'],x,y) is None
   reveal.append([x,y])
 # Full width of top cap and cove must remain backed with ray-proven contact, including all four abutting boundaries.
 sweep={}
 for key,N,yy in [('top',8,1.232),('shoe',10,.006)]:
  actual=[];floor=[]
  for i in range(N):
   for u in [.09,.34,.65,.91]:
    x=2*(i+u)/N;front=get(T[key],x,yy);back=get(T[key],x,yy,.10,(0,0,1),.1);wall=get(T['core'],x,yy)
    assert front and back and wall;actual.append([1000*(back[2]-wall[2]),1000*(front[2]-back[2])])
    if key=='shoe':
     foot=T[key].ray_cast(Vector((x,-.09,.139)),Vector((0,1,0)),.11)[0];assert foot;floor.append(float(foot.y)*1000)
  sweep[key]={'seats':len(actual),'wall_seat_error_mm':max(abs(q[0]) for q in actual),'face_thickness_mm':[min(q[1] for q in actual),max(q[1] for q in actual)],'floor_contact_stations':len(floor),'floor_max_error_mm':max(map(abs,floor),default=0)}
 wrongfixed=mesh(fr,far,shift=(.018,0.,0.));Q=T['nine'].overlap(wrongfixed)
 j['tiers']['Far' if far else 'Near']={'triangle_crossings':fin,'painted_fake_failure_control_fixed_shift_18mm_overlap_pairs':len(Q),'tile_sites':len(seat),'actual_backing_seat_abs_max_mm':max(map(abs,seat))*1000,'physical_tile_depth_mm':[min(depth)*1000,max(depth)*1000],'recessed_mortar_sites':len(edge),'recessed_mortar_mm':[min(edge)*1000,max(edge)*1000],'panel_reveal_stations_free_of_grout_or_tiles':len(reveal),'profile_returns':sweep}
out.write_text(json.dumps(j,indent=2)+'\n');print(j)
