"""One original skew full-width T source, two actual rounded stock-mesh flanks and concave height-sampled road, stock west/terminal path instances not duplicated as production GLBs."""
import sys,math,hashlib,json,struct
from pathlib import Path
import numpy as np
from PIL import Image
from redmarsh_layout import *
import warnings
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'D-ROAD_CURVE-003/r1/source'))
import palmer_curve_reference as donor
from bake_metric_charts import add_charts
base,out=map(Path,sys.argv[1:3]);out.mkdir(exist_ok=True,parents=True);p=base/'textures/TEX_URB_Asphalt_Dry_001_HeightSource16.png';b=p.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()=='d54dd22898dad16420a280b9b991dbe7f2e34e08'
phot=np.asarray(Image.open(p),float)/65535.;mean=phot.mean()
def height(x,z):
 X=(x*.4%1)*2048-.5;Y=(z*.4%1)*2048-.5;i=np.floor(X).astype(int);j=np.floor(Y).astype(int);u=X-i;v=Y-j
 return ((1-v)*((1-u)*phot[j%2048,i%2048]+u*phot[j%2048,(i+1)%2048])+v*((1-u)*phot[(j+1)%2048,i%2048]+u*phot[(j+1)%2048,(i+1)%2048])-mean)*.005
def side(chain,tier,bays):
 roles=[];front=[];records=[]
 for asset,role,bed in [('D-CURB-001','Limestone','CurbJoint'),('D-SIDEWALK-001','CastSlab','WalkJoint')]:
  data=[];stats=[]
  for pm,(raw,face)in enumerate(donor.read(base/(asset+'-'+tier+'.glb'))):
   pre0,ix,skip=donor.subd(raw,face,24 if tier=='Near'else 12)
   pre=np.concatenate([pre0+np.array([0.,0.,-4.*k,0,0,0,0,0,0,0,0,0])for k in range(bays)]);ff=np.concatenate([ix+len(pre0)*k for k in range(bays)]);q=pre[:,0];length=4.*bays;scale0=chain.total/length;ss=-pre[:,2]*scale0
   xyz=chain.pose(q,pre[:,1],ss);pc,t,n,arc=chain.frame(ss);speed=scale0*(1.-q/chain.R*arc);assert min(speed)>.2
   u=np.column_stack((n[:,0],np.zeros(len(q)),n[:,1]));y=np.zeros_like(u);y[:,1]=1;v=np.column_stack((-t[:,0]*speed,np.zeros(len(q)),-t[:,1]*speed));J=np.stack((u,y,v),axis=-1);det=np.linalg.det(J);assert np.min(abs(det))>.20
   src_n=pre[:,3:6].copy();src_t=pre[:,8:11].copy();face_p=pre[ff][:,:,:3];face_e=face_p[:,1]-face_p[:,0];face_f=face_p[:,2]-face_p[:,0];face_n=np.cross(face_e,face_f);first=np.full(len(pre),-1,dtype=int)
   for row,face_ix in enumerate(ff):
    for idx in face_ix:
     if first[idx]<0:first[idx]=row
   used=np.unique(ff);bad_n=np.where((np.linalg.norm(src_n,axis=1)<1e-9)&(first>=0))[0]
   # Repair actual zero interpolated donor normals using actual adjacent source triangle, not generated random normal.
   for k in bad_n:src_n[k]=face_n[first[k]]
   nn=np.linalg.solve(np.swapaxes(J,1,2),src_n[:,:,None])[:,:,0];nn/=np.maximum(np.linalg.norm(nn,axis=1),1.e-15)[:,None]
   tt=np.einsum('nij,nj->ni',J,src_t);tt-=nn*np.sum(nn*tt,axis=1)[:,None];bad_t=np.where((np.linalg.norm(tt,axis=1)<1.e-9)&(first>=0))[0]
   for k in bad_t:
    z=first[k];coords=pre[ff[z]][:,6:8];du=coords[1]-coords[0];dv=coords[2]-coords[0];detuv=du[0]*dv[1]-du[1]*dv[0];vec=(face_e[z]*dv[1]-face_f[z]*du[1])/detuv if abs(detuv)>1e-12 else face_e[z]
    nvec=J[k]@vec;nvec-=nn[k]*np.dot(nn[k],nvec)
    if np.linalg.norm(nvec)<1e-9:nvec=np.cross(nn[k],np.array([0.,1.,0.] if abs(nn[k,1])<.9 else[1.,0.,0.]))
    tt[k]=nvec
   tt/=np.maximum(np.linalg.norm(tt,axis=1),1.e-15)[:,None];assert np.min(np.linalg.norm(nn[used],axis=1))>.9999 and np.min(np.linalg.norm(tt[used],axis=1))>.9999

   prod=pre.copy();prod[:,:3]=xyz;prod[:,3:6]=nn;prod[:,8:11]=tt;prod[:,11]*=np.sign(det)
   if chain.side<0:ff=ff[:,[0,2,1]]
   if asset=='D-CURB-001':front.extend(ss[abs(q)<1.e-7].tolist())
   data.append((pre,prod,ff));stats.append({'actual_stock_source_triangles':len(face),'actual_emitted_triangles':len(ff),'actual_min_abs_frame_determinant':float(min(abs(det))),'source_bays':bays,'actual_zero_interpolated_normals_repaired_from_adjacent_original_triangle':len(bad_n),'actual_degenerate_tangents_repaired_from_adjacent_original_UV_triangle':len(bad_t),'measured_unit_normal_error':float(abs(np.linalg.norm(nn[used],axis=1)-1).max())})
  mapped,uv=add_charts(data);parts=[(name,v,f)for name,(v,f)in zip([role,bed],mapped)];roles.append((asset,parts));records.append({'asset':asset,'source_bays':bays,'surfaces':stats,'actual_metric_UV2':uv})
 stations=np.unique(np.round(np.clip(np.r_[0.,chain.total,front],0,chain.total),8))
 return roles,chain.xz(0,stations),records
