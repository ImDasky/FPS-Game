"""Original K-CERAMIC_TILE-002 actual quarry/unglazed ceramic source and metric measured registered profile. Source-derived real grout paths, true shallow tile edge/lippage/wear relief; no artificial geometry boost, recolor, random noise or fake parallax. Structured continuous source-following near lattice with exact fixed .565m patch boundaries; true Far joint-preserving reduced geometry with same Near perimeter. Runtime remaining micro normal separates geometrical baseline from original measured optical normal."""
from pathlib import Path
import json,hashlib,sys,math
import numpy as np
from scipy.ndimage import gaussian_filter,gaussian_filter1d,median_filter,map_coordinates
from scipy.signal import find_peaks
from scipy.spatial import Delaunay,cKDTree
from scipy.stats import qmc
from PIL import Image
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';R=json.loads((E/'official-photography.json').read_text());S=R['files'];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
H=2048; W=2260.; N=4; CELL=W/N; bounds=np.linspace(0,W,N+1)
def get(k):
 f=P/S[k]['file'];assert sha(f)==S[k]['sha256'];return f
raw=np.asarray(Image.open(get('Displacement')));assert raw.dtype==np.uint16 and raw.shape==(H,H);depth=raw.astype(float)/65535.;nor=np.asarray(Image.open(get('nor_gl')),dtype=float)/127.5-1.; arm=np.asarray(Image.open(get('arm')),dtype=np.uint8);rgb=np.asarray(Image.open(get('Diffuse')),dtype=np.uint8);assert all(x.shape[:2]==(H,H) for x in [nor,arm,rgb]); cal=[]
for sigma in [.7,1.,1.5,2.,4.]:
 dy,dx=np.gradient(gaussian_filter(depth,sigma,mode='wrap'),W/H);tx=gaussian_filter(-nor[...,0]/nor[...,2].clip(.15),sigma,mode='wrap');ty=gaussian_filter(nor[...,1]/nor[...,2].clip(.15),sigma,mode='wrap');sl=np.s_[8:-8:5,8:-8:5];row={'sigma_px':sigma}
 for k,a,b in [('x',dx[sl],tx[sl]),('z',dy[sl],ty[sl])]:
  a=a.ravel();b=b.ravel();m=(abs(a)>.00005)&(abs(b)<2);row[k+'_scale_mm']=float(np.dot(a[m],b[m])/np.dot(a[m],a[m]));row[k+'_r']=float(np.corrcoef(a[m],b[m])[0,1]);row[k+'_samples']=int(m.sum())
 cal.append(row)
scale=float(np.mean([q[k+'_scale_mm']for q in cal[:2]for k in ['x','z']]));assert 28<scale<32 and min(q[k+'_r']for q in cal[:2]for k in ['x','z'])>.9
# Untampered source, no authored extra height. A near 1px physically defensible anti-noise smooth leaves real grout / bevel and broad photographic tile lippage intact; high-frequency original optics remain in matched residual.
field=(gaussian_filter(depth,.95,mode='wrap')-np.median(depth))*scale; true_raw=(depth-np.median(depth))*scale; sx=(np.roll(field,-1,1)-np.roll(field,1,1))*H/(2*W);sz=(np.roll(field,-1,0)-np.roll(field,1,0))*H/(2*W)
def query(f,xz):return map_coordinates(f,[(xz[:,1]%W)*H/W-.5,(xz[:,0]%W)*H/W-.5],order=1,mode='grid-wrap')
def y(xz):return query(field,xz)
def nsource(xz):
 n=np.c_[-query(sx,xz),np.ones(len(xz)),-query(sz,xz)];return n/np.linalg.norm(n,axis=1,keepdims=True)
