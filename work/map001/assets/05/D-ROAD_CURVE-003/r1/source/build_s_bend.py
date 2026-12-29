"""Original D-ROAD_CURVE-003 / Wiltrow Offset. Physically model opposite-signed shallow road curvature while keeping both terminal headings and curvature level and parallel. Genuine donor street meshes, metric UV2, no fake texture relief."""
from pathlib import Path
import argparse,hashlib,json,numpy as np,math
import palmer_curve_reference as donor
from palmer_curve_reference import PINS,ROLES,MATERIALS
from bake_metric_charts import add_charts
L=12.;SHIFT=1.
def exact_profile(t):
 u=np.asarray(t,dtype=float)/L
 advance=SHIFT*(10*u**3-15*u**4+6*u**5)
 slope=SHIFT*(30*u*u-60*u**3+30*u**4)/L
 second=SHIFT*(60*u-180*u*u+120*u**3)/L**2
 ang=np.arctan(slope);speed=np.sqrt(1+slope*slope);turn=second/(1+slope*slope)
 return advance,ang,speed,turn
def planar(x,t):
 u=x-4;advance,ang,speed,turn=exact_profile(t);c=np.cos(ang);s=np.sin(ang)
 return 4+advance+u*c, -t+u*s
def warp(v):
 d=v.copy();u=v[:,0]-4;t=-v[:,2];adv,ang,speed,turn=exact_profile(t);c=np.cos(ang);s=np.sin(ang)
 scale=speed-u*turn;assert min(scale)>.65
 d[:,0],d[:,2]=planar(v[:,0],t)
 d[:,3],d[:,5]=donor.vrot(v[:,3],v[:,5]/scale,c,s);n=d[:,3:6];n/=np.maximum(1.e-15,np.linalg.norm(n,axis=1)[:,None])
 d[:,8],d[:,10]=donor.vrot(v[:,8],v[:,10]*scale,c,s);tangent=d[:,8:11];tangent-=n*np.sum(tangent*n,axis=1)[:,None];tangent/=np.maximum(1.e-15,np.linalg.norm(tangent,axis=1)[:,None]);d[:,11]=np.sign(d[:,11])
 return d.astype('<f4')
def main():
 a=argparse.ArgumentParser();a.add_argument('--foundation',required=True,type=Path);a.add_argument('--out',required=True,type=Path);k=a.parse_args();k.out.mkdir(exist_ok=True,parents=True)
 stages=np.linspace(0,L,12001);adv,ang,speed,turn=exact_profile(stages);reg={'asset_id':'D-ROAD_CURVE-003','name':'Wiltrow Offset','manifest_semantics':'One original 12m long, +1m shallow offset S-bend, two equal straight level portal poses, opposed curvature, not Palmer 4m single yaw or Darrow broad arc. Street supports standard 8m carriageway and 2m flanks.','longitudinal_advance_m':L,'lateral_shift_m':SHIFT,'grid_end_centers_xz':[[4,0],[5,-12]],'terminal_heading_degrees':[float(np.degrees(ang[0])),float(np.degrees(ang[-1]))],'terminal_curvature':[float(turn[0]),float(turn[-1])],'peak_heading_degree':float(np.max(np.degrees(ang))),'signed_curvature_minmax':list(map(float,[np.min(turn/speed),np.max(turn/speed)])),'minimum_frame_jacobian':float(min((speed-6*abs(turn)).min(),1.)),'expected_road_width_m':8,'expected_joint_width_m':12,'original_donor_sha256':PINS,'tiers':{}}
 for tier,steps in [('Near',32),('Far',12)]:
  roles=[];stats={}
  for name,asset,side in ROLES:
   src=donor.read(k.foundation/(asset+'-'+tier+'.glb'));parts=[];rows=[]
   for raw,face in src:
    pre,fi,sk=donor.subd(donor.prep(raw,side,steps),face,steps);P=[];F=[]
    # Three actual 4m bays have the same original stock module bodies, but each original longitudinal station is truly warped into this S-bend.
    for seg in range(3):
     a=pre.copy();a[:,2]-=4.*seg;P.append(a);F.append(fi+len(pre)*seg)
    p=np.concatenate(P);f=np.concatenate(F);d=warp(p)
    parts.append([p,d,f]);rows.append({'exact_donor_input_triangles_per_bay':len(face),'actual_three_bays_triangles':len(f),'actual_shared_source_positions':len(p),'zero_cut_fans_per_bay':sk['zero_cut_caps'],'bounds_m':[d[:,:3].min(axis=0).tolist(),d[:,:3].max(axis=0).tolist()],'max_unit_normal_error':float(abs(np.linalg.norm(d[:,3:6],axis=1)-1).max()),'max_tangent_normal_dot':float(abs(np.sum(d[:,3:6]*d[:,8:11],axis=1)).max())})
   parts,chart=add_charts(parts);stats[name]={'surfaces':rows,'uv2':chart};roles.append([name,parts]);print(tier,name,sum(x['actual_three_bays_triangles']for x in rows),flush=True)
  stats['glb_bytes_and_sha256']=donor.write(tier,roles,k.out);reg['tiers'][tier]=stats
 (k.out/'geometry-register.json').write_text(json.dumps(reg,indent=2)+'\n')
if __name__=='__main__':main()
