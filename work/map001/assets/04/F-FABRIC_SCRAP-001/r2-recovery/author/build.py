"""Larkwell fresh R2-recovery original utility linen offcut. Real continuous thin cloth material shell with turned-under hem, shallow grouped drape, clustered fine torn fibers. Inert game art; no actual historical R1 byte claim or textile simulation."""
from pathlib import Path
from collections import Counter
from scipy.interpolate import PchipInterpolator
import numpy as np,math,json
from PIL import Image
P=Path(__file__).resolve().parents[1];D=P/'production';pi=np.pi
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
# Nonperiodic torn boundary profiles authored at physical mm stations, no random noise.
U=np.linspace(-1,1,15);V=np.linspace(-1,1,13)
ztop=PchipInterpolator(U,[-5,-2,1,2.4,-1.3,1.8,4.2,2.1,-3.2,-1.7,1.5,-.4,-3.8,-1.7,-5.8])
zbot=PchipInterpolator(U,[2.8,1.6,.1,-.6,0,.6,-.4,-1.2,-.2,.5,1.3,.6,2.1,3.2,6.7])
xleft=PchipInterpolator(V,[8.8,5.5,2.6,0.4,1.5,-2.2,.5,-1.2,-3.5,-.5,2.2,4.7,9.9])
xright=PchipInterpolator(V,[-5.8,-3,-2.1,.4,-2.4,-1.6,1.1,-.4,-4.6,-2.2,.7,-4.5,-9.])
# Short tear nicks specifically placed along frayed region, actual edge cut lines.
nicks=[(-.88,.045,1.6),(-.79,.026,1.2),(-.61,.039,2.5),(-.47,.022,1.4),(-.32,.034,3.2),(-.23,.022,1.0),(.10,.045,2.8),(.23,.025,1.8),(.40,.034,2.4),(.63,.027,1.6),(.77,.034,2.8)]
def xy(u,v):
 x=-110+(u+1)*110+(1-u)*.5*float(xleft(v))+(1+u)*.5*float(xright(v))
 n=sum(-d*max(0,1-abs(u-a)/w)for a,w,d in nicks)
 z=-72+(v+1)*72+(1-v)*.5*float(zbot(u))+(1+v)*.5*(float(ztop(u))+n)
 return x,z
def height(x,z,u,v,flat=False):
 if flat:return .31,0.
 # broad shallow fabric drape with a few nonperiodic localized crease runs; tight troughs and continuous slack edges.
 h=.31;field=0.
 specs=[(-39,-10,49,-.10,5.0,6.8),(24,23,52,.28,4.8,8.1),(54,-36,38,-.29,4.8,4.6),(-73,39,29,.42,4.5,5.2),(-10,51,34,-.18,3.9,3.4)]
 for cx,cz,L,k,w,A in specs:
  t=(x-cx)/L;dist=z-(cz+k*(x-cx)+3.0*math.sin(t*1.4))
  env=math.exp(-(t*t)**2);d=env*(A*math.exp(-.5*(dist/w)**2)+A*.14*math.exp(-.5*((dist+1.9*w)/(w*.7))**2))
  field+=d
 # localized curled torn corners stay low, no stiff tent.
 h+=field + 6.5*float(sm((v-.69)/.31))*math.exp(-((u+.72)/.38)**2)+4.2*float(sm((u-.63)/.37))*math.exp(-((v-.37)/.45)**2)
 # The actual continuous bound edge is raised enough to accommodate its true folded-under return, then drapes to floor.
 de=(v+1)*72;hem=1.60+.19*math.sin(2.1*u+.25)+.16*math.exp(-((u+.60)/.29)**2)
 anchor=1-float(sm((de-6.2)/11.0));h=hem*anchor+h*(1-anchor)
 h+=.30*math.exp(-.5*((de-3.5)/1.0)**2)*float(sm((1-abs(u))/.1))
 return h,field
def point(u,v,flat=False):
 x,z=xy(u,v);h,field=height(x,z,u,v,flat)
 return np.array([x,h,z])