local=gaussian_filter(depth,1.15,mode='wrap')-gaussian_filter(depth,16.,mode='wrap'); trace={}; stations=np.arange(0,H,8,dtype=float); station_mm=(stations+.5)*W/H
# Source-trace coarsely regular periodic joints, followed by actual local physical depression path rather than ideal invented brick/tile grid. Traced center is source low, not source color; actual source-specific sideways drift preserved. Locate near-wrap joint separately with true dense fixed metric edge band.
for axis,ar in [('x',local),('z',local.T)]:
 a=ar.mean(axis=0);pk,_=find_peaks(-np.r_[a,a,a],distance=150,prominence=.0002);cols=[int(k-H)for k in pk if H<=k<2*H];assert len(cols)==10,(axis,cols);ar=gaussian_filter1d(ar,5,axis=0,mode='wrap');lines=[]
 for col in cols:
  offsets=np.arange(-21,22);vals=ar[stations.astype(int)[:,None],((offsets+col)%H)[None,:]];pick=offsets[np.argmin(vals+.00003*abs(offsets)[None,:],axis=1)];smooth=gaussian_filter1d(median_filter(pick.astype(float),size=5,mode='wrap'),1.,mode='wrap')*W/H;center=(col+.5)*W/H; safe=center>30 and center<W-30;radius=min(38.,float(np.min(abs(bounds-center)))*.85);lines.append({'px':col,'center_mm':center,'deviation_mm':smooth,'warp':bool(safe),'radius_mm':radius})
 trace[axis]=lines

def warp(axis,t,u):
 out=t.copy()
 for q in trace[axis]:
  if not q['warp']:continue
  f=1.-abs(t-q['center_mm'])/q['radius_mm'];sel=f>0
  if not sel.any():continue
  g=f[sel];g=g*g*(3.-2.*g);v=np.interp(u[sel],station_mm,q['deviation_mm'],period=W);out[sel]+=g*v
 return out

def warp_pair(x,z):
 x0=x.ravel().copy();z0=z.ravel().copy();xx=x0.copy();zz=z0.copy()
 for _ in range(3):xx=warp('x',x0,zz);zz=warp('z',z0,xx)
 # Every patch/module physical axis remains exact straight at same global fixed world coordinate; no curve leaking across an assembly boundary.
 for val in bounds:xx[np.isclose(x0,val,atol=1e-9)]=val;zz[np.isclose(z0,val,atol=1e-9)]=val
 return np.c_[xx,zz]

# Coherent metric lattice. Refined real pointing strips and broader tile-face supports. A true near-wrap joint crosses x period boundary, so both edge bands sample physical source densely, not a false assumed straight grout path.
def knots(axis,tier):
 near=tier=='Near'; base_step=22.0 if near else 55.; nodes=[(float(v),0)for v in bounds]; lines=[q for q in trace[axis]if q['warp']]
 for q in lines:
  for d in ([-10.,-5.,-2.5,0.,2.5,5.,10.] if near else [-7.,0.,7.]):
   v=q['center_mm']+d
   if 0<v<W and min(abs(bounds-v))>.85:nodes.append((v,1 if d==0 else 2))
 if any(not q['warp']for q in trace[axis]):
  step=2.25 if near else 5.5
  for v in np.r_[np.arange(step,32.,step),W-np.arange(step,32.,step)]:nodes.append((float(v),2))
 for v in np.arange(base_step/2,W,base_step):
  if min([abs(q['center_mm']-v)for q in lines]+[999.])>13. and min(abs(bounds-v))>3. and (not any(not q['warp']for q in trace[axis])or 34<v<W-34):nodes.append((float(v),3))
 keep=[]
 for v,priority in sorted(nodes,key=lambda k:(k[1],k[0])):
  if not any(abs(v-p)<(1.35 if near else 3.) for p in keep):keep.append(v)
 out=np.array(sorted(keep));assert all(any(abs(out-v)<1e-8)for v in bounds);return out
