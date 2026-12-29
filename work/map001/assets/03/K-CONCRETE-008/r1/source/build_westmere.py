"""Westmere K-CONCRETE-008 original material candidate. A periodically registered 3.0×3.0m CC0 stone/cement photograph supplies BOTH actual mesh relief and PBR. All native coordinates/metres +Y. No collision change."""
from pathlib import Path
import numpy as np,json,hashlib,shutil
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import Delaunay
from scipy.stats import qmc
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';S=r/'licensed'
H=4096;W=3000.;CELL=W/2;SIG=1.35;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
# Exact original 4K field and source normal. Old provider's X normal sign is inverted relative to its own depth, detected robustly at both 2K and 4K. Deliberately correct red/X in native texture; original files preserved. Use 4K source height for physical geometry and actual 2K provider maps for runtime budget.
from png_rgb16_exact import decode_rgb16
import subprocess
proof=json.loads((E/'official-photography-4k.json').read_text());stock=proof['files'];runtime=json.loads((E/'official-photography.json').read_text())['files']
def source(k,small=False):
 v=(runtime if small else stock)[k];f=S/v['file'];assert sha(f)==v['sha256'];return f
raw16=decode_rgb16(source('Displacement'));alt=np.frombuffer(subprocess.check_output(['convert',str(source('Displacement')),'-depth','16','-endian','MSB','rgb:-']),dtype='>u2').reshape(H,H,3);assert np.array_equal(raw16,alt) and np.array_equal(raw16[...,0],raw16[...,1]) and np.array_equal(raw16[...,0],raw16[...,2]);del alt
depth=raw16[...,0].astype(np.float32)/65535.;del raw16
nor=np.asarray(Image.open(source('nor_gl')),dtype=np.float32)/127.5-1.;cal=[]
assert depth.shape==(H,H) and nor.shape==(H,H,3)
for sig in [2.,4.]:
 dy,dx=np.gradient(gaussian_filter(depth,sig,mode='wrap'),W/H);tx=gaussian_filter(-nor[...,0]/nor[...,2].clip(.15),sig,mode='wrap');ty=gaussian_filter(nor[...,1]/nor[...,2].clip(.15),sig,mode='wrap');ss=np.s_[8:-8:9,8:-8:9];row={'sigma_px':sig}
 for k,x,y in [('x',dx[ss],tx[ss]),('z',dy[ss],ty[ss])]:
  x=x.ravel();y=y.ravel();keep=(abs(x)>.0001)&(abs(y)<.8);before=float(np.corrcoef(x[keep],y[keep])[0,1]);raw_scale=float(np.dot(x[keep],y[keep])/np.dot(x[keep],x[keep]));row[k+'_source_scale_raw_mm']=raw_scale;row[k+'_source_raw_r']=before;row[k+'_after_X_correction_mm']=-raw_scale if k=='x'else raw_scale;row[k+'_after_X_correction_r']=-before if k=='x'else before
 cal.append(row)
scale=float(np.mean([row[k+'_after_X_correction_mm']for row in cal for k in ['x','z']]))
assert 4.2<scale<5.1 and min(m[k+'_after_X_correction_r']for m in cal for k in ['x','z'])>.82
# A signed true metric surface. The 65th quantile marks nominal paving height. Actual fine smooth interior concrete source includes sparse scuffs and shallow depressions. This physical scale is a photographic inference, not a surveyed depth.
z=gaussian_filter(depth,SIG,mode='wrap');zero=float(np.quantile(z,.65));height=(z-zero)*scale
# Exact periodic first derivatives calculated without non-periodic end artifacts. Authentic source is only smoothed at approximately .99mm.
sx=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*(H/(2*W));sz=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*(H/(2*W))
def sample(f,x,t):
 x,t=np.broadcast_arrays(x,t);uv=[(t.ravel()%W)*H/W-.5,(x.ravel()%W)*H/W-.5]
 return map_coordinates(f,uv,order=1,mode='grid-wrap').reshape(x.shape)
