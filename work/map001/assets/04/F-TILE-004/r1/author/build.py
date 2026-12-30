"""Farthill - original inert broken coved quarry-tile return; editable analytical shape with actual licensed local displacement. Not a scan of a broken tile. UV material role charts share original photo bytes without new texture exports."""
from pathlib import Path
from PIL import Image
import numpy as np,math,json,hashlib,collections,os
P=Path(__file__).resolve().parents[1];source=Path(os.environ['FARTHILL_STOCK_DIR']);pin=json.load(open(P/'author/source-pins.json'));m={Path(x['path']).name:x for x in pin['shared_files']}
for f,r in m.items():assert hashlib.file_digest(open(source/f,'rb'),'sha256').hexdigest()==r['sha256']
H=np.array(Image.open(source/'dirty_tiles_disp_2k.png'),dtype=float);assert H.shape==(2048,2048);crop=pin['source_crop_xyxy'];cx,cy,ex,ey=crop;local=H[cy:ey,cx:ex];med=np.median(local);spread=np.percentile(local,95)-np.percentile(local,5)
def photo(u,t):
 x=cx+(ex-cx-1)*u;y=cy+(ey-cy-1)*(1-t);i,j=int(x),int(y);a,b=x-i,y-j;v=(1-a)*(1-b)*H[j,i]+a*(1-b)*H[j,i+1]+(1-a)*b*H[j+1,i]+a*b*H[j+1,i+1];return np.clip((v-med)/spread,-1.1,1.1)*.00050
# Real skirting section: continuous horizontal toe, true smooth quarter-radius, vertical raised tail.
L0=.026;R=.027;L2=.035;arc=R*math.pi/2;length=L0+arc+L2
# Deliberate broken edge facets with distinct asymmetric chips. Never generate random noise as a substitute for silhouette.
knots=np.linspace(0,1,17);left=np.array([-.071,-.070,-.067,-.069,-.064,-.068,-.057,-.061,-.052,-.056,-.046,-.049,-.041,-.044,-.036,-.038,-.029]);right=np.array([.068,.067,.062,.063,.057,.060,.052,.056,.045,.050,.040,.043,.031,.035,.030,.024,.028])
def cross(t):
 s=t*length
 if s<=L0:return np.array([.0088,-.056+s]),np.array([1.,0.]),np.array([0.,1.])
 if s<=L0+arc:
  a=(s-L0)/R;return np.array([.0088+R*(1-math.cos(a)),-.056+L0+R*math.sin(a)]),np.array([math.cos(a),-math.sin(a)]),np.array([math.sin(a),math.cos(a)])
 return np.array([.0088+R+s-L0-arc,-.056+L0+R]),np.array([0.,-1.]),np.array([1.,0.])
def limits(t):return np.interp(t,knots,left),np.interp(t,knots,right)
def edge_taper(u,t):return min(1.,u*12,(1-u)*12,t*12,(1-t)*12)
def point(u,t,layer,edge=False):
 yz,n,tt=cross(t);ll,rr=limits(t);x=ll+(rr-ll)*u
 # Smooth small ceramic glaze arris bevel then actual irregular fractured side-band beneath it.
 dent=.0007*(1 if u<.5 else -1)*math.exp(-((min(u,1-u))/.035)**2)
 x+=dent*(1. if layer<.02 else (.65 if layer>.98 else -.18))
 depth=.0088
 # Small actual split break-face chip scallops at the edge, off the face and not a texture overlay.
 if edge:
  x+=(.0009 if u<.5 else -.0009)*math.sin(math.pi*layer)*(.30+.70*abs(math.sin(3.7+9*t)))
 # Original measured photo-derived relief only applied to interior of the formed exposed ceramic face, fades to chipped bevel.
 yz=yz+n*((1-layer)*photo(u,t)*edge_taper(u,t)-depth*layer)
 # Actual rear extrusion ribs on vertical back: three fine physical bedding/key relief bands, not printed-on.
 if layer>.99 and t>.45:
  rib=sum(math.exp(-((u-k)/.026)**2)for k in (.24,.51,.77));mask=min(1.,(t-.45)/.09,(1-t)/.07)*edge_taper(u,t);yz-=n*(.0013*rib*mask)
 return np.array([x,yz[0],yz[1]])
