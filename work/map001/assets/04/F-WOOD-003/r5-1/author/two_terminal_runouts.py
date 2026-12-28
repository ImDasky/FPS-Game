"""F-WOOD-003 R5.1: two physically continuous grain-runout shoulders on the actual R3 OBJ.
Only the short terminal strip is refined. UVs are inherited by linear subdivision.
Never displace the rest of the board. No synthetic random noise, asset replacement or detached hair cards.
Usage: python two_terminal_runouts.py --r3-meshes <.../r3/production/meshes>
"""
from pathlib import Path
from collections import defaultdict,Counter
import argparse,hashlib,json,math
import numpy as np
from scipy.spatial import ConvexHull
from scipy.interpolate import RegularGridInterpolator
P=Path(__file__).resolve().parents[1]
pa=argparse.ArgumentParser();pa.add_argument('--r3-meshes',type=Path,required=True);args=pa.parse_args();out=P/'production/meshes';out.mkdir(exist_ok=True,parents=True)
T0=[0,.05,.091,.146,.178,.218,.242,.264,.293,.347,.382,.406,.441,.467,.493,.55,.626,.69,.731,.765,.781,.84,.91,1.]
def station(n,ext):return sorted(set(np.linspace(0,1,n).round(7).tolist()+ext))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rn(t):
 p=args.r3_meshes/f'SM_Avenwood_{t}.obj';v=[];uv=[];f=[];uvs=[];roles=[]
 assert sha(p)=={'Near':'7b24d313cce76209de0cc3efc6fab053e3fc38b2486e67c3ca4efc6c98a73d76','Far':'2e17657bb45cbf4463fb50b4dd51d6a247ad1df060a3c7a64df982b7050b109b'}[t]
 for ln in p.read_text().splitlines():
  a=ln.split()
  if not a:continue
  if a[0]=='v':v.append(list(map(float,a[1:4])))
  if a[0]=='vt':uv.append(list(map(float,a[1:3])))
  if a[0]=='f':
   ids=[tuple(int(n)-1 for n in x.split('/')) for x in a[1:4]];f.append(tuple(q[0]for q in ids));coords=np.array([uv[q[1]]for q in ids]);uvs.append(coords)
   x,y=coords.mean(0);x*=512;y=(1-y)*512
   roles.append(('end_a'if x<160 else'end_b')if y>398 else ('upper'if x<180 else'lower'if x<353 else'long_a'if x<400 else'long_b'))
 s=station(46 if t=='Near'else 32,[.22,.648,.68,.81,.86,.93]);u=station(24 if t=='Near'else 12,T0)
 meta=[(i,j,h)for h in (0.,1.)for i in s for j in u];G=lambda p,c,w:np.exp(-((p-c)/w)**2)
 meta.extend((1.,j,.38+.23*G(j,.80,.13)-.11*G(j,.31,.14))for j in u[1:-1]);assert len(meta)==len(v)
 return np.array(v),f,np.array(uvs),roles,np.array(meta),sha(p)
def local_refine(v,f,uv,roles,meta,step,tier):
 v=list(v);meta=list(meta);split={}
 for face in f:
  m=np.array([meta[j]for j in face]); (lo_s,lo_t),(hi_s,hi_t)=m[:,:2].min(0),m[:,:2].max(0)
  if hi_s<(.928 if step==0 else .958) or not any(hi_t>=a and lo_t<=b for a,b in [(.421,.529),(.705,.834)]):continue
  for i,j in zip(face,np.roll(face,-1)):
   ai,aj=meta[i],meta[j];ss,tt=(ai[:2]+aj[:2])/2
   if ss<.927 or not(.428<=tt<=.520 or .729<=tt<=.810):continue
   dx,dt=abs(ai[0]-aj[0]),abs(ai[1]-aj[1])
   if tier=='Near' and .450<=tt<=.505 and ss>=.957:
    if dt<.006 and dx<.020:continue
   elif tier=='Far' and step==1:
    if ss<.960 or not(.454<=tt<=.519 or .731<=tt<=.756) or dt<.007:continue
   elif dx<(.020 if tier=='Near'else .034) and dt<(.014 if tier=='Near'else .024):continue
   k=tuple(sorted((i,j)))
   if k in split:continue
   split[k]=len(v);v.append((v[i]+v[j])/2);meta.append((meta[i]+meta[j])/2)
 nf=[];nuv=[];nr=[]
 for face,us,role in zip(f,uv,roles):
  mids=[split.get(tuple(sorted((face[j],face[(j+1)%3]))))for j in range(3)];sel=[j for j,md in enumerate(mids)if md is not None]
  if not sel:pats=[(0,1,2)]
  elif len(sel)==1:
   j=sel[0];pats=[(j,3+j,(j+2)%3),(3+j,(j+1)%3,(j+2)%3)]
  elif len(sel)==2:
   j=next(i for i in range(3)if i in sel and (i-1)%3 in sel)
   pats=[(j,3+j,3+(j-1)%3),(3+j,(j+1)%3,(j+2)%3),(3+j,(j+2)%3,3+(j-1)%3)]
  else:pats=[(0,3,5),(3,1,4),(5,4,2),(3,4,5)]
  ids=list(face)+mids;tx=[*us]+[(us[j]+us[(j+1)%3])/2 for j in range(3)]
  for item in pats:nf.append(tuple(ids[i]for i in item));nuv.append([tx[i]for i in item]);nr.append(role)
 return np.array(v),nf,np.array(nuv),nr,np.array(meta)