def cross(a,b,c):
 q=b-a;w=c-a;return q[0]*w[1]-q[1]*w[0]
def signed_area(v):return .5*float(np.sum(v[:,0]*np.roll(v[:,1],-1)-v[:,1]*np.roll(v[:,0],-1)))
def simplified(points):
 pts=[]
 for v in points:
  if not pts or np.linalg.norm(v-pts[-1])>2e-4:pts.append(v)
 if np.linalg.norm(pts[0]-pts[-1])<1e-8:pts.pop()
 while True:
  new=[]
  for k,p in enumerate(pts):
   a=pts[k-1];b=pts[(k+1)%len(pts)]
   if np.linalg.norm(b-a)>1e-10 and abs(cross(a,p,b))/np.linalg.norm(b-a)<1e-8 and (p-a)@(b-p)>=-1e-10:continue
   new.append(p)
  if len(new)==len(pts):break
  pts=new
 a=np.array(pts);assert signed_area(a)<0
 return a
def ear_clip(v):
 ids=list(range(len(v)));out=[]
 while len(ids)>3:
  ix=np.array(ids);P=v[ix];candidates=[]
  for j,k in enumerate(ids):
   a=ids[j-1];b=ids[(j+1)%len(ids)];ar=float(cross(v[a],v[k],v[b]))
   if ar<-1.e-11:candidates.append((ar,j,a,k,b))
  ok=False
  for _,j,a,k,b in sorted(candidates):
   aa,bb,cc=v[[a,k,b]];q=P[(ix!=a)&(ix!=k)&(ix!=b)]
   def side(x,y):return (y[0]-x[0])*(q[:,1]-x[1])-(y[1]-x[1])*(q[:,0]-x[0])
   inside=(side(aa,bb)<=1e-10)&(side(bb,cc)<=1e-10)&(side(cc,aa)<=1e-10)
   if inside.any():continue
   out.append([a,k,b]);del ids[j];ok=True;break
  if not ok:raise ValueError(('no nondegenerate ear',len(ids)))
 out.append(ids);f=np.array(out,int);pp=v[f];q=pp[:,1]-pp[:,0];t=pp[:,2]-pp[:,0];ar=q[:,0]*t[:,1]-q[:,1]*t[:,0]
 assert np.max(ar)<-1e-12 and abs(.5*np.sum(ar)-signed_area(v))<1e-6
 return f
def clip(poly,a,b):
 if not poly:return []
 q=[];e=b-a
 for u,v in zip(poly,poly[1:]+poly[:1]):
  du=e[0]*(u[1]-a[1])-e[1]*(u[0]-a[0]);dv=e[0]*(v[1]-a[1])-e[1]*(v[0]-a[0]);iu=du<=1e-10;iv=dv<=1e-10
  if iu:q.append(u)
  if iu!=iv and abs(du-dv)>1e-18:q.append(u+du/(du-dv)*(v-u))
 return q
def in_poly(q,v):
 x=q[:,0];z=q[:,1];inside=np.zeros(len(q),bool);distance=np.full(len(q),100.)
 for a,b in zip(v,np.roll(v,-1,axis=0)):
  if abs(b[1]-a[1])>1.e-12:
   x_at=a[0]+(z-a[1])*(b[0]-a[0])/(b[1]-a[1]);inside^=((a[1]>z)!=(b[1]>z))&(x<x_at)
  e=b-a;u=np.clip((q-a)@e/(e@e),0.,1.);distance=np.minimum(distance,np.linalg.norm(q-a-u[:,None]*e,axis=1))
 return inside,distance
