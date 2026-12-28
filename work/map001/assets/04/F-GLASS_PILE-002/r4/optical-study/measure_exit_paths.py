"""Independent diagnostic using Blender BVHTree on actual shipped triangles: why a bounded single opaque-background lookup diverges from a physical dielectric. No game GPU image or claim of optical perfection."""
from pathlib import Path
import bpy,json,math,statistics
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
names=['AmberHeel','SeafoamFinish','OliveShoulder','FlintPanel','HoneyFoot']
def prep(n):
 v=[];t=[];vn=[];f=[];ft=[];fn=[]
 for l in (P/f'production/meshes/Near_{n}.obj').read_text().splitlines():
  if l.startswith('v '):v.append(Vector(tuple(map(float,l[2:].split()))))
  elif l.startswith('vt '):t.append(Vector(tuple(map(float,l[3:].split()))))
  elif l.startswith('vn '):vn.append(Vector(tuple(map(float,l[3:].split()))))
  elif l.startswith('f '):
   trip=[[int(z)-1 for z in k.split('/')]for k in l[2:].split()];f.append(tuple(q[0]for q in trip));ft.append(tuple(q[1]for q in trip));fn.append(tuple(q[2]for q in trip))
 img=bpy.data.images.load(str(P/f'production/maps/{n}_WallCaliper.png'));img.colorspace_settings.name='Non-Color';pix=list(img.pixels);return(v,t,vn,f,ft,fn,BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0.),pix,img.size[0])
def refr(d,n,eta):
 co=-d.dot(n);v=1-eta*eta*(1-co*co)
 if v<0:return None
 return (eta*d+(eta*co-math.sqrt(v))*n).normalized()
def reflect(d,n):return(d-2*d.dot(n)*n).normalized()
def bc(P,a,b,c):
 e=b-a;f=c-a;q=P-a;d00=e.dot(e);d01=e.dot(f);d11=f.dot(f);d20=q.dot(e);d21=q.dot(f);den=d00*d11-d01*d01
 if den<1e-20:return [1,0,0]
 b=(d11*d20-d01*d21)/den;c=(d00*d21-d01*d20)/den;return [1-b-c,b,c]
def quant(v,p):
 v=sorted(v);k=(len(v)-1)*p;i=int(k);return (1-k+i)*v[i]+(k-i)*v[min(i+1,len(v)-1)]
G={k:prep(k)for k in names};godot=lambda p:Vector((p[0],p[2],-p[1]));eye=godot((.088,-.201,.169));target=godot((-.006,.01,.004));F=(target-eye).normalized();R=F.cross(Vector((0.,1.,0.))).normalized();U=R.cross(F).normalized();W=336;H=228;flen=51;eps=.0000004
data={k:{'physical_mm':[],'runtime_mm':[],'first_exit_TIR':0,'any_TIR':0,'leaves_toward_nonfloor':0,'over_runtime_4mm':0,'over_four_bounces':0,'geometric_miss':0,'camera_samples':0,'xy_error_mm':[],'incident_error_degrees':[]}for k in names}
for y in range(H):
 for x in range(W):
  V=(F+R*((x+.5-W/2)*36/W/flen)+U*((H/2-y-.5)*36/W/flen)).normalized();first=None
  for n,g in G.items():
   p,gn,idx,dd=g[6].ray_cast(eye,V)
   if p is not None and (first is None or dd<first[3]):first=p,gn,idx,dd,n
  if first is None:continue
  p,gn,i,d0,k=first;data[k]['camera_samples']+=1;g=G[k];w=bc(p,*[g[0][ii]for ii in g[3][i]]);uv=sum((g[1][ii]*ww for ii,ww in zip(g[4][i],w)),Vector((0.,0.)));nn=sum((g[2][ii]*ww for ii,ww in zip(g[5][i],w)),Vector((0.,0.,0.))).normalized()
  if gn.dot(V)>0:gn=-gn
  if nn.dot(gn)<0:nn=-nn
  # Geometric surface normals for ray topology; inferred flat-slab travel uses same normal so comparisons isolate missing exit surfaces.
  dr=refr(V,gn,1/1.51);pi=g[7];size=g[8];ii=max(0,min(size-1,int(uv.x*size)));jj=max(0,min(size-1,int(uv.y*size)));depth=float(pi[(jj*size+ii)*4])*.008;edge=1 if uv.y>.765 else 0;virtual=depth*(1+.76*edge)/max(.48,abs(gn.dot(dr)));endP=p+dr*virtual;current=p.copy();inside=dr.copy();distance=0.;bounces=0;exitdir=None;valid=True
  for j in range(6):
   q,ng,ix,dist=g[6].ray_cast(current+inside*eps,inside)
   if q is None:valid=False;break
   distance+=(q-current).length;outward=ng if inside.dot(ng)>0 else -ng;out=refr(inside,-outward,1.51);current=q
   if out is None:
    if j==0:data[k]['first_exit_TIR']+=1
    bounces+=1;inside=reflect(inside,outward)
   else:exitdir=out;break
  if bounces:data[k]['any_TIR']+=1
  if not valid:data[k]['geometric_miss']+=1;continue
  if exitdir is None:data[k]['over_four_bounces']+=1;continue
  data[k]['physical_mm'].append(distance*1000);data[k]['runtime_mm'].append(virtual*1000)
  if distance-virtual>.004:data[k]['over_runtime_4mm']+=1
  if exitdir.y>=-.00001:data[k]['leaves_toward_nonfloor']+=1
  else:
   landing=current+exitdir*(-current.y/exitdir.y);pred=endP+V*(-endP.y/V.y);data[k]['xy_error_mm'].append((landing-pred).length*1000)
  data[k]['incident_error_degrees'].append(math.degrees(V.angle(exitdir)))
report={}
for k,row in data.items():
 report[k]={}
 for key,v in row.items():
  if isinstance(v,list):report[k][key+'_p50_p95']=[round(quant(v,q),4) for q in [.5,.95]] if v else []
  else:report[k][key]=v
print(json.dumps(report,indent=2));out={'scope':'Ray traversal of the actual closed native OBJ with geometric facets and IOR 1.51, through up to 6 interfaces, compared with the bounded near shader surrogate in exactly the hero camera. No actual game renderer, GPU output, illumination measurement, or spectral calibration. Nothing about real glass handling.','sample_grid':[W,H],'data':report};(P/'optical-study/actual-exit-vs-slab.json').write_text(json.dumps(out,indent=2)+'\n')
