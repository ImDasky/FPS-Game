"""D-INTERSECTION-001 Calver Yard. Original watertight-footprint three-port Godot game module. Its preserved materials are project's actual CC0 originals. The geometric template is for a fictional game, not a civil design."""
from pathlib import Path
from calver_header import identify
import argparse,sys,hashlib,json,math,collections
import numpy as np
from PIL import Image
from scipy.spatial import Delaunay,cKDTree
from scipy.ndimage import map_coordinates
R=2.5;PS=16.;C=(10.5,1.5);NC=(10.5,14.5)
def points(t,r):return np.column_stack((t,r))
def footprint(near):
 h=.1 if near else .2;tp=np.linspace(0,math.pi/2,41 if near else 21)
 def line(a,b,n=None):
  a=np.array(a);b=np.array(b);m=n or math.ceil(np.linalg.norm(b-a)/h-1.e-7);return [(a+(b-a)*(i/m))for i in range(m)]
 # Corners as two separately reversible arcs, uniform angle at the true 2.5m radius. No false filled fourth port.
 a1=points(C[0]-R*np.cos(tp),C[1]+R*np.sin(tp));a2=points(NC[0]-R*np.sin(tp),NC[1]-R*np.cos(tp))
 outline=np.array(line((0,0),(8,0))+line((8,0),(8,1.5))+list(a1[:-1])+line((10.5,4),(16,4))+line((16,4),(16,12))+line((16,12),(10.5,12))+list(a2[:-1])+line((8,14.5),(8,16))+line((8,16),(0,16))+line((0,16),(0,0)))
 return outline
def inside(q):
 x=q[:,0];t=q[:,1];eps=1e-8;main=(x>=-eps)&(x<=8+eps)&(t>=-eps)&(t<=16+eps);side=(x>=8-eps)&(x<=16+eps)&(t>=4-eps)&(t<=12+eps)
 lower=(x>8)&(x<C[0])&(t>C[1])&(t<4)&((x-C[0])**2+(t-C[1])**2>R*R-eps)
 upper=(x>8)&(x<NC[0])&(t>12)&(t<NC[1])&((x-NC[0])**2+(t-NC[1])**2>R*R-eps)
 return main|side|lower|upper
def grid(x0,x1,t0,t1,h):
 xs=np.arange(x0+h/2,x1,h);ts=np.arange(t0+h/2,t1,h);return np.stack(np.meshgrid(xs,ts),axis=-1).reshape(-1,2)
def build_road(H,noise,near):
 h=.13 if near else .255;bd=footprint(near);q=grid(0,16,0,16,h);q=q[inside(q)]
 # Small original near-field wear zone at the east return: measured coarse-to-fine transition on the same registered asphalt photograph, not gratuitous per-vertex noise.
 center=np.array([8.90,4.64]);r0=np.linalg.norm((q-center)/[.61,.41],axis=1);q=q[r0>1.24];support=[]
 for s,lo,hi in ([(.010,-.01,.84),(.024,.86,1.08),(.055,1.10,1.25)]if near else[(.034,-.01,1.03),(.085,1.06,1.26)]):
  p=grid(center[0]-.85,center[0]+.85,center[1]-.6,center[1]+.6,s);dist=np.linalg.norm((p-center)/[.61,.41],axis=1);support.append(p[(dist>=lo)&(dist<=hi)])
 inf=np.vstack([q,*support]);inf=inf[cKDTree(bd).query(inf)[0]>h*.55];pts=np.vstack([bd,inf]);f=H.orient(pts,Delaunay(pts).simplices);f=f[inside(pts[f].mean(1))]
 es=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);edge,c=np.unique(np.sort(es,axis=1),axis=0,return_counts=True);bound={tuple(k)for k in edge[c==1]};expected={tuple(sorted((i,(i+1)%len(bd))))for i in range(len(bd))}
 assert bound==expected,(len(bound-expected),len(expected-bound),list(expected-bound)[:3])
 # Respect existing level R4 endpoints exactly; keep matching fixed photograph orientation across modular 4m streets.
 uv=np.c_[pts[:,0]*.4,pts[:,1]*.4];he=H.sample(noise,uv);rad=np.linalg.norm((pts-center)/[.61,.41],axis=1);band=np.clip((1.28-rad)/.43,0,1);amp=.0024+.0035*band;height=(he-.53)*amp;edge_dist=cKDTree(bd).query(pts)[0];ease=np.clip(edge_dist/.18,0,1);height*=ease*ease*(3-2*ease);height[:len(bd)]=0.
 # Native x/z 2D area is a separate independent check, does not depend on colliders.
 d=pts[f[:,1]]-pts[f[:,0]];e=pts[f[:,2]]-pts[f[:,0]];area=np.sum(d[:,0]*e[:,1]-d[:,1]*e[:,0])*.5;want=8*16+8*8+2*R**2*(1.-np.pi/4);assert abs(want-area)<.012,(want,area)
 v,fac=H.mesh(H.topxyz(pts,height),uv,f);return v,fac,{'actual_single_triangulated_road_area_m2':float(area),'analytic_including_both_returns_m2':float(want),'single_exterior_edges':len(bound),'nonmanifold_edges':int((c>2).sum()),'hero_asphalt_source_unit':'a .61x.41m radii patch, identical world-registered source UV, 10mm near sample density; broad surface .13m','single_mesh_collision_footprint':True,'actual_grade_range_mm':[1000*float(height.min()),1000*float(height.max())],'existing_three_8m_ports_m':[[[0,0],[8,0]],[[8,16],[0,16]],[[16,4],[16,12]]]}
