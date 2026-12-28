"""D-ROAD-004 Hollis, a fictional in-game utility repair bay. An original dual-receiver patch on the exact existing R4 road. Dimensions in meters, +Y up, -Z forward. No real civil-engineering specification."""
from pathlib import Path
import argparse,hashlib,struct,json,math,collections
import numpy as np
from PIL import Image
from scipy.spatial import Delaunay,cKDTree
from scipy.ndimage import map_coordinates,gaussian_filter
from bake_metric_charts import add_charts
A=np.asarray; BOUNDS=(4.2,6.6,1.,2.8)
LIDS=[('Rect',4.79,2.05,.62,.90,.052,False),('Square',6.02,1.65,.48,.50,.087,True)]
PINS={'Near':'a4320230e323d5580c97fc4167abca3a55bd941282fc0f79c97b864aa2b2e98c','Far':'7532b0021cd550c4bd0a33b5c48a186ce62def0fc7c45edf245a9330195ffcf6','disp':'abc05dc9fb007d0aac92f8b785b7d24082ceda117e193a80570e134befaedd1e'}
MATS={'Asphalt':(.116,.111,.1,0.,.87),'AsphaltDetail':(.116,.111,.1,0.,.87),'RepairAggregate':(.106,.101,.092,0.,.86),'WeatheredTread':(.22,.18,.136,.54,.72),'FoldedRim':(.137,.151,.145,.72,.65)}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);start=28+n
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];dim={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']];return np.frombuffer(b,dtype=dt,count=a['count']*dim,offset=start+v['byteOffset']+a.get('byteOffset',0)).reshape(-1,dim)
 return [(np.hstack([acc(m['attributes'][k])for k in ['POSITION','NORMAL','TEXCOORD_0','TANGENT']]).astype(float),acc(m['indices']).reshape(-1,3).astype(int))for m in j['meshes'][0]['primitives']]
def topxyz(uv,y):
 uv=A(uv);return np.c_[uv[:,0],np.broadcast_to(y,(len(uv),)),-uv[:,1]]
def ring(a,off,step):
 _,cx,ct,w,d,r,_=a; h,k=w/2+off,d/2+off;rr=r+off
 # Corner centres do not move when offset changes, leaving a constant-width formed rim.
 cr=np.array([[h-rr,k-rr],[-h+rr,k-rr],[-h+rr,-k+rr],[h-rr,-k+rr]])
 # use reference dimensions for sample counts, invariant across matching ring offsets
 m=max(2,math.ceil((math.pi/2)*(r+.04)/step));straight=[math.ceil((w-2*r)/step),math.ceil((d-2*r)/step)]*2;p=[];mod=[]
 for j,c in enumerate(cr):
  alpha=math.pi*j/2;angles=alpha+np.arange(m+1)*math.pi/(2*m);kpts=c+rr*np.column_stack([np.cos(angles),np.sin(angles)])
  p.extend(kpts);end=kpts[-1];nxt=cr[(j+1)%4]+rr*np.array([np.cos(alpha+math.pi/2),np.sin(alpha+math.pi/2)])
  for i in range(1,straight[j]):p.append(end+(nxt-end)*(i/straight[j]))
 q=np.asarray(p)+[cx,ct];assert (np.abs(np.linalg.norm(np.roll(q,-1,axis=0)-q,axis=1))).min()>1e-7
 return q
def dist(a,q):
 _,cx,ct,w,d,r,_=a;n=np.abs(A(q)-[cx,ct])-[w/2-r,d/2-r];return np.linalg.norm(np.maximum(n,0),axis=1)+np.minimum(np.maximum(n[:,0],n[:,1]),0)-r
def orient(q,f):
 f=f.copy();t=q[f];aa=t[:,1]-t[:,0];bb=t[:,2]-t[:,0];sg=aa[:,0]*bb[:,1]-aa[:,1]*bb[:,0];f[sg<0]=f[sg<0][:,[0,2,1]];return f[abs(sg)>1.e-13]
def unit(n):return n/np.maximum(1.e-18,np.linalg.norm(n,axis=1)[:,None])
def mesh(p,uv,f):
 p=np.asarray(p);uv=np.asarray(uv);f=np.asarray(f,int);aa=p[f[:,1]]-p[f[:,0]];bb=p[f[:,2]]-p[f[:,0]];fn=np.cross(aa,bb);le=np.linalg.norm(fn,axis=1);assert min(le)>1.e-12,('zero pos area',min(le))
 n=np.zeros_like(p);T=np.zeros_like(p);B=np.zeros_like(p);u=uv[f[:,1]]-uv[f[:,0]];v=uv[f[:,2]]-uv[f[:,0]];det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
 assert abs(det).min()>1.e-12,('invalid source uv',abs(det).min())
 ta=(aa*v[:,1,None]-bb*u[:,1,None])/det[:,None];bi=(bb*u[:,0,None]-aa*v[:,0,None])/det[:,None]
 for i in range(3):np.add.at(n,f[:,i],fn);np.add.at(T,f[:,i],ta*le[:,None]);np.add.at(B,f[:,i],bi*le[:,None])
 n=unit(n);T-=n*np.sum(n*T,axis=1)[:,None];T=unit(T);w=np.where(np.sum(B*np.cross(n,T),axis=1)<0,-1,1);assert np.linalg.norm(T,axis=1).min()>.99;return np.c_[p,n,uv,T,w],f
def merge(role,parts):
 verts=[];faces=[];n=0
 for v,f in parts:verts.append(v);faces.append(f+n);n+=len(v)
 return (role,np.vstack(verts),np.vstack(faces))
def column(a,rings,step,role):
 # Surface sequence obeys positive winding in horizontal (x,-z). Separate UV seams at perimeter long axis, separate bands for deliberate pressed wear edges.
 out=[];n=None
 for (rad,y),(r2,y2) in zip(rings,rings[1:]):
  A1=ring(a,rad,step);B1=ring(a,r2,step);m=len(A1);assert len(B1)==m;ac=np.r_[0,np.cumsum(np.linalg.norm(np.roll(A1,-1,axis=0)-A1,axis=1))];th=np.linalg.norm(np.c_[B1-A1,np.full(m,y2-y)],axis=1)
  p=np.concatenate([topxyz(np.vstack([A1,A1[0]]),y),topxyz(np.vstack([B1,B1[0]]),y2)]);u=np.r_[ac,ac]/.5;v=np.r_[np.zeros(m+1),np.r_[th,th[0]]]/.5
  face=[];N=m+1
  for i in range(m):face.extend([[i,i+1,N+i+1],[i,N+i+1,N+i]])
  out.append(mesh(p,np.c_[u,v],face))
 return merge(role,out)
def welded_edges(parts):
 vp=[];ff=[];n=0
 for _,v,f in parts:vp.append(v[:,:3]);ff.append(f+n);n+=len(v)
 pos=np.concatenate(vp);ids=np.unique(np.round(pos,7),axis=0,return_inverse=True)[1][np.vstack(ff)];ee=np.vstack([ids[:,[0,1]],ids[:,[1,2]],ids[:,[2,0]]]);keys,iv,c=np.unique(np.sort(ee,axis=1),axis=0,return_inverse=True,return_counts=True);sink=np.bincount(iv,weights=np.where(ee[:,0]>ee[:,1],1,-1));assert np.all(c==2)and np.all(sink==0),(np.unique(c,return_counts=True),int((sink!=0).sum()));return len(keys)
def coords(a,pts):
 _,cx,ct,_,_,_,turn=a;d=pts-[cx,ct]
 if turn:return np.c_[.57-2*d[:,1],.31+2*d[:,0]]
 return d*2+[.14,.62]
def sample(im,uv):
 pix=np.remainder(uv,1.)*np.array([im.shape[1],im.shape[0]])-.5
 return map_coordinates(im,np.array([pix[:,1],pix[:,0]]),order=1,mode='grid-wrap',prefilter=False)
def make_lid(a,st,hp,near):
 name,cx,ct,w,d,r,turn=a;h=.0067 if near else .019;bd=ring(a,-.002,st);xp=np.arange(cx-w/2+h*.5,cx+w/2,h);tp=np.arange(ct-d/2+h*.5,ct+d/2,h)
 q=np.stack(np.meshgrid(xp,tp),axis=-1).reshape(-1,2);q=q[dist(a,q)<-.002-h*.48];pts=np.vstack([bd,q]);f=orient(pts,Delaunay(pts).simplices);uv=coords(a,pts)
 S=sample(hp,uv);dd=np.maximum(0,-.002-dist(a,pts));ease=np.clip(dd/.008,0,1);ease=ease*ease*(3-2*ease)
 # Physical amplitude is art-calibrated at this scale, not supplied absolute metrology or generic noise. Registered actual 16-bit scan and UV channels remain available separately.
 hgt=-.00050+(.0009+(S-.42)*.0110)*ease;top=mesh(topxyz(pts,hgt),uv,f);part=(name+'Tread',*top)
 # rounded perimeter turns into the lid edge and lower bearing face, flush perimeter heights are matched explicitly
 side=column(a,[(-.002,-.00050),(-.00045,-.0010),(0,-.0023),(0,-.0154),(-.0015,-.017)],st,name+'Edges')
 # Lower face, triangulate fan with identical edge stations. House bottom rests directly on the seating surface.
 bo=ring(a,-.0015,st);pt=np.vstack([bo,[cx,ct]]);nn=len(bo);ff=np.array([[i,nn,(i+1)%nn]for i in range(nn)]);bottom=(name+'Underside',*mesh(topxyz(pt,-.017),coords(a,pt),ff))
 # closed area proof; section travels outer->inner for UP surface; side rings authored from inner top down are reversed
 def reverse(m):
  nm,v,ff=m;vv=v.copy();vv[:,3:6]*=-1;vv[:,11]*=-1;return nm,vv,ff[:,[0,2,1]]
 side=reverse(side);weld=welded_edges([part,side,bottom]);sidemerge=merge(name+'EdgeAndUnder',[(side[1],side[2]),(bottom[1],bottom[2])])
 # Complete rim: asphalt contact at +.046, narrow outer bevel to bearing ring, lowered pocket +.005 wide at top. Fold back beneath lid at y=-.017 creating true annular seat. Bottom returns under outer wall, no hidden caps.
 shell=column(a,[(.046,-.0017),(.0448,-.0005),(.0418,.0004),(.008,.0004),(.0058,-.0007),(.0051,-.0025),(.0051,-.0157),(.0044,-.017),(-.013,-.017),(-.015,-.018),(-.015,-.028),(.046,-.028),(.046,-.0017)],st,name+'Receiver')
 solid=welded_edges([shell]);return [part,sidemerge,shell],{'original_scanned_displacement_file_sha256':PINS['disp'],'height_range_mm':[float(hgt.min()*1000),float(hgt.max()*1000)],'plate_quantiles_mm':(1000*np.percentile(hgt,[1,10,50,90,99])).tolist(),'plate_vertices':len(pts),'plate_triangles':len(f),'source_texel_pitch_mm':.5*1000/1024,'authored_grid_pitch_mm':h*1000,'top_vertical_vs_flat_rms_mm':float(np.std(hgt)*1000),'closed_plate_unique_edges':weld,'closed_receiver_unique_edges':solid,'bearing_y_mm':-17,'formed_channel_width_mm':5.1,'round_end_radii_mm':r*1000,'station_count_per_ring':len(bd)}
def outer_boundary(v):
 x0,x1,t0,t1=BOUNDS;u=np.c_[v[:,0],-v[:,2]];t=1e-5
 mask=(u[:,0]>=x0-t)&(u[:,0]<=x1+t)&(u[:,1]>=t0-t)&(u[:,1]<=t1+t)&((abs(u[:,0]-x0)<t)|(abs(u[:,0]-x1)<t)|(abs(u[:,1]-t0)<t)|(abs(u[:,1]-t1)<t))
 vi=np.where(mask)[0];_,ii=np.unique(np.round(u[vi],6),axis=0,return_index=True);vi=vi[ii];q=u[vi];c=np.array([(x0+x1)/2,(t0+t1)/2]);o=np.argsort(np.arctan2(q[:,1]-c[1],q[:,0]-c[0]));return q[o],v[vi[o],1]
def trim(v,f):
 lo,hi,z0,z1=BOUNDS;q=np.stack((v[:,0],-v[:,2]),axis=1);p=q[f];masked=(p[:,:,0]>=lo-1e-5)&(p[:,:,0]<=hi+1e-5)&(p[:,:,1]>=z0-1e-5)&(p[:,:,1]<=z1+1e-5);keep=~masked.all(axis=1)
 ctr=p.mean(axis=1);ins=((ctr[:,0]>lo)&(ctr[:,0]<hi)&(ctr[:,1]>z0)&(ctr[:,1]<z1));assert np.all(~(keep&ins))
 if np.all(keep):return (v,f)
 ids,fi=np.unique(f[keep],return_inverse=True);return (v[ids],fi.reshape(-1,3))
def make_patch(v,st,asphalt,near):
 x0,x1,t0,t1=BOUNDS;bd,bh=outer_boundary(v);qout=[];hh=.037 if near else .078
 reg=np.stack(np.meshgrid(np.arange(x0+hh/2,x1,hh),np.arange(t0+hh/2,t1,hh)),axis=-1).reshape(-1,2);qout=[bd];ranges=[]
 for a in LIDS:
  rr=ring(a,.046,st);qout.append(rr);reg=reg[dist(a,reg)>.046+hh*.51]
 qout.append(reg);pts=np.vstack(qout);tr=Delaunay(pts);f=orient(pts,tr.simplices);samplep=pts[f].mean(axis=1)
 keep=np.ones(len(f),bool)
 for a in LIDS:keep&=dist(a,samplep)>.046-1.e-6
 f=f[keep]
 # Every authored polygonal boundary segment is an actual unique edge; never rely on approximate centroid deletion.
 es=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);es,c=np.unique(np.sort(es,axis=1),axis=0,return_counts=True);real={tuple(k)for k in es[c==1]};expected=set();start=0
 for p in qout[:-1]:
  for i in range(len(p)):expected.add(tuple(sorted([start+i,start+(i+1)%len(p)])))
  start+=len(p)
 assert real==expected,('missing constrained hull edges',len(expected-real),len(real-expected),str(list(expected-real)[:3]))
 uv=pts*.4+[.333,.176];base=(sample(asphalt,uv)-.50)*.0025-.0005
 # Gentle pressed crown outside lid frames. Outer geometry meets the original retained vertices exactly, including their grade.
 for a in LIDS:
  dd=np.maximum(0,dist(a,pts)-.046);b=np.clip(dd/.058,0,1);base=base*b+(-.0017)*(1-b)
 # honour all original boundary y, not an arbitrarily ideal flat grid
 base[:len(bd)]=bh;start=len(bd)
 for p in qout[1:-1]:base[start:start+len(p)]=-.0017;start+=len(p)
 return ('RepairBed',*mesh(topxyz(pts,base),uv,f)),{'verified_outer_and_recess_edges':len(real),'original_unchanged_boundary_stations':len(bd),'height_range_mm':(base[[np.argmin(base),np.argmax(base)]]*1000).tolist()}