def material_uv(x,z):return(.5+x/270.7081392677,.5+z/271.2999880314)
def build(far=False,flat=False):
 nu=32 if far else 54;nv=22 if far else 38
 u=np.sort(np.r_[np.linspace(-1,1,nu),[a for a,w,d in nicks],[a-w for a,w,d in nicks],[a+w for a,w,d in nicks]])
 ux=[float(u[0])]
 for x in u[1:]:
  if x-ux[-1]>.002:ux.append(float(x))
 ux[-1]=1.;u=np.array(ux)
 v=np.sort(np.r_[np.linspace(-1,1,nv),[-.96,-.925,-.875,-.80,.89,.96]])
 vx=[float(v[0])]
 for x in v[1:]:
  if x-vx[-1]>.002:vx.append(float(x))
 vx[-1]=1.;v=np.array(vx)
 rows=[];coords=[];regions=[]
 # Real turned-under surviving hem: free underfold -> physical curved 180-degree return -> main sheet.
 if not flat:
  dists=([6.1,3.2,0.]if far else [6.1,4.7,2.7,1.2,0.])
  angles=np.linspace(pi,0,5 if far else 9)[1:-1]
  for d in dists:
   R=[];C=[]
   for a in u:
    x,z=xy(a,-1);upper=height(x,z,a,-1)[0];rad=.61+.045*math.cos(3*a)
    h=upper-2*rad+.055*(d/6.1)*math.sin(9*a)
    R.append([x,h,z+d]);C.append(material_uv(x,z-2.0*rad*pi-d))
   rows.append(R);coords.append(C);regions.append('under_return')
  for theta in angles:
   R=[];C=[]
   for a in u:
    x,z=xy(a,-1);upper=height(x,z,a,-1)[0];rad=.61+.045*math.cos(3*a)
    R.append([x,upper-rad*(1-math.cos(theta)),z-rad*math.sin(theta)]);C.append(material_uv(x,z-rad*theta))
   rows.append(R);coords.append(C);regions.append('actual_curved_hem_return')
 start_main=len(rows)
 for a in v:
  R=[];C=[]
  for b in u:
   x,z=xy(b,a);y,vv=height(x,z,b,a,flat)
   R.append([x,y,z]);C.append(material_uv(x,z))
  rows.append(R);coords.append(C);regions.append('main_cloth')
 M=np.array(rows);C=np.array(coords);m,n=M.shape[:2]
 # True paired thickness normal to local cloth surface, through actual curved hem orientation.
 du=np.empty_like(M);dv=np.empty_like(M);du[:,1:-1]=M[:,2:]-M[:,:-2];du[:,0]=M[:,1]-M[:,0];du[:,-1]=M[:,-1]-M[:,-2];dv[1:-1]=M[2:]-M[:-2];dv[0]=M[1]-M[0];dv[-1]=M[-1]-M[-2]
 normal=np.cross(dv,du);normal/=np.maximum(np.linalg.norm(normal,axis=2,keepdims=True),1e-12)
 # A fine woven linen sheet, visibly actual thin edge rather than paper-solid thick slab.
 th=np.array([.49 if k!='main_cloth' else .62 for k in regions]);A=M+normal*th[:,None,None]/2;B=M-normal*th[:,None,None]/2;V0=np.concatenate((A.reshape(-1,3),B.reshape(-1,3)),axis=0)
 # Ensure actual geometry physically grounded by global min, not wishful declared contact.
 dy=float(V0[:,1].min());V0[:,1]-=dy;M[:,:,1]-=dy
 faces=[];uvs=[];tex=[];ids={};tags=[];comp=[]
 def uv(a):
  key=tuple(np.round(a,8))
  if key not in ids:ids[key]=len(tex);tex.append(key)
  return ids[key]
 def tri(k,q,tag):faces.append(tuple(k));uvs.append(tuple(uv(w)for w in q));tags.append(tag)
 def quad(k,q,tag):tri((k[0],k[1],k[2]),(q[0],q[1],q[2]),tag);tri((k[0],k[2],k[3]),(q[0],q[2],q[3]),tag)
 for side in (0,1):
  o=side*m*n
  for i in range(m-1):
   for j in range(n-1):
    k=(o+i*n+j,o+(i+1)*n+j,o+(i+1)*n+j+1,o+i*n+j+1)
    q=(C[i,j],C[i+1,j],C[i+1,j+1],C[i,j+1])
    if side:k=(k[0],k[3],k[2],k[1]);q=(q[0],q[3],q[2],q[1])
    quad(k,q,regions[i])
 # Close actual thin fabric edge by side wall triangles. Side UV strip reserved along donor chart perimeter.
 boundary=[(0,j)for j in range(n)]+[(i,n-1)for i in range(1,m)]+[(m-1,j)for j in range(n-2,-1,-1)]+[(i,0)for i in range(m-2,0,-1)]
 for j,(a,b)in enumerate(boundary):
  c,d=boundary[(j+1)%len(boundary)];k0=a*n+b;k1=c*n+d
  # Body top main faces winding boundary reversed? test closed exact manifold.
  f=(k0,k1,m*n+k1,m*n+k0)
  u0=.015+.97*j/len(boundary);u1=.015+.97*(j+1)/len(boundary)
  q=((u0,.981),(u1,.981),(u1,.992),(u0,.992));quad(f,q,'actual_thin_torn_edge')
 # Real fine short clustered frays at torn edges, tapered closed individual strand bodies; no uniformly spaced thick strings.
 fibers=[]
 if not flat:
  # Distinct dense clusters along torn upper boundary, and local one torn right side. Far preserves key silhouette groups.
  clusters=[(-.83,.010,6),(-.59,.012,7),(-.30,.010,8),(.12,.010,7),(.40,.011,7),(.73,.009,6)]
  fray_pts=[]
  for ix,(uc,step,count)in enumerate(clusters):
   for j in range(count):
    if far and j%3!=0:continue
    a=uc+(j-(count-1)/2)*step;fray_pts.append((a,1.,ix,j))
  for j in range(8):
   if far and j%3!=0:continue
   fray_pts.append((1.,.29+(j-3.5)*.022,6,j))
  for a,b,ix,j in fray_pts:
   x,z=xy(a,b);pos=point(a,b);pos[1]-=dy
   # strand root is actually embedded into physical edge by ~ .22mm, restricted root anchor only.
   direction=np.array([.0,0.,1.])if b==1 else np.array([1.,0.,0.])
   side=np.array([1.,0.,0.])if b==1 else np.array([0.,0.,-1.])
   L=.78+.29*((ix*3+j*5)%7)
   R=.050+.012*((ix+j)%3)
   lift=[.06,.16,.28,.43,.64][(ix+2*j)%5]
   pts=[];std=[];offs=len(V0);cc=0
   for k,t in enumerate(np.linspace(0,1,4 if far else 5)):
    c0=pos+direction*(-.25+L*t)+side*(.26*math.sin(t*(1.6+((j+ix)%3)*.34))*(.55 if j%2 else -1))+np.array([0,lift*math.sin(t*pi*.77),0]);c0[1]=max(.13,c0[1])
    rr=R*(1-.58*t);ring=[]
    for phi in np.linspace(0,2*pi,4 if far else 6,endpoint=False):
     p=c0+rr*(side*math.cos(phi)+np.array([0,1,0])*math.sin(phi));ring.append(p)
    pts.extend(ring);std.append(c0)
   nr=4 if far else 6;ns=len(std);V0=np.vstack([V0,np.array(pts),std[0],std[-1]])
   u0,v0=material_uv(x,z);root=len(V0)-2;tip=len(V0)-1
   for k in range(ns-1):
    for a0 in range(nr):
     b0=(a0+1)%nr
     f=(offs+k*nr+a0,offs+k*nr+b0,offs+(k+1)*nr+b0,offs+(k+1)*nr+a0)
     # fix actual fiber face orientation by checking outward from local ring center.
     q=((u0+.004*a0/nr,v0-.004+.008*k/ns),(u0+.004*(a0+1)/nr,v0-.004+.008*k/ns),(u0+.004*(a0+1)/nr,v0-.004+.008*(k+1)/ns),(u0+.004*a0/nr,v0-.004+.008*(k+1)/ns))
     if float(np.dot(np.cross(V0[f[1]]-V0[f[0]],V0[f[2]]-V0[f[0]]),V0[f[0]]-std[k]))<0:f=f[::-1];q=q[::-1]
     quad(f,q,'actual_fine_fiber')
   for k0,cen,sign in [(0,root,-1),(ns-1,tip,1)]:
    for a0 in range(nr):
     b0=(a0+1)%nr;f=(cen,offs+k0*nr+a0,offs+k0*nr+b0)
     q=((u0,v0),(u0+.002*math.cos(2*pi*a0/nr),v0+.002*math.sin(2*pi*a0/nr)),(u0+.002*math.cos(2*pi*b0/nr),v0+.002*math.sin(2*pi*b0/nr)))
     if float(np.dot(np.cross(V0[f[1]]-V0[f[0]],V0[f[2]]-V0[f[0]]),direction*sign))<0:f=f[::-1];q=q[::-1]
     tri(f,q,'actual_fiber_cap')
   fibers.append({'root_mm':std[0].tolist(),'tip_mm':std[-1].tolist(),'radius_mm':R,'length_mm':L,'root_embed_mm':.25,'cluster':ix})
 return V0*.001,np.array(faces),np.array(uvs),np.array(tex),tags,{'surface_rows':m,'cols':n,'main_surface_row':start_main,'actual_paired_thickness_mm':[float(th.min()),float(th.max())],'actual_floor_shift_mm':dy,'fiber_count':len(fibers),'fibers':fibers,'actual_hem_folded_under_return':not flat,'actual_folded_overhang_return_nominal_median_mm':6.1}
