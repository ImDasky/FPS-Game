"""Independent mesh-only seating tests. Reads ordinary OBJ triangles and the R2 design contract, never imports the producing geometry code."""
from pathlib import Path
import math,json,sys,hashlib
import numpy as np
BASE,OUT=map(Path,sys.argv[1:3]);OUT.parent.mkdir(exist_ok=True,parents=True)
def native(f):
 v=[];faces={};label=None
 for line in f.open():
  q=line.split()
  if not q:continue
  if q[0]=='v':v.append([float(n)*1000 for n in q[1:4]])
  elif q[:2]==['#','component']:label=q[2];faces[label]=[]
  elif q[0]=='f':faces[label].append([int(n.split('/')[0])-1 for n in q[1:]])
 vv=np.array(v);return {k:vv[np.asarray(fs)]for k,fs in faces.items()}
def ray(T,O,d):
 orig=np.asarray(O);d=np.asarray(d);u=T[:,1]-T[:,0];v=T[:,2]-T[:,0];h=np.cross(d,v);a=np.einsum('ij,ij->i',u,h);ok=abs(a)>1e-9;inv=np.zeros_like(a);inv[ok]=1/a[ok];s=orig-T[:,0];s1=inv*np.einsum('ij,ij->i',s,h);q=np.cross(s,u);s2=inv*(q@d);ts=inv*np.einsum('ij,ij->i',v,q);good=ok&(s1>=-1e-7)&(s2>=-1e-7)&(s1+s2<=1.0000001)&(ts>=-1.e-5)
 vals=np.sort(ts[good]);return vals[np.r_[True,np.diff(vals)>1.e-5]] if len(vals) else np.zeros(0)
def radialbasis(i):
 g=.18+i*math.tau/3;return np.array([math.cos(g),0,math.sin(g)]),np.array([-math.sin(g),0,math.cos(g)])
Y=np.array([0,1,0]);rng=np.random.default_rng(87) 
def stat(x):return [round(float(np.min(x)),6),round(float(np.max(x)),6)]
def check_tier(level):
 groups={}
 for m in ['tray','frame','zinc','rubber']:
  groups.update(native(BASE/f'SM_Tressa_R2_{m}_{level}.obj'))
 assert len(groups)==25
 tray=groups['spun_top_with_double_sided_rolled_return'];sg=[];skin=[];holes=[];mm=[];foot=[];bear=[];crown=[];out_bore=[];fastener=[];headlift=[];under=[]
 for i in range(81):
  a=(i+.193)*math.tau/81.;rad=np.array([math.cos(a),0,math.sin(a)]);rr=ray(tray,[0,496.22,0],rad);rr2=ray(tray,[0,500.65,0],rad)
  assert len(rr)==4 and len(rr2)==2,(level,'hem',rr,rr2)
  sg.append(rr[2]-rr[1]);skin.extend([rr[1]-rr[0],rr[3]-rr[2]])
 for i in range(3):
  R,T=radialbasis(i);loc=lambda r,y,t:R*r+Y*y+T*t
  leg=groups[f'continuous_bent_tubular_leg_{i+1}'];coll=groups[f'formed_bearing_collar_{i+1}'];shoe=groups[f'pressed_rubber_foot_{i+1}']
  for j in range(31):
   a=(j+.167)*math.tau/31.;D=T*math.cos(a)+Y*math.sin(a);axis=loc(128,487.1,0);tube=ray(leg,axis,D);ring=ray(coll,axis,D);assert len(tube)==2 and len(ring)==2
   out_bore.append(ring[0]-tube[1])
  for dr in [-7,0,7]:
   for dt in [-4,0,4]:
    origin=loc(128+dr,452,dt);upper=ray(coll,origin,Y);sheet=ray(tray,origin,Y);assert len(upper)>=2 and len(sheet)>=2;bear.append(sheet.min()-upper.max())
  for j in range(19):
   a=(j+.407)*math.tau/19.;origin=loc(217+5.3*math.cos(a),-4,13+5.3*math.sin(a));hs=ray(shoe,origin,Y);assert len(hs)>=2;foot.append(hs[0]-4)
  for sgn,nm in [(-1,'L'),(1,'R')]:
   screw=groups['recessed_captive_head_'+str(i+1)+'_'+nm];ear=groups['welded_countersunk_ear_'+str(i+1)+'_'+nm]
   center=loc(128,490,sgn*20.7);s0=ray(screw,center,Y);s1=ray(screw,center+T*2.7,Y);top=ray(tray,center,Y);assert len(s0)>=2 and len(s1)>=2 and len(top)>=2;holes.append(s0.min()-s1.min());under.append(top.min()-s0.max())
   # Check a real annular seat, not merely whether the head sits somewhere inside the hole.
   # At 500.58mm each radial ray must find the section of the screw and actual counterseat wall.
   for j in range(23):
    a=(j+.183)*math.tau/23.;d=T*math.cos(a)+R*math.sin(a);point=loc(128,500.58,sgn*20.7);f=ray(screw,point,d);e=ray(ear,point,d);assert len(f)>=1 and len(e)>=2
    fastener.append(e[0]-f[-1])
 for x,z in [[0,80],[48,30],[-108,34],[93,160]]:
  q=ray(tray,[x,490,z],Y);assert len(q)==2;crown.append(q[1]-q[0])
 return {'native_parts':len(groups),'hem_void_mm':stat(sg),'hem_wall_mm':stat(skin),'hem_rays':len(sg),'return_absent_further_up':len(sg),'top_sheet_thickness_mm':stat(crown),'screw_socket_depth_mm':stat(holes),'all_six_under_top_mm':stat(under),'three_foot_station_y_mm':stat(foot),'feet_grade_stations':len(foot),'collars_meet_underside_mm':stat(bear),'collar_seat_stations':len(bear),'tube_in_real_sleeve_bore_radial_clearance_mm':stat(out_bore),'bearing_radial_rays':len(out_bore),'ear_to_head_real_angular_seat_gap_mm':stat(fastener),'screw_seat_radial_rays':len(fastener),'checks':{'four_crossings_prove_hem_void':len(sg)==81 and min(sg)>2.6 and max(sg)<2.75,'all_feet_near_zero':np.max(np.abs(foot))<.01,'support_heads_touch_top':np.max(np.abs(bear))<.08,'actual_six_recesses':min(holes)>1.9 and min(under)>=0,'no_fabricated_fit':min(out_bore)>-.075 and max(out_bore)<.70,'countersink_receives_head':np.max(np.abs(fastener))<.105,'known_lift_rejected':min(foot)+6>5.9}}
results={lab:check_tier(lab)for lab in ['Near','Far']};out={'scope':'Independent literal exported meshes, new recovery not original Tressa. Each near/far head-to-seat section tested; a floating look-alike fails.','results':results,'passed':all(all(v['checks'].values())for v in results.values())};OUT.write_text(json.dumps(out,indent=2,default=lambda v:v.item())+'\n');print({k:(j['hem_void_mm'],j['ear_to_head_real_angular_seat_gap_mm'],j['tube_in_real_sleeve_bore_radial_clearance_mm'],[k for k,v in j['checks'].items()if not v])for k,j in results.items()});sys.exit(0 if out['passed'] else 4)
