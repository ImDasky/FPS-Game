"""Test closed manifold/orientation, physical sheet thickness and blind bed strictly on imported Godot arrays.
Usage: python check_shell.py EXPORTED_QA_DIR. No source-side contour/functions to assume success."""
from pathlib import Path
import numpy as np,json,sys
from collections import Counter
r=Path(sys.argv[1]);out={}
for tier in ('Near','Far'):
 d=json.loads((r/('Niche-'+tier+'.geometry.json')).read_text())
 v=np.array(d['vertices']);tri=np.array(d['indices']).reshape(-1,3)[:,[0,2,1]]
 n=np.array(d['normals']);uv=np.array(d['uv']);a,b,c=v[tri].transpose(1,0,2);e1=b-a;e2=c-a;cr=np.cross(e1,e2);length=np.linalg.norm(cr,axis=1)
 unit=cr/length[:,None]
 uniq,weld=np.unique(np.round(v,6),axis=0,return_inverse=True);it=weld[tri]
 Ed=Counter((i,j) for t in it for i,j in zip(t,np.roll(t,-1)))
 defects=sum(not(Ed[(j,i)]==1 and count==1) for (i,j),count in Ed.items())
 tt=uv[tri];ua,ub,uc=tt.transpose(1,0,2);s=ub-ua;t=uc-ua;areas=s[:,0]*t[:,1]-s[:,1]*t[:,0]
 # First hits on a two-sided ray. Duplicate coplanar faces at shared native edges are counted once.
 def ray(p,d):
  p=np.array(p);d=np.array(d);h=np.cross(np.broadcast_to(d,e2.shape),e2);det=np.einsum('ij,ij->i',e1,h);inv=np.zeros_like(det);np.divide(1,det,out=inv,where=abs(det)>1e-10);sp=p-a
  uu=np.einsum('ij,ij->i',sp,h)*inv;q=np.cross(sp,e1);vv=(q@d)*inv;ts=np.einsum('ij,ij->i',e2,q)*inv
  js=np.where((abs(det)>1e-10)&(uu>=-1.e-6)&(vv>=-1.e-6)&(uu+vv<=1+1e-6)&(ts>1e-6))[0]
  hits=[]
  for j in js[np.argsort(ts[js])]:
   if not hits or abs(hits[-1][0]-ts[j])>1e-5:hits.append((ts[j],abs(unit[j]@d)))
  return hits
 beds=[];flats=[]
 for x in (.68,.787,1.001,1.216,1.345):
  for y in (.966,1.15,1.44,1.778):
   aa=ray((x,y,.32),(0,0,-1));assert len(aa)==4,(tier,x,y,aa);depths=np.array([.32-h[0] for h in aa]);assert np.max(abs(depths-[.044,.032,.013,0]))<.00002;beds.append(depths.tolist())
 for x in (.12,.24,.318,1.71,1.834):
  for y in (.477,.81,1.55,2.41):
   aa=ray((x,y,.32),(0,0,-1));assert len(aa)==4;depths=np.array([.32-h[0] for h in aa]);assert np.max(abs(depths-[.15,.138,.013,0]))<.00002;flats.append(depths.tolist())
 transverse=[]
 for dx in (-1,1):
  for y in (1.02,1.217,1.433,1.657):
   for z in (.073,.081,.09,.099,.110,.12):
    aa=ray((1,y,z),(dx,0,0));assert len(aa)>=2;transverse.append((aa[1][0]-aa[0][0])*aa[0][1]*1000)
 crown=[]
 for x in np.linspace(.72,1.28,13):
  for z in (.078,.091,.109):
   aa=ray((x,1.53,z),(0,1,0));assert len(aa)>=2;crown.append((aa[1][0]-aa[0][0])*aa[0][1]*1000)
 assert not defects and np.all(length>1e-9) and np.all(abs(areas)>1e-12)
 assert min(transverse)>11.2 and max(transverse)<12.8 and min(crown)>11.1 and max(crown)<12.9,(tier,min(transverse),max(transverse),min(crown),max(crown))
 out[tier]={'weld_um_edges':len(Ed)//2,'nonmanifold_or_winding_defects':defects,'nonzero_triangles':len(tri),'UV0_degenerate':int(np.sum(abs(areas)<=1e-12)),'bed_4_surfaces_samples':len(beds),'bed_z_layers_m':[.044,.032,.013,0.],'flat_4_surfaces_samples':len(flats),'flat_z_layers_m':[.15,.138,.013,0.],'jamb_thickness_samples':len(transverse),'true_local_thickness_jamb_mm':list(map(float,[min(transverse),max(transverse)])),'arch_thickness_samples':len(crown),'true_local_thickness_crown_mm':list(map(float,[min(crown),max(crown)]))}
f=r/'real-shell-and-manifold.json';f.write_text(json.dumps(out,indent=2)+'\n');print(out)
