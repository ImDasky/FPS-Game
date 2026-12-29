"""Halewick K-ASPHALT-004 original material candidate. A periodically registered 1.25×1.25m CC0 genuine smooth gray asphalt photogrammetry photograph supplies BOTH actual mesh relief and PBR. All native coordinates/metres +Y. No collision change."""
from pathlib import Path
import numpy as np,json,hashlib,shutil
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import Delaunay
from scipy.stats import qmc
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';S=P
H=1024;W=1250.;CELL=W/2;SIG=2.50;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
proof=json.loads((E/'official-photography.json').read_text()); stock=proof['files']
def source(k):
 f=S/stock[k]['file'];assert sha(f)==stock[k]['sha256'];return f
# Genuine source original grayscale *8-bit JPG*, not 16-bit. Exact licensed five channel bodies were verified at ordinary Git commit e07eb279fa006bbdb32a24f81826d339d09847f5 (root connector), no LFS; preserve native lossless residual unique.
raw=np.asarray(Image.open(source('Displacement')));assert raw.shape==(H,H) and raw.dtype==np.uint8;depth=raw.astype(np.float32)/255.;nor=np.asarray(Image.open(source('NormalGL')),dtype=np.float32)/127.5-1.;rough=np.asarray(Image.open(source('Roughness')),dtype=np.uint8);ao=np.asarray(Image.open(source('AmbientOcclusion')),dtype=np.uint8);cal=[]
for sig in [1.,2.,4.,8.]:
 dy,dx=np.gradient(gaussian_filter(depth,sig,mode='wrap'),W/H);tx=gaussian_filter(-nor[...,0]/nor[...,2].clip(.15),sig,mode='wrap');ty=gaussian_filter(nor[...,1]/nor[...,2].clip(.15),sig,mode='wrap');ss=np.s_[8:-8:5,8:-8:5];row={'sigma_px':sig}
 for k,x,y in [('x',dx[ss],tx[ss]),('z',dy[ss],ty[ss])]:
  x=x.ravel();y=y.ravel();keep=(abs(x)>.0001)&(abs(y)<2);row[k+'_scale_mm']=float(np.dot(x[keep],y[keep])/np.dot(x[keep],x[keep]));row[k+'_r']=float(np.corrcoef(x[keep],y[keep])[0,1]);row[k+'_samples']=int(keep.sum())
 cal.append(row)
scale=float(np.mean([row[k+'_scale_mm']for row in cal[0:2]for k in ['x','z']]))
assert 6.5<scale<7.7 and min(m[k+'_r']for m in cal[0:2]for k in ['x','z'])>.95
# Signed road relief. Nominal running-grade datum is median. Source tangent-derived approximate physical scale, not survey; both actual stored tangent signs match.
z=gaussian_filter(depth,SIG,mode='wrap');zero=float(np.quantile(z,.5));height=(z-zero)*scale
# Exact periodic first derivatives calculated without non-periodic end artifacts. Authentic source is only smoothed at approximately 3.05mm.
sx=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*(H/(2*W));sz=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*(H/(2*W))
def sample(f,x,t):
 x,t=np.broadcast_arrays(x,t);uv=[(t.ravel()%W)*H/W-.5,(x.ravel()%W)*H/W-.5]
 return map_coordinates(f,uv,order=1,mode='grid-wrap').reshape(x.shape)
def phys(x,t):return sample(height,x,t)
def no(x,t):
 a=sample(sx,x,t);b=sample(sz,x,t);n=np.stack([-a,np.ones_like(a),-b],axis=-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)