def glb(path,roles):
 mats=list(MATS);j={'asset':{'version':'2.0','generator':'Map001 Hollis original dual seated utility repair bay'},'scene':0,'scenes':[{'name':'Hollis','nodes':list(range(len(roles)))}],'nodes':[],'meshes':[],'buffers':[],'bufferViews':[],'accessors':[],'materials':[]};bin=bytearray()
 for k,(r,g,b,m,tr) in MATS.items():j['materials'].append({'name':k,'pbrMetallicRoughness':{'baseColorFactor':[r,g,b,1.],'metallicFactor':m,'roughnessFactor':tr}})
 def ac(a,dt,typ,kind,target,p=False):
  while len(bin)%4:bin.append(0)
  a=np.ascontiguousarray(a,dtype=dt);vi=len(j['bufferViews']);j['bufferViews'].append(dict(buffer=0,byteOffset=len(bin),byteLength=a.nbytes,target=target));bin.extend(a.tobytes());o=dict(bufferView=vi,componentType=kind,count=len(a),type=typ)
  if p:o.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
  i=len(j['accessors']);j['accessors'].append(o);return i
 reg={}
 for name,mat,v,f in roles:
  packed,chart=add_charts([[v,v,f]]);v,f=packed[0];at={k:ac(v[:,sl],'<f4',ty,5126,34962,k=='POSITION')for k,sl,ty in [('POSITION',slice(0,3),'VEC3'),('NORMAL',slice(3,6),'VEC3'),('TEXCOORD_0',slice(6,8),'VEC2'),('TANGENT',slice(8,12),'VEC4'),('TEXCOORD_1',slice(12,14),'VEC2')]}
  i=len(j['nodes']);j['nodes'].append({'name':name,'mesh':i});j['meshes'].append({'name':name,'primitives':[dict(attributes=at,indices=ac(f.ravel(),'<u4'if len(v)>65535 else'<u2','SCALAR',5125 if len(v)>65535 else 5123,34963),material=mats.index(mat),mode=4)]});reg[name]={'material':mat,'triangles':len(f),'vertices':len(v),'uv2':chart}
 while len(bin)%4:bin.append(0)
 j['buffers']=[{'byteLength':len(bin)}];s=json.dumps(j,separators=(',',':')).encode();s+=b' '*((-len(s))%4);data=struct.pack('<III',0x46546c67,2,28+len(s)+len(bin))+struct.pack('<II',len(s),0x4e4f534a)+s+struct.pack('<II',len(bin),0x004e4942)+bin;path.write_bytes(data);return {'sha256':sha(path),'bytes':len(data),'total_triangles':sum(x['triangles']for x in reg.values()),'roles':reg}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--foundation',required=True,type=Path);ap.add_argument('--stock',required=True,type=Path);ap.add_argument('--asphalt-height',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
 assert sha(a.stock/'metal_plate_disp_1k.png')==PINS['disp'];src=np.asarray(Image.open(a.stock/'metal_plate_disp_1k.png'),dtype=float)/65535;assert src.shape==(1024,1024);ah=np.asarray(Image.open(a.asphalt_height),dtype=float)/65535;assert ah.shape==(2048,2048)
 r={'asset_id':'D-ROAD-004','title':'Hollis Utility Repair Bay','status':'source-first; not a finished art verdict','unit':'meter','existing_receiver_donors':PINS,'actual_asphalt_height_sha256':sha(a.asphalt_height),'terrain_modification_bounds_m_x_forward':BOUNDS,'cover_profiles':LIDS,'tiers':{}}
 for near in [True,False]:
  tier='Near'if near else'Far';step=.016 if near else .031;gl=a.foundation/('D-ROAD-001-'+tier+'.glb');assert sha(gl)==PINS[tier];og=read(gl);roles=[]
  for ix,(v,f) in enumerate(og):
   u,t=trim(v,f);roles.append(('ExistingRoad'if ix==0 else'ExistingAsphaltMicrodetail','Asphalt'if ix==0 else'AsphaltDetail',u,t))
  (nm,v,f),pd=make_patch(og[0][0],step,ah,near);roles.append((nm,'RepairAggregate',v,f));li=[];sm=gaussian_filter(src,2.4 if near else 7.,mode='wrap')
  for x in LIDS:
   groups,diag=make_lid(x,step,sm,near);li.append(diag)
   for n,v,f in groups:roles.append((n,'WeatheredTread'if 'Tread'in n else'FoldedRim',v,f))
  z=glb(a.out/('Hollis-'+tier+'.glb'),roles);z.update(physical_lids=li,physically_cut_bed=pd);r['tiers'][tier]=z;print(tier,z['total_triangles'],z['bytes'],z['sha256'],flush=True)
 (a.out/'geometry-register.json').write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()