def road(v,ear,tier):
 from scipy.spatial import Delaunay
 # Exact same boundary geometry: insert collinear constraint subsegments on long true terminal/straight port/road edges. Delaunay is verified against EVERY resulting edge, not a mere centroid mask.
 original=v.copy();segments=[]
 for a,b in zip(original,np.roll(original,-1,axis=0)):
  n=max(1,int(np.ceil(np.linalg.norm(b-a)/.10)))
  segments.extend(a+(b-a)*(k/n)for k in range(n))
 v=np.asarray(segments,float);assert abs(signed_area(v)-signed_area(original))<1.e-7
 step=.125 if tier=='Near'else .333333;lo=v.min(axis=0);hi=v.max(axis=0);X=np.unique(np.round(np.r_[np.arange(lo[0],hi[0],step),hi[0],np.linspace(6.0,6.4,21)if tier=='Near'else [lo[0]]],7));Z=np.unique(np.round(np.r_[np.arange(lo[1],hi[1],step),hi[1],np.linspace(-7.3,-6.9,21)if tier=='Near'else [lo[1]]],7))
 xx,zz=np.meshgrid(X,Z);q=np.column_stack((xx.ravel(),zz.ravel()));inside,dist=in_poly(q,v);grid=q[inside&(dist>.001)];pts=np.vstack((v,grid));assert len(np.unique(np.round(pts,8),axis=0))==len(pts)
 f=Delaunay(pts).simplices.copy();m,d=in_poly(pts[f].mean(axis=1),v);f=f[m]
 pp=pts[f];u=pp[:,1]-pp[:,0];w=pp[:,2]-pp[:,0];ar=u[:,0]*w[:,1]-u[:,1]*w[:,0];flip=ar>0;f[flip]=f[flip][:,[0,2,1]]
 # Strict actual constrained-boundary verification: every actual road boundary edge must match one exact polygon segment. No missing or exterior road triangles may hide behind material.
 edges=np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1);e,c=np.unique(edges,axis=0,return_counts=True);actual={tuple(x)for x in e[c==1]};expected={tuple(sorted((k,(k+1)%len(v))))for k in range(len(v))};assert np.max(c)<=2
 assert actual==expected,('actual Delaunay boundary not constrained',len(actual-expected),len(expected-actual),list(actual-expected)[:8],list(expected-actual)[:8])
 assert min(abs(ar))>5e-11,('tiny source road triangle',min(abs(ar)))
 assert len(np.unique(f))==len(pts);x,z=pts.T
 # True photographed source relief fades to exact 0 datum on all real terminal and curb borders. Physical height, no noise.
 dist=np.full(len(pts),100.)
 for a,b in zip(v,np.roll(v,-1,axis=0)):
  e=b-a;q=pts-a;u=np.clip(q@e/(e@e),0.,1.);dist=np.minimum(dist,np.linalg.norm(q-u[:,None]*e,axis=1))
 fade=np.clip(dist/.14,0.,1.);Y=height(x,z)*fade*fade*(3-2*fade)
 pos=np.column_stack((x,Y,z));p3=pos[f];ar=np.cross(p3[:,1]-p3[:,0],p3[:,2]-p3[:,0]);assert min(np.linalg.norm(ar,axis=1))>1e-12
 no=np.zeros_like(pos)
 for k in range(3):np.add.at(no,f[:,k],ar)
 no/=np.maximum(np.linalg.norm(no,axis=1),1e-18)[:,None];t=np.tile([1.,0,0],(len(pos),1));t-=no*np.sum(t*no,axis=1)[:,None];t/=np.maximum(np.linalg.norm(t,axis=1),1e-18)[:,None]
 raw=np.hstack([pos,no,np.column_stack((x*.4,z*.4)),t,-np.ones((len(pos),1))])
 # One actual nonoverlapping planar road UV2 chart (road top is single height surface); no tiny chart splitting. True metric XZ scale and edge margin.
 pad=.012;ext=np.ptp(pts,axis=0);size=float(max(ext)+2*pad);uv2=((pts-pts.min(0)+pad)/size).astype(np.float32);rr=np.hstack((raw,uv2)).astype('<f4');ff=f.astype('<u4')
 a=uv2[ff[:,1]]-uv2[ff[:,0]];b=uv2[ff[:,2]]-uv2[ff[:,0]];ua=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);assert min(ua)>0,('zero actual UV2',min(ua),sum(ua==0))
 u=pts[f[:,1]]-pts[f[:,0]];w=pts[f[:,2]]-pts[f[:,0]];area=-.5*np.sum(u[:,0]*w[:,1]-u[:,1]*w[:,0]);assert abs(area+signed_area(v))<.00002,(area,signed_area(v))
 ch={'one_planar_actual_metric_lightmap_chart':True,'minimum_UV2_triangle_double_area':float(min(ua)),'atlas_metric_size_m':size}
 return [('Asphalt',rr,ff)],{'actual_physical_plan_area_m2':area,'actual_polygon_area_m2':-signed_area(v),'road_source_photo_Y_minmax_m':[float(Y.min()),float(Y.max())],'actual_grid_axes':[len(X),len(Z)],'actual_constraint_edges':len(v),'actual_unexpected_boundary_edges':0,'actual_exact_boundary_points':v.tolist(),'UV2':ch}