kx={t:knots('x',t)for t in ['Near','Far']};kz={t:knots('z',t)for t in ['Near','Far']};print('Axis counts',[(t,len(kx[t]),len(kz[t]))for t in kx],flush=True)
# Real normalized registered source normal residual derived without replacing any source channel. Physical mesh carries low-pass true height; remaining optical slopes = original map minus calibrated geometry's own low-pass slopes. No duplicate full-strength normals on top of real geometry.
rx=nor[...,0]/nor[...,2].clip(.15)+sx;ry=nor[...,1]/nor[...,2].clip(.15)-sz;res=np.stack([rx,ry,np.ones_like(rx)],axis=-1);res/=np.linalg.norm(res,axis=-1,keepdims=True)
# Need physical selected true source ridge/grout pairs. Sample all measured joint paths at 16 evenly distributed along-axis source locations, record all actual positive geometry-backed recesses >.3mm, control real shoulders ±12mm. No color-derived depths or invented widening.
probe=[]; rejected=[]
for axis,lines in trace.items():
 for j,q in enumerate(lines):
  for row in np.linspace(22,W-22,29):
   along=float(row);cen=float(q['center_mm']+np.interp(along,station_mm,q['deviation_mm'],period=W))%W
   # Actual center and side points same source; around wrap use modulo period. Keep only genuine source depression of both measured shoulders.
   if axis=='x': coords=np.array([[cen,along],[(cen-12)%W,along],[(cen+12)%W,along]])
   else: coords=np.array([[along,cen],[along,(cen-12)%W],[along,(cen+12)%W]])
   val=y(coords);dip=float(np.mean(val[1:])-val[0]);point={'axis':axis,'joint_index':j,'actual_along_mm':along,'coordinates_mm':coords.tolist(),'actual_source_true_grout_recess_mm':dip,'actual_source_shoulder_each_mm':(val[1:]-val[0]).tolist()}
   if dip>.3 and min(val[1:]-val[0])>.1:probe.append(point)
   else:rejected.append(point)
print('Actual grout sample plan',len(probe),'of',len(probe)+len(rejected),flush=True)
if '--analysis' in sys.argv:sys.exit(0)
# Canonical actual new derived lossless residual, source-first ordinary before extended work. Genuine donor 16-bit intact. No extra generated height map: actual field reproduced exactly from original source+recipe.
rp=P/'TEX_Bramridge_TrueGeometryResidualNormalGL.png';Image.fromarray(np.rint(np.clip(.5*res+.5,0,1)*255).astype('uint8')).save(rp,compress_level=7);dec=np.asarray(Image.open(rp),dtype=np.float32)/127.5-1.;dec/=np.linalg.norm(dec,axis=-1,keepdims=True);angle=np.degrees(np.arccos(np.clip(np.sum(res*dec,axis=2),-1,1)))
# Exact native mesh actual emitted faces, bounded shared mixed tier boundary, no coplanar double skin. Near structured alternating source-fit diagonal; Far triangulates actual traced sparse support + EXACT original near borders.

def normals(vertices,faces,xz,edge_mask):
 T=vertices[faces];cross=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);assert min(cross[:,1])>1e-9;fn=cross/np.linalg.norm(cross,axis=1,keepdims=True);acc=np.zeros_like(vertices)
 for i in range(3):
  a=T[:,(i+1)%3]-T[:,i];b=T[:,(i+2)%3]-T[:,i];angle=np.arccos(np.clip(np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)),-1.,1.));np.add.at(acc,faces[:,i],angle[:,None]*fn)
 acc/=np.linalg.norm(acc,axis=1,keepdims=True);src=nsource(xz);acc[edge_mask]=src[edge_mask];return acc

def predict(T,xz):
 q=T[:,:,[0,2]]; A=q[:,0]-q[:,2];B=q[:,1]-q[:,2];det=A[:,0]*B[:,1]-A[:,1]*B[:,0]; assert min(abs(det))>1e-8;tree=cKDTree(q.mean(1)); output=[]
 for p in xz:
  ids=tree.query(p,k=min(36,len(T)))[1];
  def try_ids(ids):
   C=p-q[ids,2];u=(C[:,0]*B[ids,1]-C[:,1]*B[ids,0])/det[ids];v=(A[ids,0]*C[:,1]-A[ids,1]*C[:,0])/det[ids];w=1-u-v;ok=(u>=-2e-7)&(v>=-2e-7)&(w>=-2e-7)
   if ok.any():
    ii=np.flatnonzero(ok)[0];return float(u[ii]*T[ids[ii],0,1]+v[ii]*T[ids[ii],1,1]+w[ii]*T[ids[ii],2,1])
  v=try_ids(ids)
  if v is None:
   ids=np.flatnonzero(np.all(q.min(1)<=p+1e-6,axis=1)&np.all(q.max(1)>=p-1e-6,axis=1));v=try_ids(ids)
  assert v is not None,p;output.append(v)
 return np.array(output)

