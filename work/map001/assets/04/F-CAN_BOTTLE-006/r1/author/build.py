"""Alderkin original static discarded flattened oval metal tin, lid absent. Inert fictional environment art, not real construction/manufacture.
Real low oval open cavity, closed recessed foot, warped rolled rim and actual folded side seam. Native metres, +Y up."""
from pathlib import Path
from scipy.interpolate import PchipInterpolator
from collections import Counter
import numpy as np,math,json
from PIL import Image
P=Path(__file__).resolve().parents[1];D=P/'production';pi=np.pi
# path parameter, longitudinal half span, lateral half span, elevation in mm; original art silhouette.
K=np.array([[0.,2.8,1.9,2.8],[.08,12.,8.5,2.55],[.18,27.,18.,2.2],[.27,40.,26.8,1.7],[.37,49.6,32.7,.6],[.44,53.7,35.5,0.],[.49,55.2,37.,.8],[.54,56.8,38.,3.1],[.60,57.8,38.3,7.],[.67,57.6,38.0,11.2],[.75,56.7,37.4,15.1],[.83,55.9,36.8,19.0],[.90,56.0,36.6,22.4],[.94,57.0,37.4,23.55],[.97,57.3,37.8,24.35],[1.,56.65,37.12,24.64]],float)
F=[PchipInterpolator(K[:,0],K[:,i])for i in range(1,4)]
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def ad(t):return (t+pi)%(2*pi)-pi
seam_angle=-.57
# art-defined real local compression: mouth collapse side, side dent diagonal folds, actual narrow seam fold.
def surface(s,t,clean=False,noseam=False):
 rx,rz,y=(float(f(s))for f in F);c=math.cos(t);v=math.sin(t)
 # Oval footprint slightly irregular base and side, common nominal source.
 rx*=1+.008*math.sin(3*t+.7)*float(sm((s-.18)/.32));rz*=1+.009*math.cos(3*t-.4)*float(sm((s-.18)/.32))
 radial=0.;dy=0.;seam=0.
 if not clean:
  side=float(sm((s-.50)/.45))
  collapse=-9.7*math.exp(-.5*(ad(t-1.22)/.58)**2)-5.8*math.exp(-.5*(ad(t+.83)/.39)**2)-3.9*math.exp(-.5*(ad(t-.10)/.42)**2)+1.3*math.exp(-.5*(ad(t+2.40)/.54)**2)
  dy+=(collapse-2.35*math.exp(-.5*(ad(t-1.69)/.15)**2))*((max(0,y)/24.64)**1.16) if s>=.44 else 0.
  # Side-wall localized nonuniform crease and inward fold, no random noise or uniform dent filter.
  for tc,sc,ww,ss,A,bend in [(1.15,.79,.34,.15,-6.3,.45),(.22,.73,.27,.12,-3.6,-.6),(-1.23,.74,.31,.14,-4.2,.52),(2.47,.84,.29,.11,-2.7,-.40)]:
   u=(s-sc)/ss;theta=ad(t-(tc+bend*np.tanh(u)))
   radial+=math.exp(-u*u)*(A*math.exp(-.5*(theta/ww)**2)-A*.36*math.exp(-.5*((theta-ww*1.4)/(ww*.73))**2))
  radial+=side*(-3.1*math.exp(-.5*(ad(t-1.22)/.43)**2)+2.1*math.exp(-.5*(ad(t+1.84)/.37)**2))
  # Actual raised folded overlap seam with adjacent recessed line, vertical fade at foot and top bead.
  c0=seam_angle+.08*math.sin((s-.50)*7.0);d=ad(t-c0)
  e=float(sm((s-.47)/.10))*float(sm((.965-s)/.10))
  seam=(0. if noseam else e)*(1.85*math.exp(-.5*(d/.040)**2)+.68*math.exp(-.5*((d-.067)/.026)**2)-.59*math.exp(-.5*((d+.055)/.036)**2));radial+=seam
  # Locally folded-in actual lid-absent rim with flattened torn-looking remnant, smoothly bent nonfunctional.
  mouth=float(sm((s-.89)/.11));radial-=mouth*2.0*math.exp(-.5*(ad(t-1.69)/.14)**2)
  radial*=float(sm((s-.44)/.12))
 # Same angular ellipse directions; true nested material side shells. Refined apparent dents not painted.
 f=1+radial/max(18.,rz);x=rx*c*f;z=rz*v*f;y+=dy
 return np.array([x,max(0,y),z]),radial,dy,seam