def phys(x,t):return sample(height,x,t)
def no(x,t):
 a=sample(sx,x,t);b=sample(sz,x,t);n=np.stack([-a,np.ones_like(a),-b],axis=-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)
def write(name,image):Image.fromarray(image).save(P/name,compress_level=5)
# Preserve true 2K supplier color, AO/roughness and corrected red/X authored fallback. Actual 4K height source is unchanged in licensed original, native signed 4K field retained. Runtime texture memory kept 2K.
shutil.copyfile(source('Diffuse',True),P/'TEX_Westmere_FineConcreteAlbedo.jpg')
stocknormal=np.asarray(Image.open(source('nor_gl',True)),dtype=np.uint8).copy();stocknormal[...,0]=255-stocknormal[...,0];write('TEX_Westmere_FullNormalGL.png',stocknormal)
source2=decode_rgb16(source('Displacement',True));assert np.array_equal(source2[...,0],source2[...,1])and np.array_equal(source2[...,0],source2[...,2]);write('TEX_Westmere_SourceHeight16.png',source2[...,0]);del source2
arm=np.asarray(Image.open(source('arm',True)),dtype=np.uint8).copy();arm[...,2]=0;write('TEX_Westmere_ORM.png',arm)
# Residual for 2K runtime from correctly oriented real tangent slopes minus actual modeled source gradient sampled at the exact 2K pixel centers.
n2=stocknormal.astype(np.float32)/127.5-1.;del nor;coord=(np.arange(2048)+.5)*W/2048;xx,tt=np.meshgrid(coord,coord);sx2=sample(sx,xx,tt);sz2=sample(sz,xx,tt);rx=n2[...,0]/n2[...,2].clip(.15)+sx2;ry=n2[...,1]/n2[...,2].clip(.15)-sz2;res=np.stack([rx,ry,np.ones_like(rx)],axis=-1);res/=np.linalg.norm(res,axis=-1,keepdims=True);write('TEX_Westmere_ResidualNormalGL.png',np.rint(np.clip(.5*res+.5,0,1)*255).astype('uint8'))
mm_min=float(height.min());mm_max=float(height.max());write('TEX_Westmere_SignedHeight16.png',np.rint(np.clip((height-mm_min)/(mm_max-mm_min),0,1)*65535).astype('uint16'))
records=[];edgefds={}
for iy in range(2):
 for ix in range(2):
  for tier,budget,target in [('Near',10000,.045),('Far',2800,.13)]:
   x0,z0=ix*CELL,iy*CELL;x1,z1=x0+CELL,z0+CELL;g=400 if tier=='Near'else 200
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
   pts=C[seed];vv=np.c_[pts[:,0],Y[seed],pts[:,1]];nn=no(pts[:,0],pts[:,1]);uv=np.c_[pts[:,0]/W,1-pts[:,1]/W];faces=tri.simplices[:,[0,2,1]];ar=np.cross(vv[faces[:,1]]-vv[faces[:,0]],vv[faces[:,2]]-vv[faces[:,0]]);assert min(ar[:,1])>0
   name=f'SM_Westmere_FineConcrete_{ix}_{iy}_{tier}.obj';f=P/name
   with f.open('w') as out:
    out.write('# Photometric real fine architectural smooth concrete; exact periodic mixed-tier edges. +Y meters.\no '+f.stem+'\ns 1\n')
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
for mat,normal in [('Physical','ResidualNormalGL.png'),('FlatFallback','FullNormalGL.png')]:
 (P/f'MAT_Westmere_{mat}.tres').write_text(f'''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]
[ext_resource type="Texture2D" path="TEX_Westmere_FineConcreteAlbedo.jpg" id="c"]
[ext_resource type="Texture2D" path="TEX_Westmere_{normal}" id="n"]
[ext_resource type="Texture2D" path="TEX_Westmere_ORM.png" id="o"]
[resource]
resource_name = "Westmere fine smooth worn concrete floor | {mat} 3.0m registered"
albedo_texture = ExtResource("c")
metallic = 0.0
metallic_specular = 0.45
normal_enabled = true
normal_texture = ExtResource("n")
roughness_texture = ExtResource("o")
roughness_texture_channel = 1
ao_enabled = true
ao_texture = ExtResource("o")
ao_texture_channel = 0
texture_repeat = true
texture_filter = 5
''')
a=['[gd_scene format=3]','[ext_resource type="Material" path="MAT_Westmere_Physical.tres" id="mat"]']+[f'[ext_resource type="Mesh" path="{q["mesh"]}" id="m{i}"]'for i,q in enumerate(records)]+['[node name="WestmerePhysicalSurfacePeriod" type="Node3D"]','metadata/asset_id = "K-CONCRETE-008"','metadata/fixture_role = "Optional 3.0m physical material veneer, existing structural collision preserved"']
for i,q in enumerate(records):
 x,z=q['cell'];t=q['tier'];a.extend([f'[node name="Tile{x}{z}{t}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("m{i}")','material_override = ExtResource("mat")'])
 a+=['visibility_range_end = 2.7']if t=='Near'else['visibility_range_begin = 2.7','visibility_range_end = 36.0']