mesh={}; records=[];edges={}
for iz in range(N):
 for ix in range(N):
  x0,z0=ix*CELL,iz*CELL;x1,z1=x0+CELL,z0+CELL; border=None
  for tier in ['Near','Far']:
   X=kx[tier][(kx[tier]>=x0-1e-9)&(kx[tier]<=x1+1e-9)];Z=kz[tier][(kz[tier]>=z0-1e-9)&(kz[tier]<=z1+1e-9)];xx,zz=np.meshgrid(X,Z);p=warp_pair(xx,zz);bb=(np.abs(p[:,0]-x0)<1e-8)|(np.abs(p[:,0]-x1)<1e-8)|(np.abs(p[:,1]-z0)<1e-8)|(np.abs(p[:,1]-z1)<1e-8)
   if tier=='Near':
    # Evaluate actual source midpoint target on both possible physical diagonals, deterministic lower-error choice. Every triangle uses actual source-metered vertices; topology direct, not sparse arbitrary spoke spikes.
    nX=len(X);nZ=len(Z);idx=np.arange(nX*nZ).reshape(nZ,nX);a=idx[:-1,:-1].ravel();b=idx[:-1,1:].ravel();c=idx[1:,:-1].ravel();d=idx[1:,1:].ravel();Y=y(p); mid_ad=(p[a]+p[d])*.5;mid_bc=(p[b]+p[c])*.5;ea=abs((Y[a]+Y[d])*.5-y(mid_ad));eb=abs((Y[b]+Y[c])*.5-y(mid_bc));choose=ea<=eb+1e-12;faces=np.vstack([np.c_[a[choose],d[choose],b[choose]],np.c_[a[choose],c[choose],d[choose]],np.c_[a[~choose],c[~choose],b[~choose]],np.c_[b[~choose],c[~choose],d[~choose]]]);border=p[bb].copy()
   else:
    inner=p[~bb]; p=np.vstack([border,inner]);bb=np.r_[np.ones(len(border),bool),np.zeros(len(inner),bool)];tri=Delaunay(p);faces=tri.simplices[:,[0,2,1]];Y=y(p)
   v=np.c_[p[:,0],Y,p[:,1]];uv=np.c_[p[:,0]/W,1-p[:,1]/W];nn=normals(v,faces,p,bb); name=f'SM_Bramridge_QuarryFloor_{ix}_{iz}_{tier}.obj'; o=P/name
   with o.open('w')as f:
    f.write('# Actual original unglazed quarry tile floor source, true calibrated source relief and actual tracked grout shoulders; exact native periodic mixed LOD border.\no '+o.stem+'\ns 1\n');np.savetxt(f,v*.001,fmt='v %.8f %.8f %.8f');np.savetxt(f,uv,fmt='vt %.8f %.8f');np.savetxt(f,nn,fmt='vn %.8f %.8f %.8f');np.savetxt(f,np.repeat(faces+1,3,axis=1),fmt='f %d/%d/%d %d/%d/%d %d/%d/%d')
   # Decode emitted actual OBJ decimals explicitly, then independent physical triangle probes; native outputs are not analytic height-map lookups.
   def dec(x,how):return np.round(x*how,8)/how
   V=dec(v,.001);U=dec(uv,1.);Nor=dec(nn,1.); T=V[faces];mesh[ix,iz,tier]=T; test=qmc.Halton(d=2,scramble=True,seed=29441+iz*16+ix).random(550)*CELL+np.array([x0,z0]);dif=predict(T,test)-y(test); ed={}
   for side,axis,w in [('west',0,x0),('east',0,x1),('north',1,z0),('south',1,z1)]:
    use=abs(V[:,2*axis]-w)<1e-6; v1=V[use];n1=Nor[use];u1=U[use];order=np.argsort(v1[:,2*(1-axis)]);ed[side]=np.c_[v1[order],n1[order],u1[order]]
   edges[ix,iz,tier]=ed;records.append({'cell':[ix,iz],'tier':tier,'mesh':name,'vertices':len(V),'triangles':len(faces),'y_mm':[float(V[:,1].min()),float(V[:,1].max())],'actual_shape_p95_mm':float(np.percentile(abs(dif),95)),'actual_shape_max_mm':float(abs(dif).max()),'actual_offgrid_samples':len(test),'sha256':sha(o),'bytes':o.stat().st_size});print(ix,iz,tier,len(faces),records[-1]['actual_shape_p95_mm'],flush=True)
