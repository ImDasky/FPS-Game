"""Bake actual closed native-importable OBJ display articles. No vertex shader / POM fakery.
Godot uses metres,+Y; the editable millimetre master is pinned by authored-fields.json.
Near: preserves true timber negative and raised fin; far: graded reduced measured grid.
Filled control is a separate actual flat solid at the same dimension and UV, not a dark image."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
root=Path(sys.argv[1]);out=root/'production';ev=root/'evidence';rec=json.loads((ev/'authored-fields.json').read_text())
W,H=rec['tile_mm'];lo,hi=rec['authored_height_encoding_mm'];A=np.array(Image.open(out/'Serrin_Relief16.png'),np.float32)/65535*(hi-lo)+lo;ny,nx=A.shape
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert h(out/'Serrin_Relief16.png')==next(p['sha256'] for p in rec['files'] if p['name']=='Serrin_Relief16.png')
def sample(z,y,x):return map_coordinates(z,[y*ny/H-.5,x*nx/W-.5],order=1,prefilter=False,mode='grid-wrap')
(out/'Serrin.mtl').write_text('newmtl Registered mineral face\nKd 0.45 0.43 0.42\nnewmtl Undecorated cut return\nKd 0.28 0.28 0.27\n')
from match_optics import match
used=[]
def create(tier):
 near=tier=='Near';flat=tier=='FlatControl';ncol=193 if near else 49 if not flat else 7
 x=np.linspace(0,W,ncol);y=np.linspace(0,H,177 if near else 45 if not flat else 5)
 seams=[118.,256.,363.]
 # Extra carefully bounded cross-grain samples on the two chosen form boards only. No triangle count implied for target GPUs.
 if near:
  by=[0.,118.,256.,363.,512.]; y=np.unique(np.concatenate([np.linspace(a,b,int(np.ceil((b-a)/(1.55 if i in (0,2) else 2.90)))+1) for i,(a,b) in enumerate(zip(by[:-1],by[1:]))]))
 if not flat:
  near_rows=[-4.,-2.8,-1.8,-.95,-.40,0.,.4,.95,1.75,2.8,4.] if near else [-4.,-.65,.45,2.9,5.]
  y=y[np.logical_and.reduce([abs(y-s)>5.8 for s in seams])];y=np.r_[y,*[np.array(near_rows)+s for s in seams]]
  if near:y=np.r_[y,.65,1.4,3.8,H-.65,H-1.4,H-3.8]
  y=np.unique(np.round(y,7))
 X,Y=np.meshgrid(x,y);Y0=Y.copy()
 for i,s in enumerate(seams,1):
  warp=.68*np.sin(2*np.pi*X/W+i*.62)+.34*np.sin(6*np.pi*X/W+i*.32)
  Y+=warp*np.exp(-((Y0-s)/13.)**2)
 assert np.min(np.diff(Y,axis=0))>.11
 Z=np.zeros_like(X) if flat else sample(A if near else gaussian_filter(A,(1.30,2.1),mode='wrap'),Y,X)
 V=np.stack((X,H-Y,Z),axis=2).reshape(-1,3);UV=np.stack((X/W,1-Y/H),axis=2).reshape(-1,2)
 nr,nc=X.shape;ids=np.arange(nr*nc).reshape(nr,nc);aa=ids[:-1,:-1].ravel();bb=ids[1:,:-1].ravel();cc=ids[:-1,1:].ravel();dd=ids[1:,1:].ravel()
 faces=np.vstack([np.column_stack([aa,bb,cc]),np.column_stack([cc,bb,dd])])
 tri=V[faces];ns=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);assert np.min(ns[:,2])>0
 norm=np.zeros_like(V)
 for i in range(3):np.add.at(norm,faces[:,i],ns)
 norm/=np.linalg.norm(norm,axis=1)[:,None]
 if not flat:used.append(match(root,tier,X,Y,norm))
 # Start with front perimeter CCW viewed from +Z. For watertightness, sides use exactly same vertex IDs.
 perimeter=np.r_[ids[:,0],ids[-1,1:],ids[-2::-1,-1],ids[0,-2:0:-1]]
 back=V[perimeter].copy();back[:,2]=-8.;B=np.arange(len(V),len(V)+len(back));V=np.vstack([V,back,[W/2,H/2,-8.]])
 # Return UVs are unique by local perimeter travel and true thickness. Cap has proper XY UV area.
 edgeuv=[];edge_n=[];side=[];sideUV=[];sideN=[];dist=0.;uv_index=len(UV);n_index=len(norm)
 for j,k in enumerate(np.roll(np.arange(len(B)),-1)):
  p,q=perimeter[j],perimeter[k];b,e=B[j],B[k];a,c=V[p],V[q];dv=np.linalg.norm(c[:2]-a[:2]);d0=dist/W;d1=(dist+dv)/W;dist+=dv
  local=[(d0,(a[2]+8)/H),(d1,(c[2]+8)/H),(d0,0.),(d1,0.)];edgeuv.extend(local)
  for t,tu in [([q,p,b],[1,0,2]),([q,b,e],[1,2,3])]:
   T=V[t];normal=np.cross(T[1]-T[0],T[2]-T[0]);normal/=np.linalg.norm(normal);edge_n.append(normal);side.append(t);sideUV.append(np.array(tu)+uv_index);sideN.append([n_index]*3);n_index+=1
  uv_index+=4
 cn=len(V)-1;capuv=V[np.r_[B,cn],:2]/[W,H];capix=np.arange(len(B))+uv_index;cup=uv_index+len(B);cap_n=n_index;edge_n.append([0,0,-1])
 for j,k in enumerate(np.roll(np.arange(len(B)),-1)):
  side.append([cn,B[k],B[j]]);sideUV.append([cup,capix[k],capix[j]]);sideN.append([cap_n]*3)
 uv=np.vstack([UV,edgeuv,capuv]);norm=np.vstack([norm,edge_n])
 allf=np.vstack([faces,side]);tri=V[allf];area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1);assert np.min(area)>.0001
 E=np.vstack([allf[:,[0,1]],allf[:,[1,2]],allf[:,[2,0]]]);un,idx,ct=np.unique(np.sort(E,axis=1),axis=0,return_inverse=True,return_counts=True);assert np.all(ct==2)
 sign=np.where(E[:,0]>E[:,1],1,-1);assert not np.any(np.bincount(idx,weights=sign))
 f=out/('SM_URB_Serrin_'+tier+'.obj')
 with f.open('w') as fp:
  fp.write('# K-CONCRETE-003 actual closed '+tier+' material witness. Metres. Fictional art sample, no game collision.\nmtllib Serrin.mtl\no Serrin\n')
  for px in V*.001:fp.write('v %.8f %.8f %.8f\n'%tuple(px))
  for uv0 in uv:fp.write('vt %.7f %.7f\n'%tuple(uv0))
  for n in norm:fp.write('vn %.7f %.7f %.7f\n'%tuple(n))
  fp.write('usemtl Registered mineral face\n')
  for tt in faces:
   fp.write('f '+' '.join('%d/%d/%d'%(v+1,v+1,v+1) for v in tt)+'\n')
  fp.write('usemtl Undecorated cut return\n')
  for tt,tu,tn in zip(side,sideUV,sideN):
   fp.write('f '+' '.join('%d/%d/%d'%(v+1,u+1,n+1) for v,u,n in zip(tt,tu,tn))+'\n')
 # Record real locations away from and across the fins including actual min/max/left/right bounds.
 probes=[int(np.argmin(Z)),int(np.argmax(Z)),*np.rint(np.linspace(0,nr*nc-1,17)).astype(int)]
 if not flat:
  for s in seams:
   yy0=int(np.argmin(abs(y-s)))
   for col in (int(nc*.19),int(nc*.49),int(nc*.75)):
    for off in (-2,0,2):probes.append(int(ids[yy0+off,col]))
 picks=[V[i].tolist() for i in sorted(set(probes))]
 return {'tier':tier,'file':f.name,'sha256':h(f),'bytes':f.stat().st_size,'triangles':len(allf),'front_triangles':len(faces),'unique_position_indices':len(V),'closed_consistently_wound_edges':len(un),'minimum_doubled_area_mm2':float(np.min(area)),'front_range_mm':[float(Z.min()),float(Z.max())],'front_vertex_probes_xyz_mm':picks,'width_height_mm':[W,H],'back_plane_mm':-8.0}
r=[create(t) for t in ['Near','Far','FlatControl']]
assert r[0]['front_range_mm'][1]-r[0]['front_range_mm'][0]>1.5 and r[2]['front_range_mm']==[0.,0.]
(ev/'residual-optical-registration.json').write_text(json.dumps(used,indent=2)+'\n')
(ev/'true-native-shape.json').write_text(json.dumps({'scope':'Actual generated and verified OBJ triangles, before target native importer; metres. No GPU/visual promotion.','tiers':r},indent=2)+'\n')
print([(q['tier'],q['triangles'],q['bytes'],q['front_range_mm']) for q in r])