def cm(v,f):
 tri=v[f];a,b,c=tri[:,0],tri[:,1],tri[:,2];w=np.einsum('ij,ij->i',a,np.cross(b,c));return ((a+b+c)*w[:,None]).sum(0)/(4*w.sum()),w.sum()/6
def sm(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def taper(x,w):
 a=np.abs(x)/w;return np.where(a<1,(1-a*a)**2,0.)
def offsets(meta,tier,orig):
 s,v,h=meta.T
 # Fiber bundles follow grain lengthwise. One tip retains its upper skin; the other splits at a LOWER ledge.
 # Profile is compactly supported: earlier body, other shoulder, support contacts not touched.
 f1=sm((s-.915)/.085);q1=sm((s-.951)/.049);f2=sm((s-.933)/.067);q2=sm((s-.954)/.046)
 t1=.472-(.008*(1-f1));t2=.769-(.008*(1-f2))
 # Half-width of the principal crest is ~1.2mm. A rounded rectangular crown prevents a
 # tapered single apex; its shorter neighbor leaves the wood at the middle rather than top of the ply.
 def band(t,half,cap):
  return taper(np.maximum(np.abs(t)-cap,0.),half-cap)
 core=band(v-t1,.0165,.0045);secondary=band(v-(t1+.021),.010,.0025)
 cleft=taper(v-(t1+.012),.007);n1=taper(v-(t1+.039),.014)
 b2=taper(v-t2,.022);n2=taper(v-(t2-.026),.015)
 hi=.29+.64*h+.14*4.*h*(1-h)
 mid=.26+.74*np.exp(-((h-.43)/.26)**2)
 x=q1*(.0027*core*hi+.00165*secondary*mid-.00072*cleft*(.52+.48*h)-.0012*n1*(.60+.40*h))+q2*(.0047*b2*(.95-.70*h*h)-.0017*n2*(.55+.45*(1-h)))
 y=f1*(.00050*core*(.18+.82*h)+.00025*secondary*mid-.00029*cleft*h-.00046*n1*h)+f2*(.00048*b2*h-.00068*b2*(1-h)-.00046*n2*h)
 z=np.zeros_like(x)
 # Follow the original curved grain tangent as the tip extends; extending horizontally through a
 # cupped 3-mm plank would fold the end back through its own lower surface.
 ss=station(46 if tier=='Near'else 32,[.22,.648,.68,.81,.86,.93]);tt=station(24 if tier=='Near'else 12,T0)
 layers=orig[:2*len(ss)*len(tt)].reshape(2,len(ss),len(tt),3)
 grad=np.gradient(layers,ss,axis=1); points=meta[:,:2]
 for j in (1,2):
  Sl=grad[:,:,:,j]/grad[:,:,:,0]
  low=RegularGridInterpolator((ss,tt),Sl[0])(points);high=RegularGridInterpolator((ss,tt),Sl[1])(points);g=low*(1-h)+high*h
  if j==1:y+=x*g
  else:z+=x*g
 return np.column_stack((x,y,z))
def write(t,v,f,uv,roles):
 f=np.array(f);raw=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);areas=np.linalg.norm(raw,axis=1)*.5;assert min(areas)>1e-14
 sums=defaultdict(lambda:np.zeros(3))
 for face,n,r in zip(f,raw,roles):
  for i in face:sums[(i,r)]+=n
 keys=sorted(sums);index={k:i+1 for i,k in enumerate(keys)}
 ukeys=sorted(set(tuple(n)for n in np.round(uv.reshape(-1,2),10)));uindex={k:i+1 for i,k in enumerate(ukeys)}
 p=out/f'SM_Avenwood_{t}.obj'
 with p.open('w')as file:
  file.write('# F-WOOD-003 R5.1. Two integrally carved sheared runouts. +Y up, metres. R4 material.\n'+'o Avenwood_'+t+'\n')
  for row in v:file.write('v %.8f %.8f %.8f\n'%tuple(row))
  for row in ukeys:file.write('vt %.10f %.10f\n'%tuple(row))
  for k in keys:file.write('vn %.8f %.8f %.8f\n'%tuple(sums[k]/np.linalg.norm(sums[k])))
  for face,u,role in zip(f,uv,roles):file.write('f '+' '.join(f'{vi+1}/{uindex[tuple(np.round(tu,10))]}/{index[(vi,role)]}'for vi,tu in zip(face,u))+'\n')
 edges=defaultdict(list)
 for tri in f:
  for i,j in zip(tri,np.roll(tri,-1)):edges[tuple(sorted((i,j)))].append((i,j))
 err=sum(len(e)!=2 or e[0]!=(e[1][1],e[1][0]) for e in edges.values());assert err==0
 return sha(p),err,areas.min()*1e6