# Actual full mixed LOD repeating seams, matching true source and exact physical/UV/normal decoded native edge station arrays. UV atlas offsets are intentional periodic wrap. No invented edge heights.
tests=[]
for iz in range(N):
 for ix in range(N):
  for a in ['Near','Far']:
   for b in ['Near','Far']:
    for dx,dz,side,other in [(1,0,'east','west'),(0,1,'south','north')]:
     nx,nz=(ix+dx)%N,(iz+dz)%N;left=edges[ix,iz,a][side];right=edges[nx,nz,b][other].copy();
     if ix+dx==N:right[:,0]+=W;right[:,6]+=1
     if iz+dz==N:right[:,2]+=W;right[:,7]-=1
     assert left.shape==right.shape;err=float(np.max(abs(left-right)));assert err<2e-5,(ix,iz,a,b,side,err);tests.append({'interface':[ix,iz,a,b,side,other],'stations':len(left),'max_pos_norm_uv_mm_or_unit':err,'negative_0p5mm_rejected':bool(np.max(abs(left[:,1]-(right[:,1]+.5)))>.49)})
# Real source positive grout watch: independent actual output triangles at source trace coordinates; actual recess compared to actual source shoulders. No nonqualifying locations counted as source positives.
actualrows=[]
for q in probe:
 xy=np.array(q['coordinates_mm']); result={}
 for tier in ['Near','Far']:
  vv=[]
  for k in xy:
   ix=min(int(k[0]/CELL),N-1);iz=min(int(k[1]/CELL),N-1);vv.append(predict(mesh[ix,iz,tier],k[None,:])[0])
  result[tier]=float(np.mean(vv[1:])-vv[0])
 actualrows.append({**q,'actual_emitted_native_recess_mm':result,'flat_no_relief_negative_mm':0.})
arr=np.array([[r['actual_source_true_grout_recess_mm'],r['actual_emitted_native_recess_mm']['Near'],r['actual_emitted_native_recess_mm']['Far']]for r in actualrows]);(E/'actual-registered-native-grout-probes.json').write_text(json.dumps({'scope':'All actual source trace stations positive on both real shoulders >.1mm and significant >.3mm, exact native emitted triangles independent barycentric queries, not height-map samples. Actual source negatives excluded explicitly.','actual_positive_source_pairs':len(probe),'actual_rejected_source_pairs':len(rejected),'actual_source_near_far_positive_fraction':[float((arr[:,i]>0).mean())for i in range(3)],'actual_source_near_far_median_recess_mm':[float(np.median(arr[:,i]))for i in range(3)],'actual_near_far_source_error_p95_mm':[float(np.percentile(abs(arr[:,i]-arr[:,0]),95))for i in [1,2]],'rows':actualrows,'rejected_actual_source':rejected},indent=2)+'\n')
# Native Godot relative canonical source resource paths, no gameplay changes. Exact original roughness (unglazed), dielectric AO and residual physical normal. Flat fallback uses actual untouched source GL.
for mat,norm in [('Physical','TEX_Bramridge_TrueGeometryResidualNormalGL.png'),('FlatFallback',S['nor_gl']['file'])]:
 (P/f'MAT_Bramridge_{mat}.tres').write_text(f'''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]\n[ext_resource type="Texture2D" path="{S['Diffuse']['file']}" id="c"]\n[ext_resource type="Texture2D" path="{norm}" id="n"]\n[ext_resource type="Texture2D" path="{S['arm']['file']}" id="o"]\n[resource]\nresource_name = "Bramridge actual source unglazed quarry floor | {mat}"\nalbedo_texture = ExtResource("c")\nmetallic = 0.0\nmetallic_specular = 0.4\nnormal_enabled = true\nnormal_texture = ExtResource("n")\nroughness_texture = ExtResource("o")\nroughness_texture_channel = 1\nao_enabled = true\nao_texture = ExtResource("o")\nao_texture_channel = 0\ntexture_repeat = true\ntexture_filter = 5\n''')