def build(far=False,clean=False,noseam=False):
 n=44 if far else 84;ns=21 if far else 38
 s=np.sort(np.r_[np.linspace(0,1,ns),K[:,0],[.91,.955,.985]]);keep=[0.]
 for x in s[1:]:
  if x-keep[-1]>.0015:keep.append(float(x))
 if 1-keep[-1]>.000001:keep[-1]=1.
 s=np.array(keep)
 t=np.sort(np.r_[np.linspace(-pi,pi,n,endpoint=False),[seam_angle+x for x in(-.12,-.08,-.04,0,.04,.075,.11,.15)]])
 # remove adjacent arbitrary spikes, while retaining actual close seam stations
 t=np.array([x for i,x in enumerate(t)if i==0 or x-t[i-1]>.008]);n=len(t);m=len(s)
 O=np.array([[surface(float(a),float(b),clean,noseam)[0]for b in t]for a in s])
 I=O.copy();T=np.array([.38+.20*float(1-sm((a-.38)/.15))+.60*float(sm((a-.90)/.10))for a in s])
 # Bottom physically nested in height, side inward in same radial ray (perfectly paired triangle diagonal).
 for i,a in enumerate(s):
  angle=float(sm((a-.34)/.23))*pi/2;rad=O[i,:,::2];den=np.maximum(np.linalg.norm(rad,axis=1),1e-6)
  I[i,:,::2]=rad*(1-T[i]*np.sin(angle)/den)[:,None]
  I[i,:,1]+=T[i]*np.cos(angle)
 # Rounded actual rolled mouth lip crown joins the real outer and inner wall. Profile arch with 3 rings.
 mid=[]
 for f in (.25,.50,.75):
  M=(1-f)*O[-1]+f*I[-1];height=.62*math.sin(pi*f)
  for j,a in enumerate(t):
   # Flatten crown at the genuinely bent crumpled rim, not a uniform idealized torus.
   h=height*(1-.65*math.exp(-.5*(ad(a-1.69)/.18)**2))if not clean else height
   M[j,1]+=h
  mid.append(M)
 V=np.concatenate((O.reshape(-1,3),I.reshape(-1,3),np.array(mid).reshape(-1,3),np.array([[0,2.8,0],[0,3.38,0]])),axis=0)*.001
 # actual body geometry is single closed wall-thickness material topology, opening remains empty.
 faces=[];UV=[];tex=[];ids={};tags=[]
 def uv(a):
  k=tuple(np.round(a,8))
  if k not in ids:ids[k]=len(tex);tex.append(k)
  return ids[k]
 def face(v,q,tag):faces.append(v);UV.append(tuple(uv(w)for w in q));tags.append(tag)
 def quad(v,q,tag):face((v[0],v[1],v[2]),(q[0],q[1],q[2]),tag);face((v[0],v[2],v[3]),(q[0],q[2],q[3]),tag)
 # UV outer and inner share actual angular metric but distinct vertical chart strips.
 def chart(i,j,side):
  theta=t[j]if j<n else pi
  return(.035+.93*(theta+pi)/(2*pi),.025+.43*s[i]+(.49 if side else 0.))
 for side in (0,1):
  o=side*m*n
  for i in range(m-1):
   for j in range(n):
    k=(j+1)%n
    vi=(o+i*n+j,o+i*n+k,o+(i+1)*n+k,o+(i+1)*n+j)
    ui=(chart(i,j,side),chart(i,j+1,side),chart(i+1,j+1,side),chart(i+1,j,side))
    # In current x/z angular around Y, above winding? volume test verifies. Keep same diagonal for both shell faces.
    if side==0:vi=(vi[0],vi[3],vi[2],vi[1]);ui=(ui[0],ui[3],ui[2],ui[1])
    quad(vi,ui,'inner'if side else'outer')
 # Closed nested bottom center fans, independent outer and inner material surfaces.
 for side in (0,1):
  o=side*m*n;i0=2*m*n+3*n+side
  for j in range(n):
   k=(j+1)%n;a=t[j];b=t[k];cx=.50;cy=.012+.49*side
   vi=(i0,o+j,o+k);q=((cx,cy),(cx+.014*math.cos(a),cy+.009*math.sin(a)),(cx+.014*math.cos(b),cy+.009*math.sin(b)))
   if side==1:vi=vi[::-1];q=q[::-1]
   face(vi,q,'bottom_inner'if side else'bottom_outer')
 # actual rolled rim uses shared outer/inner terminal vertices with intermediate physical crown bands
 rings=[(m-1)*n,2*m*n,2*m*n+n,2*m*n+2*n,m*n+(m-1)*n]
 for i in range(len(rings)-1):
  o=rings[i];k0=rings[i+1]
  for j in range(n):
   k=(j+1)%n;theta=t[j];nx=t[j+1]if j+1<n else pi
   a=.035+.93*(theta+pi)/(2*pi);b=.035+.93*(nx+pi)/(2*pi)
   vi=(o+j,o+k,k0+k,k0+j);q=((a,.968+i*.006),(b,.968+i*.006),(b,.968+(i+1)*.006),(a,.968+(i+1)*.006))
   # top outer boundary with winding above is outward j->k? reverse only if gate catches.
   vi=vi[::-1];q=q[::-1];quad(vi,q,'rolled_rim')
 faces=np.array(faces);UV=np.array(UV);tex=np.array(tex)
 d={'rings_body':m,'angular_stations':n,'actual_outer_inner_pairs':m*n,'actual_outer_inner_paired_distance_mm_range':[float(np.linalg.norm(I-O,axis=2).min()),float(np.linalg.norm(I-O,axis=2).max())],'actual_mouth_outer_height_mm_range':[float(O[-1,:,1].min()),float(O[-1,:,1].max())],'actual_mouth_inner_bound_mm':[I[-1].min(axis=0).tolist(),I[-1].max(axis=0).tolist()],'actual_open_top_has_no_lid':True,'actual_rolled_rim_added_material_crown_rings':3}
 return V,faces,UV,tex,tags,d
