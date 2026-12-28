"""A-WALL-008 Wicklow Court: three actual individually dressed weather stones, not one flat plane.
Floor-supported and in metre-native X-right, Y-up, +Z-outside. A genuine supplier 16-bit field is
registered to UV0 over subtle hand-ground wear, stopped scribed grooves and two localized arris losses.
Source relief range is an original artistic scale choice, not a measured quarry displacement.
An exact standard ordered OBJ writer preserves primary UVs and analytic smooth bevel normals."""
from pathlib import Path
import sys,hashlib,math,json
import numpy as np
from PIL import Image
height,root=map(Path,sys.argv[1:3]);h=hashlib.sha256(height.read_bytes()).hexdigest()
assert h=='18f7556d90ea400c180547d74caddfaf8dc6d3fd7ece9061b5544058e2a5f200'
a=np.asarray(Image.open(height));assert a.shape==(2048,2048) and a.dtype==np.uint16;den=65535
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# Real plan cuts abut through two intentional 5mm joints. The recessed center stone takes footfall;
# side seats carry the fixed glazing clear of splashback. Walking profile remains in the center.
stones=[('Left',.873,1.351,-.020,.267,.061,.012,.0049,0,.115,.590),
        ('Walk',1.356,2.688,-.023,.314,.017,.014,.0031,1,.319,.210),
        ('Right',2.693,3.114,-.020,.273,.068,.011,.0049,3,.593,.524)]
def ease(v):v=max(0.,min(1.,v));return v*v*(3.-2.*v)
def stock(u,v):
 x=(u%1)*2048-.5;y=(v%1)*2048-.5;i=math.floor(x);j=math.floor(y);fx=x-i;fy=y-j
 return ((float(a[j%2048,i%2048])*(1-fx)+float(a[j%2048,(i+1)%2048])*fx)*(1-fy)+(float(a[(j+1)%2048,i%2048])*(1-fx)+float(a[(j+1)%2048,(i+1)%2048])*fx)*fy)/den
def UV(s,x,z):
 name,l,r,re,fr,dep,rad,bev,rot,u,v=s;dx=x-l;dz=z-re
 ux,uy=[(dx,dz),(-dz,dx),(-dx,-dz),(dz,-dx)][rot];return (u+ux/2.,v+uy/2.)
def cutn(s,x,z):
 n,l,r,re,fr,dep,rad,bev,*_=s
 if n=='Walk':
  # Two individually chipped spots at the raised street-side edge, not stochastic all-over noise.
  holes=[(1.594,.018,.010,.0065),(2.348,.012,.029,.0047)]
 else:holes=[]
 dx=0
 for pos,lo,hi,d in holes:
  off=x-pos;t=abs(off)/(hi if off>=0 else lo)
  if t<1:dx+=d*(1-t*t)**2
 k=ease((z-fr+.016)/.016)
 return dx*k,dx*.43*k
def top(s,x,z):
 n,l,r,re,fr,dep,rad,bev,*_=s;u,v=UV(s,x,z)
 # No invented photography: this physical height reads the same nominal 2m UV crop as the four existing maps.
 raw=max(-.34,min(.34,stock(u,v)-.638));ed=min(x-l,r-x,z-re,fr-z)
 ramp=ease(ed/.012);amp=.0018 if n!='Walk' else .00085
 q=dep-(.018 if n=='Walk' else .031)*(z-re)+raw*ramp*amp
 if n=='Walk':
  # Retained slightly proud borders, low area at the genuinely travelled central crossing.
  q-=.00215*math.exp(-((x-2.07)/.365)**2-((z-.130)/.126)**2)
  # Two shallow stopped wheel-cut slip scores. Taper ends without a black line on the colour stock.
  k=ease(min(x-l-.047,r-x-.065)/.032)
  for center in [.221,.236]:
   t=abs(z-center)/.00215
   if t<1:q-=.00138*(.5+.5*math.cos(math.pi*t))*k
 return q-cutn(s,x,z)[1]
def norm(v):
 k=math.sqrt(sum(c*c for c in v));return tuple(c/k for c in v)
def topnm(s,x,z):
 e=.00010;return norm((-(top(s,x+e,z)-top(s,x-e,z))/(2*e),1,-(top(s,x,z+e)-top(s,x,z-e))/(2*e)))
