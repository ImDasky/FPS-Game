"""Original Map001 Briarmere Corner: 90-degree right-angle, eased curvature, 16m snapped endpoints, six real stock bays. No duplicate donor assets; original shared donors pinned."""
from pathlib import Path
import argparse,hashlib,json,struct,numpy as np,math,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'D-ROAD_CURVE-003/r1/source'))
import palmer_curve_reference as donor
from palmer_curve_reference import PINS,ROLES,MATERIALS
from bake_metric_charts import add_charts
L=24.; ADVANCE=16.; RAMP=.125; PEAK=math.pi/2/(1-RAMP)
GRID=np.linspace(0,1,32769)
def theta(u):
 u=np.asarray(u);r=RAMP;k=PEAK
 return np.where(u<r,k*.5*(u-r/np.pi*np.sin(np.pi*u/r)),np.where(u>1-r,np.pi/2-k*.5*(1-u-r/np.pi*np.sin(np.pi*(1-u)/r)),k*(u-r*.5)))
def derivative(u):
 r=RAMP;k=PEAK;return np.where(u<r,k*.5*(1-np.cos(np.pi*u/r)),np.where(u>1-r,k*.5*(1-np.cos(np.pi*(1-u)/r)),k))
def integral(f):
 y=f(theta(GRID));return np.r_[0.,np.cumsum((y[1:]+y[:-1])*.5/(len(GRID)-1))]
X=integral(np.sin);Z=integral(np.cos);ARC=ADVANCE/X[-1]
X=X*ARC;Z=Z*ARC;X[-1]=Z[-1]=ADVANCE
def exact_profile(t):
 u=np.clip(np.asarray(t,dtype=float)/L,0.,1.);xx=np.interp(u,GRID,X);zz=np.interp(u,GRID,Z)
 # Derivatives outside the curved section continue the exact two unmodified straight receiver poses.
 xx=xx+np.maximum(np.asarray(t)-L,0.);zz=zz+np.minimum(np.asarray(t),0.);a=theta(u);turn=np.where((np.asarray(t)>=0)&(np.asarray(t)<=L),derivative(u)/L,0.)
 return xx,zz,a,turn
def planar(x,t):
 adv,z,ang,turn=exact_profile(t);u=x-4
 return 4+adv+u*np.cos(ang),-z+u*np.sin(ang)
def warp(v):
 d=v.copy();u=v[:,0]-4;t=-v[:,2];adv,z,ang,turn=exact_profile(t);c=np.cos(ang);s=np.sin(ang);scale=ARC/L-u*turn;assert min(scale)>.626
 d[:,0],d[:,2]=planar(v[:,0],t)
 d[:,3],d[:,5]=donor.vrot(v[:,3],v[:,5]/scale,c,s);n=d[:,3:6];n/=np.maximum(1.e-15,np.linalg.norm(n,axis=1)[:,None])
 d[:,8],d[:,10]=donor.vrot(v[:,8],v[:,10]*scale,c,s);ta=d[:,8:11];ta-=n*np.sum(ta*n,axis=1)[:,None];ta/=np.maximum(1.e-15,np.linalg.norm(ta,axis=1)[:,None]);d[:,11]=np.sign(d[:,11])
 return d.astype('<f4')