a=['[gd_scene format=3]','[ext_resource type="Material" path="MAT_Bramridge_Physical.tres" id="mat"]']+[f'[ext_resource type="Mesh" path="{q["mesh"]}" id="m{i}"]'for i,q in enumerate(records)]+['[node name="BramridgePhysicalQuarryFloorPeriod" type="Node3D"]','metadata/asset_id = "K-CERAMIC_TILE-002"','metadata/fixture_role = "Actual true quarry ceramic floor finish, existing structural solid floor collider required; no collision/gameplay system changes"']
for i,q in enumerate(records):
 x,z=q['cell'];t=q['tier'];a += [f'[node name="Tile{x}{z}{t}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("m{i}")','material_override = ExtResource("mat")'];a+=['visibility_range_end = 2.2']if t=='Near'else['visibility_range_begin = 2.2','visibility_range_end = 26.0']
(P/'PF_Bramridge_PhysicalQuarryFloorPeriod.tscn').write_text('\n'.join(a)+'\n');
out={'asset':'K-CERAMIC_TILE-002 Bramridge actual authentic quarry/unglazed service floor ceramic','source_period_m':[2.26,2.26],'source_calibration_mm_per_unit':scale,'source_calibration':cal,'source_true_16bit_png_sha256':sha(get('Displacement')),'source_shape_mm_full_bounds':[float(true_raw.min()),float(true_raw.max())],'actual_smoothed_geometry_source_mm':[float(field.min()),float(field.max())],'source_smoothing_px':.95,'source_residual_actual_sha256':sha(rp),'source_residual_angular_quantization_degrees_p50_p95_p99_max':np.percentile(angle,[50,95,99,100]).tolist(),'original_roughness_p05_p50_p95_unit':(np.percentile(arm[...,1],[5,50,95])/255.).tolist(),'native_near_triangles':sum(q['triangles']for q in records if q['tier']=='Near'),'native_far_triangles':sum(q['triangles']for q in records if q['tier']=='Far'),'cells_per_axis':N,'cell_width_m':CELL*.001,'native_shared_edges':tests,'native_shared_edge_stations':sum(x['stations']for x in tests),'patches':records,'actual_source_trace_mm':{k:[{**{i:v for i,v in q.items()if i!='deviation_mm'},'deviation_mm':q['deviation_mm'].tolist()}for q in v]for k,v in trace.items()},'native_visibility':'Original period whole origin Near 2.2m, Far 2.2 to26m. No tested GPU frame performance, not final large map use.','actual_source_target':'Literal registered original photo height calibrated to actual original physical normal gradients; 0.95px controlled sampling, no injected height/no recolor. The authored metric depth is an estimate, not survey. Low-sheen authentic source roughness retained.'};(E/'true-physical-material.json').write_text(json.dumps(out,indent=2)+'\n');print('DONE',out['native_near_triangles'],out['native_far_triangles'],len(tests),out['native_shared_edge_stations'],[(i,float(np.percentile(abs(arr[:,i]-arr[:,0]),95)))for i in [1,2]],flush=True)