class Obj:
 def __init__(self):self.v={};self.n={};self.t={};self.faces=[];self.group=''
 def idx(self,seq,data):
  v=tuple(round(x,7) for x in data);return seq.setdefault(v,len(seq)+1)
 def tri(self,p0,p1,p2,hint):
  points=[p0,p1,p2];pa,pb,pc=(x[0] for x in points)
  delta=tuple(b-a for a,b in zip(pa,pb));eta=tuple(b-a for a,b in zip(pa,pc))
  cr=(delta[1]*eta[2]-delta[2]*eta[1],delta[2]*eta[0]-delta[0]*eta[2],delta[0]*eta[1]-delta[1]*eta[0]);assert sum(z*z for z in cr)>1e-20,(self.group,pa,pb,pc)
  if sum(x*y for x,y in zip(cr,hint))<0:points[1],points[2]=points[2],points[1]
  self.faces.append((self.group,[(self.idx(self.v,p),self.idx(self.t,t),self.idx(self.n,n)) for p,t,n in points]))
 def quad(self,p0,p1,p2,p3,h):self.tri(p0,p1,p2,h);self.tri(p0,p2,p3,h)
 def write(self,p):
  with p.open('w') as f:
   f.write('# Wicklow Court original threshold | metres | supplier Worn Rock Natural 01 CC0 | 3 physical stone pieces, one reusable shared surface\no '+p.stem+'\n')
   for lab,q in [('v',self.v),('vt',self.t),('vn',self.n)]:
    for v in q:f.write(lab+' '+' '.join(f'{x:.7f}' for x in v)+'\n')
   prior=None
   for g,rows in self.faces:
    # Group labels in authored receipt retain each piece. Deliberately one Godot material role.
    if prior!=g:f.write('# physical component '+g+'\n');prior=g
    f.write('f '+' '.join('/'.join(map(str,row)) for row in rows)+'\n')
  return {'triangles':len(self.faces),'positions':len(self.v),'normals':len(self.n),'sha256':sha(p),'bytes':p.stat().st_size}