def write(path,objects):
 j={'asset':{'version':'2.0','generator':'Original Redmarsh Oblique T D-INTERSECTION-004'},'buffers':[{}],'bufferViews':[],'accessors':[],'nodes':[],'meshes':[],'materials':[],'scenes':[{'nodes':[]}],'scene':0};B=bytearray();ids={}
 def acc(a,ctype,typ,target,position=False):
  a=np.ascontiguousarray(a);off=len(B);B.extend(a.tobytes());B.extend(b'\0'*((-len(B))%4));bi=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':a.nbytes,'target':target});o={'bufferView':bi,'componentType':ctype,'count':a.shape[0],'type':typ}
  if position:o.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  ix=len(j['accessors']);j['accessors'].append(o);return ix
 for n,parts in objects:
  k=len(j['nodes']);j['nodes'].append({'name':n,'mesh':k});j['scenes'][0]['nodes'].append(k);pr=[]
  for role,v,f in parts:
   if role not in ids:ids[role]=len(j['materials']);j['materials'].append({'name':role})
   a={key:acc(v[:,sl].astype('<f4'),5126,typ,34962,key=='POSITION')for key,sl,typ in [('POSITION',slice(0,3),'VEC3'),('NORMAL',slice(3,6),'VEC3'),('TEXCOORD_0',slice(6,8),'VEC2'),('TANGENT',slice(8,12),'VEC4'),('TEXCOORD_1',slice(12,14),'VEC2')]};dt,co=('<u2',5123)if len(v)<65536 else('<u4',5125);pr.append({'attributes':a,'indices':acc(f.reshape(-1,1).astype(dt),co,'SCALAR',34963),'material':ids[role],'mode':4})
  j['meshes'].append({'name':n+' actual geometry','primitives':pr})
 j['buffers'][0]['byteLength']=len(B);js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);path.write_bytes(struct.pack('<III',0x46546c67,2,28+len(js)+len(B))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(B),b'BIN\0')+B)
 return {'actual_source_file_bytes':path.stat().st_size,'actual_source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'actual_native_triangles_by_role':{key:sum(len(f)for _,_,f in parts)for key,parts in objects}}
reg={'asset_id':'D-INTERSECTION-004','name':'Redmarsh Oblique T','scope':'Original asymmetric full-width level skew 70-degree east branch, not Calver centered perpendicular T, Wrenwick narrow alley or Henshaw four-way. Three exact standard 8m+2m stock ports; west straight unchanged native stock curb/walk instances (not copied into new native geometry).','exact_Godot_ports':PORTS,'side_port_native_yaw_degrees':-70.,'north_rounded_return':NORTH.stats(),'south_rounded_return':SOUTH.stats(),'actual_source_height_Git_blob':'d54dd22898dad16420a280b9b991dbe7f2e34e08','actual_source_height_sha256':hashlib.sha256(b).hexdigest(),'existing_true_stock_source_glb_sha':donor.PINS,'tiers':{}}
for T in ['Near','Far']:
 print(T,'curb source',flush=True);north,nb,nreg=side(NORTH,T,3);south,sb,sreg=side(SOUTH,T,2)
 v=simplified(np.vstack(([0.,0.],nb,sb[::-1],[0.,-16.])));ear=ear_clip(v);print(T,'curved road footprint boundary',len(v),'area',-signed_area(v),flush=True)
 roadparts,proof=road(v,ear,T);objs=[('StreetAsphalt',roadparts),('NorthCurb',north[0][1]),('NorthWalk',north[1][1]),('SouthCurb',south[0][1]),('SouthWalk',south[1][1])]
 reg['tiers'][T]={'native':write(out/('RedmarshOblique-'+T+'.glb'),objs),'actual_road_geometry':proof,'actual_road_boundary_xz':v.tolist(),'actual_closed_road_ear_triangles':ear.tolist(),'actual_north_source':nreg,'actual_south_source':sreg}
 print(T,reg['tiers'][T]['native'],flush=True)
(out/'Redmarsh-physical-register.json').write_text(json.dumps(reg,indent=2)+'\n')