def write(tier,groups,out):
 j={'asset':{'version':'2.0','generator':'Map001 D-ROAD_CURVE-002 Briarmere original eased quarter turn'},'scene':0,'scenes':[{'nodes':list(range(5))}],'nodes':[],'meshes':[],'buffers':[{'byteLength':0}],'bufferViews':[],'accessors':[],'materials':[]}
 chunks=bytearray();names=list(dict.fromkeys(n for ns in MATERIALS.values()for n in ns));j['materials']=[{'name':name}for name in names]
 def acc(a,kind,type_,target,pos=False):
  while len(chunks)%4:chunks.extend(b'\0')
  a=np.ascontiguousarray(a);vi=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':len(chunks),'byteLength':a.nbytes,'target':target});chunks.extend(a.tobytes());o={'bufferView':vi,'componentType':kind,'count':a.shape[0],'type':type_}
  if pos:o.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
  i=len(j['accessors']);j['accessors'].append(o);return i
 for name,parts in groups:
  i=len(j['meshes']);j['nodes'].append({'name':name,'mesh':i});prim=[]
  for ix,(v,f)in enumerate(parts):
   attrs={key:acc(v[:,ls],5126,ty,34962,key=='POSITION')for key,ls,ty in [('POSITION',slice(0,3),'VEC3'),('NORMAL',slice(3,6),'VEC3'),('TEXCOORD_0',slice(6,8),'VEC2'),('TANGENT',slice(8,12),'VEC4'),('TEXCOORD_1',slice(12,14),'VEC2')]}
   ic=f.reshape(-1,1);dt,co=('<u2',5123)if len(v)<65536 else('<u4',5125);prim.append({'attributes':attrs,'indices':acc(ic.astype(dt),co,'SCALAR',34963),'material':names.index(MATERIALS[name][ix]),'mode':4})
  j['meshes'].append({'name':name+'Geometry','primitives':prim})
 while len(chunks)%4:chunks.append(0)
 j['buffers'][0]['byteLength']=len(chunks);jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4);b=struct.pack('<III',0x46546C67,2,28+len(jb)+len(chunks))+struct.pack('<II',len(jb),0x4e4f534a)+jb+struct.pack('<II',len(chunks),0x004e4942)+chunks
 p=out/('BriarmereQuarter-'+tier+'.glb');p.write_bytes(b);return [len(b),hashlib.sha256(b).hexdigest()]
def main():
 a=argparse.ArgumentParser();a.add_argument('--foundation',required=True,type=Path);a.add_argument('--out',required=True,type=Path);k=a.parse_args();k.out.mkdir(exist_ok=True,parents=True)
 stages=np.linspace(0,L,24001);xx,zz,angle,turn=exact_profile(stages);reg={'asset_id':'D-ROAD_CURVE-002','name':'Briarmere Corner','manifest_semantics':'Original grid-fitting quarter corner, one 90-degree right turn, eased curvature at straight receiver joints, not lower-yaw Palmer or parallel Wiltrow shift, one baseline slot.','source_six_bay_m':L,'true_center_arc_length_m':ARC,'grid_end_centers_xz':[[4,0],[20,-16]],'terminal_heading_degrees':[float(np.degrees(angle[0])),float(np.degrees(angle[-1]))],'terminal_curvature':[float(turn[0]),float(turn[-1])],'peak_curvature_per_m':float(max(turn)/(ARC/L)),'minimum_frame_jacobian':float((ARC/L-6*turn).min()),'maximum_frame_jacobian':float((ARC/L+6*turn).max()),'expected_road_width_m':8,'expected_joint_width_m':12,'original_donor_sha256':PINS,'shared_helper_root':'D-ROAD_CURVE-003/r1/source (exact ordinary source dependencies, no duplicate donors)','tiers':{}}
 for tier,steps in [('Near',24),('Far',8)]:
  roles=[];stats={}
  for name,asset,side in ROLES:
   src=donor.read(k.foundation/(asset+'-'+tier+'.glb'));parts=[];rows=[]
   for raw,face in src:
    pre,fi,sk=donor.subd(donor.prep(raw,side,steps),face,steps);P=[];F=[]
    for seg in range(6):
     a=pre.copy();a[:,2]-=4.*seg;P.append(a);F.append(fi+len(pre)*seg)
    p=np.concatenate(P);f=np.concatenate(F);d=warp(p);parts.append([p,d,f])
    rows.append({'exact_donor_input_triangles_per_bay':len(face),'actual_six_bays_triangles':len(f),'actual_shared_source_positions':len(p),'zero_cut_caps_per_bay':sk['zero_cut_caps'],'bounds_m':[d[:,:3].min(axis=0).tolist(),d[:,:3].max(axis=0).tolist()],'max_unit_normal_error':float(abs(np.linalg.norm(d[:,3:6],axis=1)-1).max()),'max_tangent_normal_dot':float(abs(np.sum(d[:,3:6]*d[:,8:11],axis=1)).max())})
   parts,chart=add_charts(parts);stats[name]={'surfaces':rows,'uv2':chart};roles.append([name,parts]);print(tier,name,sum(x['actual_six_bays_triangles']for x in rows),flush=True)
  stats['glb_bytes_and_sha256']=write(tier,roles,k.out);reg['tiers'][tier]=stats
 (k.out/'geometry-register.json').write_text(json.dumps(reg,indent=2)+'\n')
if __name__=='__main__':main()