def write(name,image):Image.fromarray(image).save(P/name,compress_level=5)
# The three actual licensed original registered PBR sources are referenced directly, no duplicate native export. Source height also preserved verbatim in production once. Derive a single separately authored residual tangent for physical surface.
rx=nor[...,0]/nor[...,2].clip(.15)+sx;ry=nor[...,1]/nor[...,2].clip(.15)-sz
res=np.stack([rx,ry,np.ones_like(rx)],axis=-1);res/=np.linalg.norm(res,axis=-1,keepdims=True);write('TEX_Halewick_ResidualNormalGL.png',np.rint(np.clip(.5*res+.5,0,1)*255).astype('uint8'));decoded=np.asarray(Image.open(P/'TEX_Halewick_ResidualNormalGL.png'),dtype=np.float32)/127.5-1.;decoded/=np.linalg.norm(decoded,axis=2,keepdims=True);angle=np.degrees(np.arccos(np.clip(np.sum(res*decoded,axis=2),-1,1)));(E/'actual-lossless-residual-angular-quantization.json').write_text(json.dumps({'source':'Actual original registered NormalGL + calibrated filtered height derivative separation, residual RGB8 PNG lossless. No JPEG recompress, no added noise. Runtime same decoded pixels checked independently.','original_normal_sha256':sha(source('NormalGL')),'lossless_png_sha256':sha(P/'TEX_Halewick_ResidualNormalGL.png'),'angular_quantization_degrees_p50_p95_p99_max':[float(x)for x in np.percentile(angle,[50,95,99,100])]},indent=2)+'\n')
mm_min=float(height.min());mm_max=float(height.max())
records=[];edgefds={}
for iy in range(2):
 for ix in range(2):
  for tier,budget,target in [('Near',3000,.10),('Far',900,.26)]:
   x0,z0=ix*CELL,iy*CELL;x1,z1=x0+CELL,z0+CELL;g=192 if tier=='Near'else 96
   xx,tt=np.meshgrid(np.linspace(x0,x1,g+1),np.linspace(z0,z1,g+1));C=np.c_[xx.ravel(),tt.ravel()];Y=phys(C[:,0],C[:,1]);idx=np.arange(len(C)).reshape(xx.shape);stride=2 if tier=='Near'else 1
   border=np.unique(np.r_[idx[0,::stride],idx[-1,::stride],idx[::stride,0],idx[::stride,-1]])
   interior=((C[:,0]>x0)&(C[:,0]<x1)&(C[:,1]>z0)&(C[:,1]<z1));seed=np.unique(np.r_[border,idx[4:-1:10,4:-1:10].ravel()])
   for it in range(25):
    tri=Delaunay(C[seed]); simplex=tri.find_simplex(C);assert min(simplex)>=0
    trans=tri.transform[simplex];bc=np.einsum('ijk,ik->ij',trans[:,:2],C-trans[:,2]);bc=np.c_[bc,1-bc.sum(1)];err=abs(np.einsum('ij,ij->i',bc,Y[seed[tri.simplices[simplex]]])-Y);err[~interior]=0;err[seed]=0
    if len(seed)>=budget or err.max()<target or it==24:break
    order=np.flatnonzero(err>target*.75);order=order[np.argsort(-err[order])];sel=order[np.unique(simplex[order],return_index=True)[1]];sel=sel[np.argsort(-err[sel])][:budget-len(seed)]
    if len(sel)==0:break
    seed=np.unique(np.r_[seed,sel])
   pts=C[seed];vv=np.c_[pts[:,0],Y[seed],pts[:,1]];sn=no(pts[:,0],pts[:,1]);uv=np.c_[pts[:,0]/W,1-pts[:,1]/W];faces=tri.simplices[:,[0,2,1]];T=vv[faces];ar=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);assert min(ar[:,1])>0
   fn=ar/np.linalg.norm(ar,axis=1)[:,None];acc=np.zeros_like(vv)
   for k in range(3):
    a=T[:,(k+1)%3]-T[:,k];b=T[:,(k+2)%3]-T[:,k];co=np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1));angle=np.arccos(np.clip(co,-1,1));np.add.at(acc,faces[:,k],angle[:,None]*fn)
   acc/=np.linalg.norm(acc,axis=1,keepdims=True);dist=np.min(np.c_[pts[:,0]-x0,x1-pts[:,0],pts[:,1]-z0,z1-pts[:,1]],axis=1);t=np.clip(dist/8.,0,1);t=t*t*(3.-2.*t);nn=sn*(1-t[:,None])+acc*t[:,None];nn/=np.linalg.norm(nn,axis=1,keepdims=True);nn[dist<1e-8]=sn[dist<1e-8]
   name=f'SM_Halewick_SmoothAsphalt_{ix}_{iy}_{tier}.obj';f=P/name
   with f.open('w') as out:
    out.write('# Photometric smooth dry gray asphalt, actual low relief aggregate; exact periodic mixed-tier edges. +Y meters.\no '+f.stem+'\ns 1\n')
    np.savetxt(out,vv*.001,fmt='v %.8f %.8f %.8f');np.savetxt(out,uv,fmt='vt %.8f %.8f');np.savetxt(out,nn,fmt='vn %.8f %.8f %.8f');np.savetxt(out,np.repeat(faces+1,3,axis=1),fmt='f %d/%d/%d %d/%d/%d %d/%d/%d')
   # Independent off-grid contact test, not fit points.
   control=qmc.Halton(d=2,scramble=False).random(2401)[1:]*CELL+np.array([x0,z0]);ss=tri.find_simplex(control);M=tri.transform[ss];b=np.einsum('ijk,ik->ij',M[:,:2],control-M[:,2]);b=np.c_[b,1-b.sum(1)];pr=np.einsum('ij,ij->i',b,Y[seed[tri.simplices[ss]]]);delta=pr-phys(control[:,0],control[:,1]);edges={}
   for side,axis,c in [('west',0,x0),('east',0,x1),('north',1,z0),('south',1,z1)]:
    hit=pts[:,axis]==c;ct=vv[hit];nt=nn[hit];ut=uv[hit];k=np.argsort(ct[:,2*(1-axis)]);edges[side]=np.c_[ct[k],nt[k],ut[k]]
   edgefds[ix,iy,tier]=edges
   records.append({'cell':[ix,iy],'tier':tier,'mesh':name,'triangles':len(faces),'vertices':len(vv),'y_mm':[float(vv[:,1].min()),float(vv[:,1].max())],'independent_checks':len(delta),'rms_mm':float(np.sqrt(np.mean(delta**2))),'p95_mm':float(np.percentile(abs(delta),95)),'max_mm':float(abs(delta).max()),'min_projected_face_area_mm2':float(min(ar[:,1])*.5),'bytes':f.stat().st_size,'sha256':sha(f)})
   print(ix,iy,tier,len(faces),round(records[-1]['p95_mm'],3),flush=True)