report={}
for tier in ('Near','Far'):
 orig,f0,u0,r0,m0,pin=rn(tier);v,f,uv,roles,meta=orig.copy(),f0,u0,r0,m0
 for step in range(2):v,f,uv,roles,meta=local_refine(v,f,uv,roles,meta,step,tier)
 delta=offsets(meta,tier,orig);v2=v+delta;f=np.array(f);mov=np.linalg.norm(delta,axis=1)>0
 assert np.array_equal(v2[~mov],v[~mov]);mask=(meta[:,0]<.915)|(((meta[:,1]<.425)|(meta[:,1]>.530))&((meta[:,1]<.70)|(meta[:,1]>.84)))
 assert not np.any(mov[mask])
 # Shear faces almost parallel to grain expose long fibers, unlike a true cross-cut.
 # Select by actual oriented facet, bounded parametrically to the one corrected upper shoulder.
 # Project only these 3D sides into the already-pinned long-fibre UV islands; the original R4 PNGs do not change.
 remap=0;faces=np.asarray(f);va=v2[faces];norm=np.cross(va[:,1]-va[:,0],va[:,2]-va[:,0]);norm/=np.linalg.norm(norm,axis=1,keepdims=True)
 for j,(face,role) in enumerate(zip(faces,roles)):
  tm=meta[face].mean(0)
  if role!='end_b' or not (.449<tm[1]<.511) or abs(norm[j,2])<.56:continue
  xyz=va[j];length=(xyz[:,0]-.126)+.43*(xyz[:,1]-.033);depth=(xyz[:,1]-.033)-.43*(xyz[:,0]-.126)
  xx=(376. if norm[j,2]>0 else 418.)+1280*depth;yy=207.-1280*length
  candidate=np.column_stack((xx/512,1.-yy/512))
  area=abs(np.linalg.det(np.stack([candidate[1]-candidate[0],candidate[2]-candidate[0]])))
  # Avoid singular projections and avoid drifting into atlas gutters.
  if area<1e-10 or (xx.min()<361 or xx.max()>389) and (xx.min()<405 or xx.max()>433) or yy.min()<10 or yy.max()>390:continue
  uv[j]=candidate;remap+=1
 assert remap>=2,(tier,remap)
 digest,err,mina=write(tier,v2,f,uv,roles);origcm,oldv=cm(orig,np.array(f0));newcm,newv=cm(v2,f)
 hull=ConvexHull(v2[v2[:,1]<.00016][:,[0,2]]);margin=-np.max(hull.equations[:,:2]@newcm[[0,2]]+hull.equations[:,2])
 report[tier]={'vertices':len(v2),'original_vertices':len(orig),'triangles':len(f),'original_triangles':len(f0),'added_faces':len(f)-len(f0),'genuine_longitudinal_shear_uv_triangles':remap,'modified_original_vertices':int(mov[:len(orig)].sum()),'untouched_original_vertices':int((~mov[:len(orig)]).sum()),'all_unchanged_outside_two_ribbons':True,'dimensions_mm':(np.ptp(v2,axis=0)*1000).tolist(),'original_dimensions_mm':(np.ptp(orig,axis=0)*1000).tolist(),'volume_cm3':newv*1e6,'old_volume_cm3':oldv*1e6,'center_shift_mm':float(np.linalg.norm(origcm-newcm)*1000),'min_contact_hull_margin_mm':float(margin*1000),'edge_errors':err,'minimum_triangle_area_mm2':mina,'max_pos_delta_mm':(delta.max(0)*1000).tolist(),'min_pos_delta_mm':(delta.min(0)*1000).tolist(),'base_sha256':pin,'source_sha256':digest}
 assert err==0 and margin>.001 and newv>0 and abs(newv/oldv-1)<.004
 # Exact positions from the final written coordinate precision for independent sectional street proof (not an asset).
 print(tier,report[tier])
(P/'proof/form-metrics.json').write_text(json.dumps(report,indent=2)+'\n')