def emit(s,far,mesh):
 n,l,r,re,fr,dep,rad,bev,*_=s;mesh.group=n
 # Parametric edge chart generates exact rolled plan corners and continuous one-piece triangles; no Booleans.
 step=.052 if far else .0135
 xs=list(np.linspace(l,r,math.ceil((r-l)/step)+1))
 if n=='Walk':
  xs.extend([l+.047,l+.062,l+.079,r-.065,r-.081,r-.097])
  for k,lo,hi in [(1.594,.018,.010),(2.348,.012,.029)]:xs.extend([k-lo,k-.5*lo,k,k+.5*hi,k+hi])
 xs=sorted(set(round(float(x),7) for x in xs));U=[(x-l)/(r-l) for x in xs]
 inner=np.linspace(re+rad,fr-rad,math.ceil((fr-re-2*rad)/step)+1);seg=4 if far else 8
 zz=list(inner)
 for j in range(seg+1):
  t=j*(math.pi/2)/seg;zz.extend([re+rad-rad*math.cos(t),fr-rad+rad*math.cos(t)])
 if n=='Walk':
  for c in [.221,.236]:zz.extend(c+.00215*vv for vv in ([-1.,-.5,0.,.5,1.] if far else [-1.,-.72,-.39,0.,.39,.72,1.]))
 zz=sorted(set(round(float(x),7) for x in zz))
 def plan(u,z,off):
  rr=rad-off;dx=0.;zo=z
  if z<re+rad-1e-10 or z>fr-rad+1e-10:
   cen=re+rad if z<re+rad else fr-rad
   q=min(1.,abs(z-cen)/rad);zo=cen+(z-cen)*rr/rad;dx=rr*(1.-math.sqrt(max(0.,1.-q*q)))
  xa=l+off+dx;xb=r-off-dx;xo=xa+(xb-xa)*u;clip=cutn(s,xo,zo)[0];return xo,zo-clip,zo
 def point(i,j):
  x,z,nom=plan(U[i],zz[j],bev);u,v=UV(s,x,z);return((x,top(s,x,nom),z),(u,1-v),topnm(s,x,nom))
 px=[[point(i,j) for j in range(len(zz))] for i in range(len(xs))];nu=len(U);nv=len(zz)
 for i in range(nu-1):
  for j in range(nv-1):mesh.quad(px[i][j],px[i+1][j],px[i+1][j+1],px[i][j+1],(0,1,0))
 edges=[(i,0) for i in range(nu)]+[(nu-1,j) for j in range(1,nv)]+[(i,nv-1) for i in range(nu-2,-1,-1)]+[(0,j) for j in range(nv-2,0,-1)]
 # Profile around true curved top, flat vertical body and dressed lower edge.
 profiles=[('top',k*math.pi/2/(3 if far else 7)) for k in range((3 if far else 7)+1)]
 profiles+= [('base',k*math.pi/2/(2 if far else 4)) for k in range((2 if far else 4)+1)]
 rings=[]
 for section,phi in profiles:
  off=bev*(1-math.sin(phi)) if section=='top' else .00090*(1-math.cos(phi))
  if off<1e-15:off=0.
  positions=[plan(U[i],zz[j],off) for i,j in edges]
  ring=[]
  for k,(x,z,nom) in enumerate(positions):
   y=top(s,x,nom)-bev*(1-math.cos(phi)) if section=='top' else .00090*(1-math.sin(phi))
   prev=positions[k-1];nex=positions[(k+1)%len(positions)]
   h1=norm((x-prev[0],0.,z-prev[1]));h2=norm((nex[0]-x,0.,nex[1]-z));direction=norm(tuple(a+b for a,b in zip(h1,h2)));normal_xz=(direction[2],0,-direction[0])
   if section=='top':
    e=topnm(s,x,nom);normal=norm(tuple(e[d]*math.cos(phi)+normal_xz[d]*math.sin(phi) for d in range(3)))
   else:normal=norm((normal_xz[0]*math.cos(phi),-math.sin(phi),normal_xz[2]*math.cos(phi)))
   u,v=UV(s,x,z);ring.append(((x,y,z),(u,1-v),normal))
  rings.append(ring)
 for r0,r1 in zip(rings,rings[1:]):
  for i,p in enumerate(r0):
   j=(i+1)%len(r0);pts=[r0[i],r0[j],r1[j],r1[i]]
   # Separate developed perimeter chart for the side, no collapsed horizontal UV strips on vertical faces.
   # Its chart origin for each physically separate stone is shared continuously except hidden rear-left seam.
   # Build station distance along this ring and developed height relative to baseline.
   if i==0:dist=0.
   dd=math.dist(pts[0][0],pts[1][0]);pp=[]
   for el,at in zip(pts,[dist,dist+dd,dist+dd,dist]):pp.append((el[0],(.271+at/2.,.317+(el[0][1]-.01)/2.),el[2]))
   q=norm(tuple(sum(x[2][d] for x in pp) for d in range(3)));mesh.quad(*pp,q);dist+=dd
 # Absolutely flat underside, seated directly on genuine player grade; creates a closed boundary.
 xc=(l+r)/2.;zc=(re+fr)/2.;uc,vc=UV(s,xc,zc);p=((xc,0.,zc),(uc,1-vc),(0,-1,0));last=rings[-1]
 for i,a in enumerate(last):
  b=last[(i+1)%len(last)];ua,va=UV(s,a[0][0],a[0][2]);ub,vb=UV(s,b[0][0],b[0][2]);mesh.tri(p,(a[0],(ua,1-va),(0,-1,0)),(b[0],(ub,1-vb),(0,-1,0)),(0,-1,0))
 return {'part':n,'limits_x_m':[l,r],'limits_z_m':[re,fr],'floor_y_m':0.,'nominal_rear_height':dep,'grid_columns':nu,'grid_rows':nv,'plan_radius':rad,'top_arris_radius':bev}
def main():
 out={'asset':'A-WALL-008','revision':'r1','units':'metres, +Y up, +Z street','source_height_sha256':h,'all_shared_scan_channels_aligned':'Original nominal 2m supplier field; artist-scaled amplitude only; not measured quarry geology.','pair_of_intentional_joints_mm':[5,5],'walk_top_scribe_centres_z_m':[.221,.236],'nominal_scribe_depth_mm':1.38,'actual_source_sections':{}}
 for label,far in [('Near',False),('Far',True)]:
  o=Obj();parts=[emit(s,far,o) for s in stones];n='SM_URB_WicklowThreeWeatherstones'+('_LOD1' if far else '')+'_008.obj';out['actual_source_sections'][label]=o.write(root/'native'/n)|{'three_real_stones':parts}
 (root/'checks/original-weather-stones.json').write_text(json.dumps(out,indent=2)+'\n');print(out['actual_source_sections']['Near']['triangles'],out['actual_source_sections']['Far']['triangles'])
if __name__=='__main__':main()
