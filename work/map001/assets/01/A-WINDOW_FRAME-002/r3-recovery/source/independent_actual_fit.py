"""Direct rays and overlap on the saved source triangles, not on parts of the authoring formula. Measure real
splay, two truly open lights, waved cut-line on both ends of the bar, cast seating and weatherseal clearances.
No game hardware, glass, gameplay behavior or functional equipment is inferred."""
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sys,json,math,statistics
root,out=map(Path,sys.argv[sys.argv.index('--')+1:]);data={}
def load(n,far,shift=0):
 f=root/('SM_URB_Souter'+n+('_LOD1' if far else '')+'_002.obj');v=[];ff=[]
 for line in f.open():
  if line.startswith('v '):
   x,y,z=map(float,line[2:].split());v.append((x+shift,y,z))
  elif line.startswith('f '):ff.append(tuple(int(i.split('/')[0])-1 for i in line[2:].split()))
 return BVHTree.FromPolygons(v,ff,all_triangles=True,epsilon=0.)
def hit(t,p,d,l=2):return t.ray_cast(Vector(p),Vector(d),l)[0]
for far in (False,True):
 cast=load('SplayedPrecast',far);jamb=load('HollowJamb',far);bar=load('CopedOpenTransom',far);seal=load('TwinGlazingSeals',far)
 pairs={a+' vs '+b:len(L.overlap(R)) for a,L,b,R in [('cast',cast,'bar',bar),('cast',cast,'seal',seal),('jamb',jamb,'bar',bar),('jamb',jamb,'seal',seal),('bar',bar,'seal',seal)]}
 bad=int(len(load('CopedOpenTransom',far,-.003).overlap(jamb)))
 # The broad cast/steel flange are deliberately in face contact. Separate bearing rays from unintended intrusions.
 bearing=[]
 for top in (False,True):
  for i in range(31):
   t=i/30;x=.20+1.20*t;y=.14+.50*t
   for fx,fy in [((1.6-.13938 if top else .13938),y),(x,(.8-.11538 if top else .09138))]:
    # Query frame's mounting underside from just below the original seat; compare to cast's outside front lip.
    a=hit(cast,(fx,fy,.128),(0,0,-1),.022);b=hit(jamb,(fx,fy,.1218),(0,0,1),.005)
    assert a and b,(far,top,fx,fy);bearing.append((b.z-a.z)*1000)
 term={}
 for right in (False,True):
  g=[];levels=[]
  direction=-1 if right else 1
  for i in range(83):
   z=.07309+.0558*i/82;band=[]
   for k in range(65):
    y=.39029+.02933*k/64
    r=hit(bar,((1.57 if right else .030),y,z),(direction,0,0),.245)
    if r is None:continue
    s=hit(jamb,((1.29 if right else .31),y,z),(-direction,0,0),.20)
    assert s is not None
    g.append(direction*(r.x-s.x)*1000);band.append(r.x)
   if band:levels.append(statistics.median(band))
  assert g and levels
  term['right' if right else 'left']={'true_end_rays':len(g),'actual_clearance_mm':[min(g),max(g)],'registered_return_depth_levels':len(levels),'actual_lateral_end_variation_mm':1000*(max(levels)-min(levels)),'incorrect_flat_tip_at_deepest_plane_failing_stations':sum(abs(q-(max(levels) if not right else min(levels)))>0.0008 for q in levels)}
 openings=[];shadows=0
 for low,hi in [(.150,.379),(.433,.628)]:
  for i in range(19):
   for j in range(7):
    x=.198+1.204*i/18;y=low+(hi-low)*j/6
    zz=[hit(c,(x,y,.45),(0,0,-1),.6) for c in (cast,jamb,bar,seal)];openings.append(not any(q is not None for q in zz))
 for i in range(19):shadows+=hit(bar,(.20+i*1.2/18,.405,.4),(0,0,-1),.38) is not None
 sill={}
 for z in [.149,.188,.222,.261,.298,.323]:
  hh=[hit(cast,(.2+i*.06,.36,z),(0,-1,0),.5) for i in range(21)]
  assert all(p is not None for p in hh);sill[str(z)]=[min(p.y for p in hh),max(p.y for p in hh)]
 sshort=[];contacts=[]
 for i in range(31):
  for x,y,dx,dy in [(.168,.17+.21*i/30,1,0),(1.432,.43+.18*i/30,-1,0),(.22+1.16*i/30,.12,0,1),(.22+1.16*i/30,.656,0,-1),(.22+1.16*i/30,.401,0,-1),(.22+1.16*i/30,.409,0,1)]:
   z=.1055;gseal=hit(seal,(x,y,z),(dx,dy,0),.05)
   support=bar if abs(y-.405)<.0106 else jamb;sip=(x+.024*dx,y+.024*dy,z);gbody=hit(support,sip,(-dx,-dy,0),.055)
   assert gseal and gbody,(x,y,z,far);contacts.append((gseal-gbody).dot(Vector((dx,dy,0)))*1000)
 data['far' if far else 'near']={'nonbearing_crossed_triangle_pairs':pairs,'bad_shift_3mm_bar_hits_real_jamb_pairs':bad,'outer_mount_seat_rays':len(bearing),'outer_steel_to_cast_seat_mm':[min(bearing),max(bearing)],'actual_two_light_through_rays':[sum(openings),len(openings)],'actual_solid_transom_negative':[shadows,19],'true_coped_terminals':term,'sill_vertical_rays_z_to_y_m':sill,'gasket_side_and_bar_placement_rays':len(contacts),'seal-to-steel-range_mm':[min(contacts),max(contacts)]}
out.write_text(json.dumps({'asset':'A-WINDOW_FRAME-002 new R3','measurement':'Saved final physical OBJ ray/triangle intersections, not the designer parameter table. Both 0.3m native opening paths remain visually clear, no claim of operabilty.', 'tiers':data},indent=2)+'\n');print(data)
for a in data.values():
 assert all(n==0 for n in a['nonbearing_crossed_triangle_pairs'].values()) and a['bad_shift_3mm_bar_hits_real_jamb_pairs']>0 and max(abs(t) for t in a['outer_steel_to_cast_seat_mm'])<.005 and a['actual_two_light_through_rays'][0]==a['actual_two_light_through_rays'][1] and a['actual_solid_transom_negative']==[19,19] and all(min(b['actual_clearance_mm'])>.018 and max(b['actual_clearance_mm'])<.08 and b['actual_lateral_end_variation_mm']>7 for b in a['true_coped_terminals'].values()) and min(a['seal-to-steel-range_mm'])>.018 and max(a['seal-to-steel-range_mm'])<.07
