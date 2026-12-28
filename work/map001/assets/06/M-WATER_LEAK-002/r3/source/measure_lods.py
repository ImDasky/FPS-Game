"""Derive lower closed index sets of exactly the same registered R2 vertices; measure projected geometry before enabling them. Pass the actual R2 lip-lens.json."""
from pathlib import Path
import numpy as np,json,sys
from PIL import Image,ImageDraw
from scipy.spatial import cKDTree
r=Path(__file__).resolve().parents[1];j=json.loads(Path(sys.argv[1]).read_text());V=np.array(j['base_rows']);X=V[:,:3]+V[:,3:6]*V[:,10,None];I=np.array(j['faces']);N,K=41,19;bp=2+(N-2)*K
rings=[[0]]+[list(range(1+(i-1)*K,1+i*K)) for i in range(1,N-1)]+[[bp-1]]
lo={};isbot=bp
for i,rr in enumerate(rings):
 for kk,k in enumerate(rr):
  if i in (0,N-1) or kk in (0,K-1):lo[k]=k
  else:lo[k]=isbot;isbot+=1
def gen(step,ids):
 T=[];ls=[(rr if len(rr)==1 else [rr[j]for j in ids])for rr in rings[::step]]
 for x,y in zip(ls[:-1],ls[1:]):
  if len(x)==1:T.extend([[x[0],y[k],y[k+1]]for k in range(len(y)-1)])
  elif len(y)==1:T.extend([[x[k],y[0],x[k+1]]for k in range(len(x)-1)])
  else:
   for k in range(len(x)-1):T.extend([[x[k],y[k],x[k+1]],[x[k+1],y[k],y[k+1]]])
 out=[]
 for aa in T:
  aa=list(aa);q=X[aa]
  if np.dot(np.cross(q[1]-q[0],q[2]-q[0]),V[aa[0],3:6])>0:aa=aa[::-1] # native clockwise
  out.extend([aa,[lo[k]for k in aa[::-1]]])
 return np.array(out)
def vol(I):
 p=X[I];return float(abs(np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6)*1e6)
J=gen(2,[0,3,6,9,12,15,18]); F=gen(4,[0,4,9,14,18]);o=X.mean(axis=0);sky=np.array([0,1,0]);views=[]
def project(v,L):
 dir=np.array(v,dtype=float);dir/=np.linalg.norm(dir);ax=np.cross(sky,dir);ax/=np.linalg.norm(ax);up=np.cross(dir,ax);c=L*840/(2*np.tan(np.radians(37.5)))
 return np.c_[(X-o)@ax*c+72,(X-o)@up*c+72]
def raster(at,I):
 frame=Image.new('L',(144,144));d=ImageDraw.Draw(frame)
 for tri in at[I]:d.polygon([tuple(t) for t in tri],fill=255)
 return np.array(frame)>127
def boundary(a):
 from scipy.ndimage import binary_erosion
 yy,xx=np.where(a ^ binary_erosion(a));return np.stack([xx,yy],axis=1)
for dd in [[.36,.34,1.],[-.56,.53,1.],[.67,.1,.55],[0.,.95,.15],[-.8,.3,1.],[.2,-.02,1.]]:
 for dist in [.30,.55,1.,1.72]:
  p=project(dd,2./dist);a=raster(p,I);bb=boundary(a);q={'direction':dd,'distance_m':dist,'sample_2x_msaa':True}
  for name,ii in [('mid',J),('far',F)]:
   b=raster(p,ii);bc=boundary(b);dt=max(cKDTree(bb).query(bc)[0].max(),cKDTree(bc).query(bb)[0].max())/2.
   q[name]={'IoU':float((a&b).sum()/(a|b).sum()),'max_edge_error_px':dt}
  views.append(q)
all_lods={'mid':J.tolist(),'far':F.tolist()};(r/'source/registered-lens-lod-indices.json').write_text(json.dumps(all_lods,separators=(',',':')))
out={'schema':'source-space silhouette proof only: true R2 near positions, no synthetic sparkle, no GPU performance assertion','near_triangles':len(I),'middle_triangles':len(J),'far_triangles':len(F),'same_vertex_table':True,'peak_volume_ml':{n:vol(z)for n,z in [('near',I),('mid',J),('far',F)]},'views':views,'gate':'technical study; subpixel geometry approximation does not certify reflected light or exact runtime chosen LOD'};(r/'evidence/registered-low-detail-geometry.json').write_text(json.dumps(out,indent=2)+'\n')
print(out['near_triangles'],out['middle_triangles'],out['far_triangles'],out['peak_volume_ml'],max(x['mid']['max_edge_error_px']for x in views),max(x['far']['max_edge_error_px']for x in views))
# Independent 3D distance: near vertices plus centroids against every retained actual lower triangle plane or edge.
def distance(P,I):
 tri=X[I];a,b,c=tri.transpose(1,0,2);ab=b-a;ac=c-a;n=np.cross(ab,ac);n/=np.linalg.norm(n,axis=1)[:,None]
 edge=[(v,w-v)for v,w in [(a,b),(b,c),(c,a)]];t=[]
 for start in range(0,len(P),16):
  pp=P[start:start+16,None,:];ap=pp-a;d=(ap*n).sum(-1);p0=pp-d[:,:,None]*n
  inside=np.ones(d.shape,bool)
  for e,h in edge:inside&=(np.cross(h,p0-e)*n).sum(-1)>=-1e-16
  rr=np.where(inside,d*d,np.inf)
  for e,v in edge:
   z=pp-e;f=np.clip((z*v).sum(-1)/(v*v).sum(-1),0,1);se=z-f[:,:,None]*v;rr=np.minimum(rr,(se*se).sum(-1))
  t.extend(np.sqrt(rr.min(1)).tolist())
 return max(t),float(np.mean(t))
P=np.vstack([X,X[I].mean(axis=1)]);dm,am=distance(P,J);df,af=distance(P,F)
out['near_vertices_and_triangle_centroids_sampled']=len(P);out['mid_signedless_sampled_max_m']=dm;out['mid_mean_m']=am;out['far_signedless_sampled_max_m']=df;out['far_mean_m']=af
out['native_lod_keys_m']=[max(.00008,dm),max(df,dm*1.4)];(r/'evidence/registered-low-detail-geometry.json').write_text(json.dumps(out,indent=2)+'\n');print('true 3d bounds',dm,df,' keys',out['native_lod_keys_m'])
