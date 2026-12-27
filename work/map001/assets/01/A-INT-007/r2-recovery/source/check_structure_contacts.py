"""Independent ray/triangle test of the authored, actual static panel seating: Blender -b --python ... -- NATIVE_DIR RECORD_JSON
Seated wall/receiver backing and the four intentional pad faces may touch; any non-contact crossing is reported.
Tests on actual exported geometry rather than nominal distances or fabricated fixture data."""
from pathlib import Path
import sys,json,math
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d,out=map(Path,sys.argv[sys.argv.index('--')+1:]);results={}
def parse(p):
 v=[];fs=[]
 for l in p.open():
  a=l.split()
  if a[0]=='v':v.append(Vector(tuple(map(float,a[1:]))))
  elif a[0]=='f':fs.append(tuple(int(c.split('/')[0])-1 for c in a[1:]))
 return v,fs,BVHTree.FromPolygons(v,fs,all_triangles=True,epsilon=0)
def ray(obj,x,y,z,dir):
 pt=obj[2].ray_cast(Vector((x,y,z)),Vector((0,0,dir)),.3)[0]
 assert pt is not None;return pt.z
for far in (False,True):
 lod='_LOD1' if far else '';key='Far' if far else 'Near';ob={}
 for p in d.glob('*.obj'):
  if ('_LOD1_' in p.name)==far:ob[p.name.removeprefix('SM_URB_Alderwick').removesuffix(lod+'_007.obj')]=parse(p)
 w,t,c,p=map(ob.get,['SteppedBlindPartition','DrawnReceiverAndLedge','HemmedLiftoutCarrier','FourIsolatedSeats'])
 # Entire rear plane seats on actual continuous wall back. Ray from material cavity interior separately into both.
 rear=[]
 for i in range(7):
  for j in range(7):
   x=.637+.526*i/6;y=.456+.526*j/6
   rear.append((ray(t,x,y,.061,1)-ray(w,x,y,.105,-1))*1000)
 foot=[];upper=[]
 for x in (.615,1.185):
  for y in (.532,.908):
   for dx in (-.003,0,.003):
    for dy in (-.012,-.006,0.,.006,.012):
     xx=x+dx;yy=y+dy
     foot.append((ray(p,xx,yy,.122,-1)-ray(t,xx,yy,.122,-1))*1000)
     upper.append((ray(c,xx,yy,.122,1)-ray(p,xx,yy,.122,1))*1000)
 # Preserve both true sides of a sheet: inside plane minus receiver back and carrier front minus rear.
 centre=(.900,.72)
 xy_actual={'tray_centre_thickness_mm':(ray(t,*centre,.100,-1)-ray(t,*centre,.060,1))*1000,'carrier_face_thickness_mm':(ray(c,*centre,.150,-1)-ray(c,*centre,.113,1))*1000,'empty_void_mm_without_panel':(ray(c,*centre,.114,1)-ray(t,*centre,.115,-1))*1000}
 def mm(x):return [min(x),max(x)]
 result={'back_seat_station_count':len(rear),'back_air_gap_mm':mm(rear),'four_pad_seat_count_per_interface':len(foot),'pad_to_ledge_mm':mm(foot),'carrier_to_pad_mm':mm(upper),'rear_3mm_shift_control_rejects':sum(abs(x+3)>.1 for x in rear),'carrier_3mm_shift_control_rejects':sum(abs(x+3)>.1 for x in upper),'carrier_vs_wall_tri_cross':len(c[2].overlap(w[2])),'carrier_vs_tray_tri_cross':len(c[2].overlap(t[2])),**xy_actual}
 results[key]=result
out.write_text(json.dumps({'asset':'A-INT-007 renewed original, not historical eight files','scope':'actual source triangle intersections and air gaps, no render/native/GPU/score claim','tiers':results},indent=2)+'\n')
print(results)
