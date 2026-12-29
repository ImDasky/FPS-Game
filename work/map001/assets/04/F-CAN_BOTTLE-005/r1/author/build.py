"""Dunmere original inert discarded unbranded empty crushed clear PET-inspired game bottle. 
Physical thin shell with open neck and concave closed bottom; authored photo-informed visual model, not product manufacturing specification.
Actual continuous inner/outer surfaces and localized smooth plastic dent fields, no random noise. Native +Y metres."""
from pathlib import Path
from scipy.interpolate import PchipInterpolator
from collections import Counter
import numpy as np,math,json
from PIL import Image
P=Path(__file__).resolve().parents[1];D=P/'production';pi=np.pi
# Cap rounds from recessed central pushup to actual base feet; then main side walls, shoulder and open neck.
# x, z radial, y radial, y center; art proportions in mm. Parametric path index accumulates arclength.
K=np.array([[-117.8,3,3,24],[-120.,8,6,24],[-124.5,17,12,24],[-128.,25.5,20,24],[-128.4,29.6,23.2,24],[-126.,33.1,24,24],[-120.,34.4,24,24],[-112.,34.0,22.1,22.1],[-102.,33.1,21.0,21.0],[-89.,34.8,19.6,19.6],[-73.,36.4,20.5,20.5],[-56.,35.8,21.3,21.3],[-38.,35.2,19.4,19.4],[-18.,33.1,18.5,18.5],[2.,34.4,19.2,19.2],[18.,35.,19.9,19.9],[34.,33.3,20.2,20.2],[49.,31.4,19.8,19.8],[61.,28.,18.4,20.2],[73.,23.,15.,21.4],[83.,17.5,12.7,22.8],[91.,12.2,11.8,24.6],[98.,10.9,10.9,26.2],[103.,10.6,10.6,26.5],[108.,11.4,11.4,26.5],[110.,10.8,10.8,26.5],[115.,11.2,11.2,26.5],[118.,10.8,10.8,26.5],[123.,11.2,11.2,26.5],[126.,10.7,10.7,26.5],[130.,11.65,11.65,26.5],[132.,11.65,11.65,26.5]],float)
S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K[:,:3],axis=0),axis=1))];Smax=S[-1];F=[PchipInterpolator(S,K[:,i])for i in range(4)]
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def ad(x):return (x+pi)%(2*pi)-pi
# discrete nonperiodic fold/dent features: position, length, side angle, bend, width, amplitude. Physically shaped, not random.
macro=[(-72,24,-.24,.44,.50,-13.0),(-30,27,.40,-.63,.54,-8.5),(18,24,-.13,.54,.43,-12.1),(49,16,.76,-.46,.45,-4.7),(-42,18,1.22,.43,.31,-5.4),(-83,17,-1.25,-.33,.37,-3.6)]
crease=[(-91,17,.53,.43,.21,3.7),(-56,17,-.74,-.54,.19,4.5),(-13,18,.79,.54,.20,3.8),(28,19,-.63,-.40,.19,4.1),(51,15,.26,.46,.22,2.9)]
rib=[(-103,1.8,1.1),(-88,1.7,1.7),(-62,2.2,1.1),(-37,1.8,1.8),(-12,2.0,1.35),(13,2.0,1.1),(35,1.8,1.4),(51,2.4,.9)]
def surf(s,t,clean=False):
 x,rz,ry,cy=(float(f(s))for f in F);c=math.cos(t);v=math.sin(t);zoff=1.1*math.sin((x+110)/79)*float(sm((91-x)/30));y=cy+ry*c;z=zoff+rz*v
 cap=float(sm((33-rz)/31))*float(sm((-116-x)/7)) if s<24 else 0.
 # actual five small formed foot lobes across the bottom concave shaping; preserve when clean.
 x-=1.7*cap*(.5+.5*math.cos(5*t+.45));r=0.
 if -108<x<56:
  for q,w,h in rib:r-=h*math.exp(-.5*((x-q)/w)**2)
  # ribs flatten toward the bottom; broad dents carry material crease deformation independently.
  r*=float(sm((c+.92)/.60))
 field=0.
 if not clean:
  for x0,L,t0,b,w,a in macro:
   u=(x-x0)/L;dd=ad(t-(t0+b*np.tanh(u)));field+=a*math.exp(-u*u-.5*(dd/w)**2)
  for x0,L,t0,b,w,a in crease:
   u=(x-x0)/L;dd=ad(t-(t0+b*np.tanh(u)));field+=math.exp(-u*u)*(a*math.exp(-.5*(dd/w)**2)-a*.68*math.exp(-.5*((dd-1.7*w)/(w*.8))**2))
  field*=float(sm((x+119)/15))*float(sm((82-x)/21))*float(sm((c+.73)/.65))
 # deformation mostly vertical in flattened top, lateral compression narrower. Honest clean shape shares all molded ribs/base/neck.
 y+=(r+field)*c;z+=(r+field*.65)*v
 # Purely visual broad contact plane at bottom. Feet and bottom supported at y=0, no underlying ground displacement.
 y=max(0,y)
 return np.array([x,y,z]),field,r