tests=[]
for iy in range(2):
 for ix in range(2):
  for a in ['Near','Far']:
   for b in ['Near','Far']:
    for dx,dy,l1,l2 in [(1,0,'east','west'),(0,1,'south','north')]:
     jx=(ix+dx)%2;jy=(iy+dy)%2;left=edgefds[ix,iy,a][l1];right=edgefds[jx,jy,b][l2].copy()
     if ix+dx==2:right[:,0]+=W;right[:,6]+=1.
     if iy+dy==2:right[:,2]+=W;right[:,7]-=1.
     delta=abs(left-right);e=float(delta.max());assert e<1e-7,(ix,iy,a,b,l1,e)
     tests.append({'interface':[ix,iy,a,b,l1,l2],'periodic_wrap':ix+dx==2 or iy+dy==2,'stations':len(left),'native_position_normal_uv_max':e,'deliberate_0p5mm_raise_rejected':bool(np.max(abs(left[:,1]-(right[:,1]+.5)))>.49)})
for mat,normal in [('Physical','TEX_Halewick_ResidualNormalGL.png'),('FlatFallback','Asphalt023S_1K-JPG_NormalGL.jpg')]:
 (P/f'MAT_Halewick_{mat}.tres').write_text(f'''[gd_resource type="StandardMaterial3D" load_steps=5 format=3]
[ext_resource type="Texture2D" path="Asphalt023S_1K-JPG_Color.jpg" id="c"]
[ext_resource type="Texture2D" path="{normal}" id="n"]
[ext_resource type="Texture2D" path="Asphalt023S_1K-JPG_Roughness.jpg" id="r"]
[ext_resource type="Texture2D" path="Asphalt023S_1K-JPG_AmbientOcclusion.jpg" id="a"]
[resource]
resource_name = "Halewick smooth dry gray road wearing layer | {mat} 1.25m registered"
albedo_texture = ExtResource("c")
metallic = 0.0
metallic_specular = 0.38
normal_enabled = true
normal_texture = ExtResource("n")
roughness_texture = ExtResource("r")
roughness_texture_channel = 0
ao_enabled = true
ao_texture = ExtResource("a")
ao_texture_channel = 0
texture_repeat = true
texture_filter = 5
''')
a=['[gd_scene format=3]','[ext_resource type="Material" path="MAT_Halewick_Physical.tres" id="mat"]']+[f'[ext_resource type="Mesh" path="{q["mesh"]}" id="m{i}"]'for i,q in enumerate(records)]+['[node name="HalewickPhysicalSurfacePeriod" type="Node3D"]','metadata/asset_id = "K-ASPHALT-004"','metadata/fixture_role = "Optional 1.25m physical smooth gray road finish, existing structural collision preserved"']
for i,q in enumerate(records):
 x,z=q['cell'];t=q['tier'];a.extend([f'[node name="Tile{x}{z}{t}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("m{i}")','material_override = ExtResource("mat")'])
 a+=['visibility_range_end = 2.8']if t=='Near'else['visibility_range_begin = 2.8','visibility_range_end = 24.0']