def curvature(pre,name,near):
 # Register a 4m arc donor to a 3.927m quarter return, retaining real curb/sidewalk cross-section profile. No primitive strips for finish.
 p=pre.copy();u=p[:,0].copy();t=-p[:,2];angle=t*math.pi/8;co=np.cos(angle);si=np.sin(angle);rad=R-u;lower=name=='South'
 if lower:
  p[:,0]=C[0]-rad*co;p[:,2]=-(C[1]+rad*si);dU=np.c_[co,0*co,-si*-1];dT=np.c_[si,0*si,-co]
 else:
  # Independent destination at x10.5,z-12 -> x8,z-14.5.
  p[:,0]=NC[0]-rad*si;p[:,2]=-(NC[1]-rad*co);dU=np.c_[si,0*si,-co];dT=np.c_[-co,0*co,-si]
 # Jacobian in source +X,+Y,+Z; dT is unit direction of increasing authored -Z.
 j0=dU;j2=-dT;scale=rad*math.pi/8;src=pre[:,3:6]
 N=j0*src[:,0,None]+np.c_[0*src[:,0],src[:,1],0*src[:,0]]+j2*(src[:,2]/scale)[:,None];N=N/np.maximum(1e-14,np.linalg.norm(N,axis=1)[:,None]);p[:,3:6]=N
 tt=pre[:,8:11];T=j0*tt[:,0,None]+np.c_[0*tt[:,0],tt[:,1],0*tt[:,0]]+j2*(tt[:,2]*scale)[:,None];T-=N*np.sum(N*T,axis=1)[:,None];T/=np.maximum(1e-14,np.linalg.norm(T,axis=1)[:,None]);p[:,8:11]=T
 # Source basis +X and +Z orientation for both exact transforms; a determinant change would require reversing winding.
 det=j0[:,0]*j2[:,2]-j0[:,2]*j2[:,0];assert det.min()>.99999,(lower,det.min(),det.max())
 return p
def main():
 ap=argparse.ArgumentParser()
 for k in ['hollis','palmer','foundation','asphalt-height','out']:ap.add_argument('--'+k,type=Path,required=True)
 a=ap.parse_args();sys.path.insert(0,str(a.hollis.resolve()));sys.path.append(str(a.palmer.resolve()));import form_hollis as H;from build_curve import read,subd
 H.MATS.update({'Limestone':(.38,.34,.27,0,.78),'Kerf':(.20,.19,.17,0,.81),'Footpath':(.32,.31,.29,0,.76),'FootJoint':(.23,.22,.20,0,.81)});hsrc=np.asarray(Image.open(a.asphalt_height),float)/65535;assert hsrc.shape==(2048,2048)
 meta={'asset_id':'D-INTERSECTION-001','name':'Calver Yard level three-port junction','engine':'Godot 4.8; 3D native game asset. Initial construction checkpoint; not performance approval, not a navigable real facility.','scale':'m +Y up, -Z forward','material_donors':'original existing licensed Asphalt033, medieval blocks limestone and Concrete040 shared with adjacent pavement','tiers':{}}
 for near in [True,False]:
  tier='Near'if near else'Far';road,tri,shape=build_road(H,hsrc,near);roles=[('Carriageway','Asphalt',road,tri)]
  for des,nat,mat0,mat1 in [('Curb','D-CURB-001','Limestone','Kerf'),('Walk','D-SIDEWALK-001','Footpath','FootJoint')]:
   pr=read(a.foundation/(nat+'-'+tier+'.glb'));nseg=40 if near else 20
   for i,(vv,ff) in enumerate(pr):
    # Bend actual material-resolved geometry; slice long sidefaces before bending.
    spl,fa,_=subd(vv.copy(),ff,nseg)
    for label in ['South','North']:
     weg=curvature(spl,label,near);nm=label+des+('Body'if not i else'Joint');roles.append((nm,mat0 if i==0 else mat1,weg,fa))
  path=a.out/('CalverYard-'+tier+'.glb');z=identify(path,'CalverYard'+tier,H.glb(path,roles));z['single_road']=shape;meta['tiers'][tier]=z;print(tier,z['total_triangles'],z['bytes'],z['sha256'],flush=True)
 (a.out/'geometry-register.json').write_text(json.dumps(meta,indent=2)+'\n')
if __name__=='__main__':main()