def uv(role,u,v):return ((.025+.27*u if role==0 else .365+.27*u if role==1 else .705+.27*u),v)
def make(name,n,m):
 v=[];faces=[];UV=[];roles=[]
 def i(side,j,k):return side*(m+1)*(n+1)+j*(n+1)+k
 for side in range(2):
  for j in range(m+1):
   for k in range(n+1):v.append(point(k/n,j/m,float(side)))
 def add(q,tuv,normal,role):
  a,b,c=[v[z]for z in q];iflip=np.dot(np.cross(b-a,c-a),normal)<0
  if iflip:q=(q[0],q[2],q[1]);tuv=(tuv[0],tuv[2],tuv[1])
  faces.append(q);UV.append(tuv);roles.append(role)
 def quad(ids,UVs,normal,role):
  add(ids[:3],UVs[:3],normal,role);add((ids[0],ids[2],ids[3]),(UVs[0],UVs[2],UVs[3]),normal,role)
 for side in (0,1):
  for j in range(m):
   _,nn,_=cross((j+.5)/m);norm=np.array([0,*nn])*(1 if side==0 else -1)
   for k in range(n):
    u0,u1=k/n,(k+1)/n;t0,t1=j/m,(j+1)/m;quad((i(side,j,k),i(side,j,k+1),i(side,j+1,k+1),i(side,j+1,k)),tuple(uv(side,u,t)for u,t in ((u0,t0),(u1,t0),(u1,t1),(u0,t1))),norm,side)
 # One connected original perimeter, intermediate skin bands give real chipped/broken ary surfaces and low bevel.
 pr=[(0,k)for k in range(n)]+[(j,n)for j in range(m)]+[(m,k)for k in range(n,0,-1)]+[(j,0)for j in range(m,0,-1)];layers=[0.,.18,.62,.84,1.];rings=[[i(0,j,k)for j,k in pr]]
 for lay in layers[1:-1]:
  q=[]
  for j,k in pr:q.append(len(v));v.append(point(k/n,j/m,lay,True))
  rings.append(q)
 rings.append([i(1,j,k)for j,k in pr]);count=len(pr)
 for r in range(len(layers)-1):
  for z,(j,k) in enumerate(pr):
   z2=(z+1)%count;j2,k2=pr[z2];_,_,tangent=cross((j+j2)/2/m);normal=np.array([0.,*tangent])*(-1 if j==0 and j2==0 else 1)if j==j2 else np.array([1. if k==n else -1.,0,0]);q=(rings[r][z],rings[r][z2],rings[r+1][z2],rings[r+1][z]);u0,u1=(z/count,(z+1)/count);tuv=tuple(uv(2,a,b)for a,b in [(u0,layers[r]),(u1,layers[r]),(u1,layers[r+1]),(u0,layers[r+1])]);quad(q,tuv,normal,2)
 vv=np.array(v);ff=np.array(faces);NN=np.cross(vv[ff[:,1]]-vv[ff[:,0]],vv[ff[:,2]]-vv[ff[:,0]]);area=np.linalg.norm(NN,axis=1)/2;assert area.min()>1e-10
 edges=collections.Counter();orientation=collections.Counter()
 for q in faces:
  for x,y in zip(q,(q[1],q[2],q[0])):
   e=min(x,y),max(x,y);edges[e]+=1;orientation[e]+=1 if x<y else -1
 assert all(r==2 for r in edges.values())and not any(orientation.values());vol=float(np.einsum('ij,ij->i',vv[ff[:,0]],np.cross(vv[ff[:,1]],vv[ff[:,2]])).sum()/6.0);assert vol>0;assert vv[:,1].min()>-1e-9
 # Role-specific smooth face normals; use actual edge-face normals with shared topology but hard material boundary at broken face.
 vertexnorm={};normalidx={};norms=[]
 for ix,q in enumerate(faces):
  role=roles[ix]
  for id in q:vertexnorm.setdefault((role,id),np.zeros(3));vertexnorm[(role,id)]+=NN[ix]
 for key,val in vertexnorm.items():norms.append(val/np.linalg.norm(val));normalidx[key]=len(norms)
 uvmap={};trip=[]
 for row in UV:
  r=[]
  for o in row:
   if o not in uvmap:uvmap[o]=len(uvmap)+1
   r.append(uvmap[o])
  trip.append(r)
 out=P/'production/meshes'/f'SM_URB_Farthill_{name}.obj';s=['# Original Farthill actual curved ceramic game art, Y-up meter scale.','o '+name]+['v %.8f %.8f %.8f'%tuple(a)for a in vv]+['vn %.7f %.7f %.7f'%tuple(a)for a in norms]+['vt %.7f %.7f'%a for a in uvmap]+['s 1']
 for ix,(vs,uvs)in enumerate(zip(faces,trip)):s.append('f '+' '.join(f'{r+1}/{t}/{normalidx[(roles[ix],r)]}'for r,t in zip(vs,uvs)))
 out.write_text('\n'.join(s)+'\n');actual=np.array([photo(k/n,j/m)*edge_taper(k/n,j/m)for j in range(m+1)for k in range(n+1)]);return {'vertices':len(vv),'triangles':len(ff),'closed_edges':len(edges),'role_triangle_counts':dict(collections.Counter(roles)),'bounds_m':[vv.min(0).tolist(),vv.max(0).tolist()],'actual_original_photo_height_deviation_mm':[float(actual.min()*1000),float(actual.max()*1000)],'actual_photo_displacement_rms_mm':float(np.std(actual)*1000),'solid_material_volume_m3_visual_only':vol,'min_triangle_area_m2':float(area.min()),'touch_vertices_0_075mm':int(np.sum(vv[:,1]<.000075)),'mesh_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'mesh_bytes':out.stat().st_size,'sample_grid':[n+1,m+1]}
r={k:make(k,n,m)for k,n,m in [('Near',30,32),('Far',16,16)]};(P/'proof/source-geometry.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