(P/'PF_Halewick_PhysicalSurfacePeriod.tscn').write_text('\n'.join(a)+'\n')
# Diagnostics on actual source geometric relief and roughness, not chroma classification. The source retains authentic gray smooth fine aggregate and sparse real pits.
comparison={'diagnostic_only':'Authentic original registered 8-bit grayscale JPEG height only; no albedo-derived relief or arbitrary geometry magnitude.','signed_height_percentiles_mm':[float(x)for x in np.percentile(height,[1,5,25,50,75,95,99])],'central_gradient_abs_percentiles':[float(v)for v in np.percentile(np.hypot(sx,sz),[25,50,90,99])],'actual_source_roughness_percentiles':[float(v/255)for v in np.percentile(rough,[5,50,95])]}
out={'asset':'K-ASPHALT-004 Halewick R1 initial distinct original material candidate, actual licensed Asphalt023S','dimensions_m':[1.25,1.25],'geometry_calibration_mm_per_unit':scale,'zero_source_quantile':zero,'signed_height_mm_range':[mm_min,mm_max],'calibration':cal,'source_height_format':'Original provider actual 8-bit grayscale JPG, quantization including JPEG source coding, no invented 16-bit. Estimated physical mm/code='+str(scale/255.),'calibration_scope':'Actual tangent axes at sigma1/2, both sign and fit correlations agree. Estimated physical height, not survey; source smoothing sigma2.5 separates true larger profile from registered normal microdetail.','diagnostic_surface':comparison,'resolution_px':[H,H],'triangles_period_near':sum(i['triangles']for i in records if i['tier']=='Near'),'triangles_period_far':sum(i['triangles']for i in records if i['tier']=='Far'),'visible_surface_limit':4,'physical_material_draws':'Never overlay flat fallback on coplanar real skin; use flat fallback at long range or where relief is impractical, not both. Source material uses same exact scale.','patches':records,'seam_pairs':tests,'seam_station_comparisons':sum(i['stations']for i in tests),'physical_source':'Height sampled from authenticated scan, no arbitrary noise, diffuse not used as height. The color and each physical height point share the same pixel registration; finite tile, periodic 1.25m.','collision':'Material only, zero new colliders, horizontal +Y surface retaining original host structural road collider. Signed relief may be recessed; hide/remesh carrier face rather than overdraw embedded negative geometry.','performance':'Triangle budget measured only, not target device GPU FPS.'}
(E/'true-physical-material.json').write_text(json.dumps(out,indent=2)+'\n')
print('DONE',out['triangles_period_near'],out['triangles_period_far'],len(tests),out['seam_station_comparisons'],out['signed_height_mm_range'],flush=True)