(P/'PF_Westmere_PhysicalSurfacePeriod.tscn').write_text('\n'.join(a)+'\n')
# Diagnostics on actual source geometric relief and roughness, not chroma classification. A large range of worn, chipped natural fine concrete colors is retained.
comparison={'diagnostic_only':'No inferred semantic feature labels. Actual fine cast floor signed relief uses only registered native 4K original 16-bit source shape.','signed_height_percentiles_mm':[float(x)for x in np.percentile(height,[1,5,25,50,75,95,99])],'central_gradient_abs_percentiles':[float(v)for v in np.percentile(np.hypot(sx,sz),[25,50,90,99])],'actual_source_roughness_percentiles':[float(v/255)for v in np.percentile(arm[...,1],[5,50,95])]}
out={'asset':'K-CONCRETE-008 Westmere R1 initial original material candidate, actual licensed Concrete Floor Worn 001','dimensions_m':[3.0,3.0],'geometry_calibration_mm_per_unit':scale,'zero_source_quantile':zero,'signed_height_mm_range':[mm_min,mm_max],'calibration':cal,'diagnostic_surface':comparison,'source_geometry_resolution_px':[H,H],'runtime_texture_resolution_px':[2048,2048],'source_normal_orientation_correction':'Provider raw X inversely correlated with own registered height. Explicit red/X flip in 2K fallback and residual; original 2K/4K photos preserved. Native 4K signed shape inferred from moderate-to-strong corrected slope correlation; not a survey.','triangles_period_near':sum(i['triangles']for i in records if i['tier']=='Near'),'triangles_period_far':sum(i['triangles']for i in records if i['tier']=='Far'),'visible_surface_limit':4,'physical_material_draws':'Never overlay flat fallback on coplanar real skin; use flat fallback at long range or where relief is impractical, not both. Source material uses same exact scale.','patches':records,'seam_pairs':tests,'seam_station_comparisons':sum(i['stations']for i in tests),'physical_source':'Height sampled from authenticated scan, no arbitrary noise, diffuse not used as height. The color and each physical height point share the same pixel registration; finite tile, periodic 3.0m.','collision':'Material only, zero new colliders, retains original substrate walk plane. Signed relief may be recessed; hide/remesh carrier face rather than overdraw embedded negative geometry.','performance':'Triangle budget measured only, not target device GPU FPS.'}
(E/'true-physical-material.json').write_text(json.dumps(out,indent=2)+'\n')
print('DONE',out['triangles_period_near'],out['triangles_period_far'],len(tests),out['seam_station_comparisons'],out['signed_height_mm_range'],flush=True)