def write(V,faces,uvs,U,tags,path):
 ed=Counter((int(a),int(b))for f in faces for a,b in zip(f,np.roll(f,-1)));bad=[(a,b)for(a,b),n in ed.items()if n!=1 or ed.get((b,a),0)!=1];assert not bad,(path,len(bad),bad[:4])
 a,b,c=np.moveaxis(V[faces],1,0);cr=np.cross(b-a,c-a);fn=cr/np.maximum(np.linalg.norm(cr,axis=1,keepdims=True),1e-20);vol=np.einsum('ij,ij->i',np.cross(a,b),c).sum()/6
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
   k=np.array(neigh[x]);n=cr[k[(fn[k]@fn[i])>=np.cos(np.deg2rad(50))]].sum(axis=0);n/=np.linalg.norm(n);key=tuple(np.round(n,7))
   if key not in nm:nm[key]=len(ns);ns.append(n)
   row.append(nm[key])
  ids.append(row)
 with path.open('w')as out:
  out.write('# Alderkin actual open crushed flattened oval lid-absent tin, original environmental art.\n')
  for v in V:out.write('v '+' '.join('%.9f'%x for x in v)+'\n')
  for u in U:out.write('vt '+' '.join('%.9f'%x for x in u)+'\n')
  for n in ns:out.write('vn '+' '.join('%.9f'%x for x in n)+'\n')
  for f,u,n in zip(faces,uvs,ids):out.write('f '+' '.join(f'{i+1}/{j+1}/{k+1}'for i,j,k in zip(f,u,n))+'\n')
 return {'verts':len(V),'triangles':len(faces),'bounds_m':[V.min(axis=0).tolist(),V.max(axis=0).tolist()],'minimum_abs_UV_area':float(ux),'minimum_triangle_area_m2':float(ar),'actual_material_wall_volume_m3':float(vol),'oriented_manifold_directed_edges':len(ed),'actual_face_regions':dict(Counter(tags))}
if __name__=='__main__':
 out={}
 for k,far,clean,noseam in [('Near',False,False,False),('Far',True,False,False),('SmoothNear',False,True,False),('SmoothFar',True,True,False),('SeamlessNear',False,False,True)]:
  V,faces,uvs,U,t,d=build(far,clean,noseam);d.update(write(V,faces,uvs,U,t,(P/'proof/controls'if clean or noseam else D/'meshes')/f'SM_URB_Alderkin_{k}.obj'));out[k]=d
  print(k,d['triangles'],d['bounds_m'],d['actual_mouth_outer_height_mm_range'],flush=True)
 (P/'proof/source-geometry.json').write_text(json.dumps(out,indent=2)+'\n')
 R=np.zeros((192,192,3))
 for i in range(192):
  v=1-(i+.5)/192;s=np.clip(((v-.025)% .49)/.43,0,1)
  for j in range(192):
   theta=-pi+2*pi*np.clip(((j+.5)/192-.035)/.93,0,1);p,r,dy,seal=surface(float(s),float(theta))
   R[i,j]=[float(sm((abs(r)+abs(dy)*.5)/8)),float((1-sm((p[1]-1)/8))*sm((s-.34)/.20)),float(sm(abs(seal)/1.5))]
 Image.fromarray(np.uint8(np.round(R*255))).save(D/'maps/Alderkin_ActualDeformContact.png',optimize=True)
 (P/'proof/actual-wear-field.json').write_text(json.dumps({'source':'Real authored side compression/height, actual bottom-contact and physical folded seam displacement (not randomized noise), additional exact licensed metal donor channels separate.','channels':['actual physical deformation','actual ground contact','actual seam ridge'],'resolution':[192,192]},indent=2)+'\n')
