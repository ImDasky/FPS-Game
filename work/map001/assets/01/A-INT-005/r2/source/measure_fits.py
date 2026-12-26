"""Fresh geometric receiving test on original Godot 4.8 native arrays, not CAD assumptions.
Run with Blender -b -t 1 --python measure_fits.py -- ACTUAL_NATIVE_CHECKS.
"""
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import hypot,cos,pi
import sys,json,numpy as np
r=Path(sys.argv[sys.argv.index('--')+1])
P=(1.2445,1.008,.262);L,R=1.23,2.337
def read(name):
 j=json.loads((r/(name+'.geometry.json')).read_text());p=j['vertices'];i=j['indices'];return np.unique(np.round(np.array(p),7),axis=0),BVHTree.FromPolygons(p,[(i[k],i[k+2],i[k+1]) for k in range(0,len(i),3)],all_triangles=True)
def intersections(bv,o,v,maximum=3):
 v=Vector(v).normalized();o=Vector(o);out=[]
 for _ in range(maximum):
  hit=bv.ray_cast(o,v,3.);q=hit[0]
  if q is None:break
  out.append(tuple(q));o=q+v*.000002
 return out
def envelope(p):return [float(np.min(p)),float(np.max(p))] if len(p) else []
res={};passed=True;padpass=True
for tier in ['Near','Far']:
 Pwall,wall=read(tier+'-Fixed-BlindServicePartition');Pliner,liner=read(tier+'-Fixed-LinedServiceCabinet');Pfx,fx=read(tier+'-Fixed-FixedServiceHingeSeats');Ple,le=read(tier+'-Door-HungThreeKnuckleLeaves');Ppin,pp=read(tier+'-Fixed-ServiceJournalPins');Pdoor,door=read(tier+'-Door-FoldedServiceLeaf')
 separation=[];thick=[];backing=[]
 for z in [.083,.09,.117,.141,.173,.199,.216,.231,.2365,.241,.245,.248,.2493]:
  for y in [1.115,1.397,1.671,2.041,2.239]:
   for sign in [-1.,1.]:
    q=(1.78,y,z);v=(sign,0.,0.);wi=intersections(wall,q,v);ln=intersections(liner,q,v);assert wi and len(ln)>=2,(tier,z,y)
    separation.append((wi[0][0]-ln[1][0])*sign*1000);thick.append((ln[1][0]-ln[0][0])*sign*1000)
 for x in [1.373,1.684,1.868,2.097,2.224]:
  for y in [1.16,1.47,1.86,2.201]:
   li=intersections(liner,(x,y,1.),(0.,0.,-1.));wa=intersections(wall,(x,y,1.),(0.,0.,-1.));assert len(li)>=2 and wa
   backing.append([1000*(li[0][2]-li[1][2]),1000*(li[1][2]-wa[0][2])])
 # Was the closed liner flange *actually* seated, given the true native wall finish start?
 seat=[];wrong=[];plate_observations=[];moving_seat=[]
 for x in [L-.0028,L-.0015,R+.0015,R+.0028]:
  for y in [1.1,1.22,1.52,1.70,1.83,2.04,2.21]:
   li=intersections(liner,(x,y,1.),(0.,0.,-1.));wa=intersections(wall,(x,y,1.),(0.,0.,-1.));assert len(li)>=2 and wa
   delta=1000*(li[1][2]-wa[0][2]);seat.append(delta);wrong.append(delta+6.)
 for cy in [1.205,2.166]:
  for dy in [-.0268,.0268]:
   for x in [P[0]-.017,P[0]-.014,P[0]-.011,P[0]-.008]:
    for yy in [-.006,0.,.006]:
     y=cy+dy+yy;plate=intersections(fx,(x,y,1.),(0.,0.,-1.));li=intersections(liner,(x,y,1.),(0.,0.,-1.));assert len(plate)>=2 and li
     plate_observations.append(1000*(plate[-1][2]-li[0][2]))
  for x in [P[0]+.013,P[0]+.020,P[0]+.025]:
   for dy in [-.006,0.,.006]:
    h=intersections(le,(x,cy+dy,1.),(0.,0.,-1.));dp=intersections(door,(x,cy+dy,1.),(0.,0.,-1.));assert len(h)>=2 and dp;moving_seat.append(1000*(h[-1][2]-dp[0][2]))
 fits=[]
 for cy in [1.205,2.166]:
  N=28 if tier=='Near' else 12
  j=[]
  for array in [Ppin,Pfx,Ple]:
   rr=np.hypot(array[:,0]-P[0],array[:,2]-P[2]);mask=np.abs(array[:,1]-cy)<.045;j.append(rr[mask])
  shaft=j[0][abs(j[0]-.0029)<.000004];h1=j[1][abs(j[1]-.00325)<.000004];h2=j[2][abs(j[2]-.00325)<.000004]
  safe=(min(h1.min(),h2.min())*cos(pi/N)-shaft.max())*1000
  # The mechanical fit requirement is positive radial clearance and at least two separate axial split collars.
  rr=np.hypot(Ple[:,0]-P[0],Ple[:,2]-P[2]);mm=(abs(Ple[:,1]-cy)<.043)&(rr<.0037);low,high=Ple[mm,1].min(),Ple[mm,1].max()
  fxrr=np.hypot(Pfx[:,0]-P[0],Pfx[:,2]-P[2]);fm=(abs(Pfx[:,1]-cy)<.042)&(fxrr<.0037);fs=Pfx[fm,1];lowgap=(low-fs[fs<cy].max())*1000;higap=(fs[fs>cy].min()-high)*1000
  fits.append({'cy_m':cy,'shaft_vertex_measurements':len(shaft),'fixed_and_moving_bore_vertices':[len(h1),len(h2)],'shaft_max_radius_mm':float(shaft.max()*1000),'bore_min_radius_mm':float(min(h1.min(),h2.min())*1000),'conservative_radial_clearance_any_rotation_mm':float(safe),'deliberate_0_4mm_bigger_pin_margin_mm':float(safe-.4),'axial_play_above_below_mm':[float(lowgap),float(higap)]})
  passed=passed and safe>.21 and safe<.36 and safe-.4<0 and min(lowgap,higap)>1.08
 a={'samples_wall_to_liner':len(separation),'lateral_positive_annular_clearance_mm':envelope(separation),'actual_liner_thickness_across_reveal_mm':envelope(thick),'actual_back_sheet_20_rays_mm':envelope(np.array(backing)[:,0]),'air_between_back_sheet_and_structural_bed_mm':envelope(np.array(backing)[:,1]),'flange_contact_points':len(seat),'flange_z_gap_mm':envelope(seat),'wrong_outward_shift_rejected_mm':envelope(wrong),'fixed_hinge_pad_points':len(plate_observations),'fixed_hinge_pad_signed_gap_mm_negative_penetration':envelope(plate_observations),'moving_hinge_pad_points':len(moving_seat),'moving_hinge_pad_signed_gap_mm':envelope(moving_seat),'pin_and_knuckle_fits':fits}
 passed=passed and min(separation)>2. and min(thick)>1.1 and np.max(abs(np.array(backing)[:,0]-2))<.003 and np.min(np.array(backing)[:,1])>13 and max(abs(np.array(seat)))<.005 and max(abs(np.array(moving_seat)))<.005
 padpass=padpass and max(abs(np.array(plate_observations)))<.01
 res[tier]=a
J={'asset':'A-INT-005','test':'independent actual native mesh BVH physical fitting; no native optics, map or display claim','nonpad_checks_pass':bool(passed),'fixed_pad_contact_pass':bool(padpass),'pass':bool(passed and padpass),'observations':res}
(r/'actual-liner-pins-and-pad-mates.json').write_text(json.dumps(J,indent=2)+'\n');print('PHYSICAL_NATIVE_FIT',J['nonpad_checks_pass'],J['fixed_pad_contact_pass'],json.dumps({t:res[t]['fixed_hinge_pad_signed_gap_mm_negative_penetration'] for t in res}));sys.exit(0 if J['pass'] else 2)