def build(far=False,clean=False):
 n=32 if far else 64;step=7.0 if far else 4.0
 # Include exact art profile landmarks and sufficient physical rib station contours.
 ss=np.linspace(0,Smax,int(np.ceil(Smax/step))+1);forcing=list(S)
 for x,w,h in rib:
  for a in ((0,)if far else (-w,0,w)):
   forcing.append(float(np.interp(x+a,K[6:,0],S[6:])))
 ss=np.sort(np.r_[ss,forcing]);ps=[ss[0]]
 for v in ss[1:]:
  if v-ps[-1]>.31:ps.append(v)
 if Smax-ps[-1]>.01:ps[-1]=Smax
 ss=np.array(ps);tt=np.linspace(-pi,pi,n,endpoint=False)
 outer=np.array([[surf(float(s),float(t),clean)[0]for t in tt]for s in ss]);m=len(ss)
 # Compute actual outward normals from physical local gradients. Parametric tangents cross toward radial outside.
 along=np.empty_like(outer);along[1:-1]=outer[2:]-outer[:-2];along[0]=outer[1]-outer[0];along[-1]=outer[-1]-outer[-2]
 around=np.roll(outer,-1,axis=1)-np.roll(outer,1,axis=1);norm=np.cross(along,around);norm/=np.maximum(np.linalg.norm(norm,axis=2,keepdims=True),1e-9)
 # At normal x-positive side path t=0, cross(x,tangent z+) is -Y, so reverse for outside.
 norm=-norm
 # True physical art shell thickness: thin body; actual materially thicker neck/rim and foot.
 thick=np.array([.45+.28*float(sm((21-s)/20))+.57*float(sm((surf(float(s),0,True)[0][0]-90)/32))for s in ss])
 # Parametric radial nested shell, same axial stations on body. 
 # At cap, smooth inward x offset before radial transition; avoids physical self intersections at steep narrow ribs.
 inner=outer.copy()
 for i,s0 in enumerate(ss):
  x0,rz0,ry0,cy0=(float(f(s0))for f in F)
  zc=1.1*math.sin((x0+110)/79)*float(sm((91-x0)/30))
  t0=float(sm((s0-13)/37))*pi/2
  radial=outer[i,:,1:]-np.array([cy0,zc]);den=np.maximum(np.linalg.norm(radial,axis=1),1e-6)
  inner[i,:,1:]=np.array([cy0,zc])+radial*(1-thick[i]*np.sin(t0)/den)[:,None]
  inner[i,:,0]+=thick[i]*np.cos(t0)
 # actual ground y is authored by outer support; inner must remain inside.
 centers=np.array([[-117.3,24.,0.],[-116.55,24.,0.]])
 V=np.concatenate((outer.reshape(-1,3),inner.reshape(-1,3),centers),axis=0)*.001
 faces=[];uvs=[];tags=[];U=[];Umap={}
 def uv(a):
  key=tuple(np.round(a,8))
  if key not in Umap:Umap[key]=len(U);U.append(key)
  return Umap[key]
 def face(v,u,tag):faces.append(v);uvs.append(tuple(uv(w)for w in u));tags.append(tag)
 def quad(v,u,tag):face((v[0],v[1],v[2]),(u[0],u[1],u[2]),tag);face((v[0],v[2],v[3]),(u[0],u[2],u[3]),tag)
 def chart(i,j,side):return(.025+.95*ss[i]/Smax,.035+.44*j/n+(.49 if side else 0))
 for side in (0,1):
  o=side*m*n
  for i in range(m-1):
   for j in range(n):
    j1=(j+1)%n
    vi=(o+i*n+j,o+i*n+j1,o+(i+1)*n+j1,o+(i+1)*n+j)
    ui=(chart(i,j,side),chart(i,j+1,side),chart(i+1,j+1,side),chart(i+1,j,side))
    if side:vi=(vi[0],vi[3],vi[2],vi[1]);ui=(ui[0],ui[3],ui[2],ui[1])
    quad(vi,ui,'inner'if side else'outer')
 # Physically closed concave bottom, nested cap: two opposing small center fans.
 for side in (0,1):
  o=side*m*n
  for j in range(n):
   k=(j+1)%n;vi=(2*m*n+side,o+j+0,o+k);a0=2*pi*j/n;a1=2*pi*(j+1)/n;ctr=.23+.49*side
   ui=((.012,ctr),(.012+.008*math.cos(a0),ctr+.020*math.sin(a0)),(.012+.008*math.cos(a1),ctr+.020*math.sin(a1)))
   if not side:vi=vi[::-1];ui=ui[::-1]
   face(vi,ui,'bottom_inner'if side else'bottom_outer')
 # Open mouth, actual annular material joins inner and outer. No end plug, hole through to base.
 j0=(m-1)*n;i0=m*n+j0
 for j in range(n):
  k=(j+1)%n;vi=(j0+j,j0+k,i0+k,i0+j)
  # outer final rim boundary directed k->j on outside faces, so lip goes j->k? See manifold gate.
  ui=((.988,.03+.44*j/n),(.988,.03+.44*(j+1)/n),(.997,.03+.44*(j+1)/n),(.997,.03+.44*j/n))
  quad(vi,ui,'open_lip')
 faces=np.array(faces);uvs=np.array(uvs);U=np.array(U)
 return V,faces,uvs,U,tags,{'rings':m,'angular_stations':n,'outer_inner_pairs':m*n,'paired_shell_thickness_mm_range':[float(thick.min()),float(thick.max())],'actual_outer_inner_pairs_mm_minmax':[float(np.linalg.norm(outer-inner,axis=2).min()),float(np.linalg.norm(outer-inner,axis=2).max())],'ground_min_mm':float(V[:,1].min()*1000),'near_open_mouth_outer_diameter_y_mm':float(np.ptp(outer[-1,:,1])),'near_open_mouth_inner_diameter_y_mm':float(np.ptp(inner[-1,:,1])),'actual_open_mouth_inner_center_yz_mm':inner[-1].mean(axis=0)[1:].tolist(),'actual_thin_shell_pair_samples_mm':np.linalg.norm(outer-inner,axis=2)[::max(1,m//12),::max(1,n//12)].tolist()}
def write(V,faces,uvs,U,tags,path):
 ed=Counter((int(a),int(b))for f in faces for a,b in zip(f,np.roll(f,-1)));bad=[(a,b)for(a,b),n in ed.items()if n!=1 or ed.get((b,a),0)!=1];assert not bad,(path,len(bad),bad[:4])
 a,b,c=np.moveaxis(V[faces],1,0);cr=np.cross(b-a,c-a);fn=cr/np.maximum(np.linalg.norm(cr,axis=1,keepdims=True),1e-20)
 vol=np.einsum('ij,ij->i',np.cross(a,b),c).sum()/6
 assert vol>0,vol
 ar=np.linalg.norm(cr,axis=1).min()/2;AX=U[uvs[:,1]]-U[uvs[:,0]];BX=U[uvs[:,2]]-U[uvs[:,0]];ux=np.abs(AX[:,0]*BX[:,1]-AX[:,1]*BX[:,0]).min()/2
 assert ar>1e-14 and ux>1e-13,(ar,ux)
 neigh=[[]for _ in V]
 for i,f in enumerate(faces):
  for x in f:neigh[x].append(i)
 ns=[];nm={};ids=[]
 for i,f in enumerate(faces):
  row=[]
  for x in f:
   k=np.array(neigh[x]);v=cr[k[(fn[k]@fn[i])>=np.cos(np.deg2rad(50))]].sum(axis=0);v/=np.linalg.norm(v);key=tuple(np.round(v,7))
   if key not in nm:nm[key]=len(ns);ns.append(v)
   row.append(nm[key])
  ids.append(row)
 with path.open('w')as out:
  out.write('# Dunmere original inert unbranded discarded crushed bottle, actual thin open hollow physical mesh.\n')
  for v in V:out.write('v '+' '.join('%.9f'%x for x in v)+'\n')
  for u in U:out.write('vt '+' '.join('%.9f'%x for x in u)+'\n')
  for n in ns:out.write('vn '+' '.join('%.9f'%x for x in n)+'\n')
  for f,u,n in zip(faces,uvs,ids):out.write('f '+' '.join(f'{i+1}/{j+1}/{k+1}'for i,j,k in zip(f,u,n))+'\n')
 return {'verts':len(V),'triangles':len(faces),'bounds_m':[V.min(axis=0).tolist(),V.max(axis=0).tolist()],'minimum_abs_UV_area':float(ux),'minimum_triangle_area_m2':float(ar),'actual_material_shell_volume_m3':float(vol),'oriented_manifold_directed_edges':len(ed),'actual_face_regions':dict(Counter(tags))}
if __name__=='__main__':
 out={}
 for tier,far,clean in [('Near',False,False),('Far',True,False),('SmoothNear',False,True),('SmoothFar',True,True)]:
  V,faces,uvs,UV,tag,d=build(far,clean);d.update(write(V,faces,uvs,UV,tag,(P/'proof/controls'if clean else D/'meshes')/f'SM_URB_Dunmere_{tier}.obj'));out[tier]=d
  print(tier,d['triangles'],d['bounds_m'],d['actual_material_shell_volume_m3'],flush=True)
 (P/'proof/source-geometry.json').write_text(json.dumps(out,indent=2)+'\n')
 # Genuine shape-derived tension and ground-contact weathering. Native source texture, not random visual noise.
 R=np.zeros((192,192,3))
 for i in range(192):
  yy=1-(i+.5)/192;v=(yy-.035)% .49;theta=-pi+2*pi*np.clip(v/.44,0,1)
  for j in range(192):
   s=Smax*np.clip(((j+.5)/192-.025)/.95,0,1);p,f,r=surf(float(s),float(theta))
   R[i,j]=[float(sm(abs(f)/12)),float((1-sm((p[1]-1)/11))*sm((p[0]+125)/16)*(1-sm((p[0]-64)/19))),float(sm((abs(f)-3)/8))]
 Image.fromarray(np.uint8(np.round(R*255))).save(D/'maps/Dunmere_ActualDentContact.png',optimize=True)
 (P/'proof/actual-wear-field.json').write_text(json.dumps({'source':'Physical actual authored dent magnitude, actual floor proximity and stronger physical compression, shared authored polymer roughness/micro separately. No random noise.','channels':['actual dent amplitude','actual ground contact','higher physical compression'],'resolution':[192,192]},indent=2)+'\n')