def write(V,faces,uvs,U,tags,path):
 ed=Counter((int(a),int(b))for f in faces for a,b in zip(f,np.roll(f,-1)));bad=[(a,b)for(a,b),n in ed.items()if n!=1 or ed.get((b,a),0)!=1];assert not bad,(path,len(bad),bad[:8])
 a,b,c=np.moveaxis(V[faces],1,0);cr=np.cross(b-a,c-a);fn=cr/np.maximum(np.linalg.norm(cr,axis=1,keepdims=True),1e-20);vol=np.einsum('ij,ij->i',np.cross(a,b),c).sum()/6
 assert vol>0,vol
 ar=np.linalg.norm(cr,axis=1).min()/2;AX=U[uvs[:,1]]-U[uvs[:,0]];BX=U[uvs[:,2]]-U[uvs[:,0]];ux=np.abs(AX[:,0]*BX[:,1]-AX[:,1]*BX[:,0]).min()/2;assert ar>1e-15 and ux>1e-14,(ar,ux)
 neigh=[[]for _ in V]
 for i,f in enumerate(faces):
  for x in f:neigh[x].append(i)
 ns=[];nm={};ids=[]
 for i,f in enumerate(faces):
  row=[]
  for x in f:
   k=np.array(neigh[x]);n=cr[k[(fn[k]@fn[i])>=np.cos(np.deg2rad(53))]].sum(axis=0);n/=np.linalg.norm(n);key=tuple(np.round(n,7))
   if key not in nm:nm[key]=len(ns);ns.append(n)
   row.append(nm[key])
  ids.append(row)
 with path.open('w')as out:
  out.write('# Larkwell original utility linen offcut, new R2 recovery candidate. Actual physical fabric sheet, real folded hem and tiny clustered frayed fibers.\n')
  for v in V:out.write('v '+' '.join('%.9f'%x for x in v)+'\n')
  for u in U:out.write('vt '+' '.join('%.9f'%x for x in u)+'\n')
  for n in ns:out.write('vn '+' '.join('%.9f'%x for x in n)+'\n')
  for f,u,n in zip(faces,uvs,ids):out.write('f '+' '.join(f'{i+1}/{j+1}/{k+1}'for i,j,k in zip(f,u,n))+'\n')
 return {'verts':len(V),'triangles':len(faces),'bounds_m':[V.min(axis=0).tolist(),V.max(axis=0).tolist()],'minimum_abs_UV_area':float(ux),'minimum_triangle_area_m2':float(ar),'actual_material_volume_m3':float(vol),'oriented_manifold_directed_edges':len(ed),'actual_face_regions':dict(Counter(tags))}
if __name__=='__main__':
 out={}
 for k,far,flat in [('Near',False,False),('Far',True,False),('SmoothNear',False,True),('SmoothFar',True,True)]:
  V,F,U,UV,tag,d=build(far,flat);d.update(write(V,F,U,UV,tag,(P/'proof/controls'if flat else D/'meshes')/f'SM_URB_Larkwell_{k}.obj'));out[k]=d;print(k,d['triangles'],d['bounds_m'],d['fiber_count'],flush=True)
 (P/'proof/source-geometry.json').write_text(json.dumps(out,indent=2)+'\n')
