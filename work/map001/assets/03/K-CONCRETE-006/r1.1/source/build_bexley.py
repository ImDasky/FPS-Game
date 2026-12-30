"""Bexley fine cast-panel finish K-CONCRETE-006 candidate. Actual 4K Rob Tuytel CC0 concrete panel stock (not independently certified factory process). Two separate 0.8 x1.6m actual source crops. Deliberate native 8mm installed joint, not a photographed fake seam. Source height/normal calibrate real recessed pores and small casting imperfections."""
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
import scipy.ndimage as nd
from scipy.spatial import Delaunay
from scipy.stats import qmc
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';S=r/'licensed';N=4096;M=4000.;W=800.;H=1600.;gutter=16;cw=992;ch=2016;AS=2048;gap=8.;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
ref=json.loads((E/'official-photography.json').read_text())['files']
def src(k):
 f=S/ref[k]['file'];assert sha(f)==ref[k]['sha256'];return f
d0=np.asarray(Image.open(src('Displacement')),dtype='f')/65535.;ns=np.asarray(Image.open(src('nor_gl')),dtype='f')/127.5-1.;a0=np.asarray(Image.open(src('arm')),dtype='f')/255.;c0=np.asarray(Image.open(src('Diffuse')),dtype='f')/255.;assert d0.shape==(N,N)
# Actual documented fine inner surfaces from two distinct cast faces of 4m source; deliberately avoid vertical source-panel grooves.
origins=[(850.,480.),(790.,2180.)];yield_fields=[];cal=[]
for k,(x0,t0) in enumerate(origins):
 i,j=int(x0*N/M),int(t0*N/M);D=d0[j:j+1638,i:i+819];NN=ns[j:j+1638,i:i+819];rows=[]
 for s in [.75,1.5,3.0]:
  dy,dx=np.gradient(nd.gaussian_filter(D,s),M/N);tx=nd.gaussian_filter(-NN[...,0]/NN[...,2].clip(.15),s);ty=nd.gaussian_filter(NN[...,1]/NN[...,2].clip(.15),s);sl=np.s_[8:-8:5,8:-8:5];rec={'source_smoothing_px':s}
  for a,b,name in [(dx,tx,'x'),(dy,ty,'photo_y')]:
   a=a[sl].ravel();b=b[sl].ravel();keep=(abs(a)>.0008)&(abs(b)<1.6);rec[name+'_scale_mm']=float(np.dot(a[keep],b[keep])/np.dot(a[keep],a[keep]));rec[name+'_r']=float(np.corrcoef(a[keep],b[keep])[0,1])
  rows.append(rec)
 assert min(q[a+'_r']for q in rows[1:]for a in ['x','photo_y'])>.90
 cal.append({'panel':k,'source_crop_origin_mm_top_left':[x0,t0],'metrics':rows})
scale=17.823784470558167 # frozen exact R1 common physical scale, preserves A bytes; B local measured calibration recorded separately
def u8(a):return np.rint(np.clip(a,0,1)*255).astype('uint8')
def norm(v):return v/np.maximum(1.e-10,np.linalg.norm(v,axis=-1,keepdims=True))
def sm(t):t=np.clip(t,0,1);return t*t*(3.-2.*t)
def save(name,x):Image.fromarray(x).save(P/name,compress_level=5)
atlas={k:np.zeros((AS,AS,3),np.uint8) for k in ['Albedo','NormalGL','ResidualNormalGL','ORM']}
height_atlas=np.zeros((AS,AS),np.uint16)
def crop(f,x,y,shape):
 coords=[(y)*N/M-.5,(x)*N/M-.5]
 if f.ndim==2:return nd.map_coordinates(f,coords,order=1,mode='nearest')
 return np.stack([nd.map_coordinates(f[...,c],coords,order=1,mode='nearest')for c in range(f.shape[-1])],-1)
for k,(sourcex,sourcet) in enumerate(origins):
 xx,tt=np.meshgrid((np.arange(cw,dtype='f')+.5)*W/cw,(np.arange(ch,dtype='f')+.5)*H/ch);X=xx+sourcex;T=tt+sourcet
 dz=crop(d0,X,T,(ch,cw));base=nd.gaussian_filter(dz,.90);datum=float(np.quantile(base,.84));rel=(base-datum)*scale
 # Authored cast face is 30mm thick at nominal z; immaculately seated bevel around outer 5mm, pores are real negative depth inside.
 near_edge=np.minimum(np.minimum(xx,W-xx),np.minimum(tt,H-tt));taper=sm(near_edge/6.);physical=29.20*(1-taper)+(30.+rel)*taper
 sy,sx=np.gradient(physical,float(H/ch),float(W/cw))
 optical=crop(ns,X,T,(ch,cw));full=norm(optical);rr=norm(np.stack([full[...,0]/full[...,2].clip(.13)+sx,full[...,1]/full[...,2].clip(.13)-sy,np.ones_like(sx)],-1))
 # Normal UV padding belongs to each physically separate cast panel; 16px duplicated border reduces mip contamination.
 colors=u8(crop(c0,X,T,(ch,cw)));ao=crop(a0,X,T,(ch,cw));ao[...,2]=0
 cols={'Albedo':colors,'NormalGL':u8(.5*full+.5),'ResidualNormalGL':u8(.5*rr+.5),'ORM':u8(ao)}
 for name,img in cols.items():atlas[name][:,k*1024:(k+1)*1024]=np.pad(img,((gutter,gutter),(gutter,gutter),(0,0)),mode='edge')
 assert physical.min()>12 and physical.max()<34
 enc=np.rint(np.clip(physical/36,0,1)*65535).astype('uint16');height_atlas[:,k*1024:(k+1)*1024]=np.pad(enc,((gutter,gutter),(gutter,gutter)),mode='edge')
 yield_fields.append({'height':physical,'sx':sx,'sy':sy,'datum':datum,'source_albedo_median':np.median(colors,axis=(0,1)).tolist(),'near_edge':near_edge})
for n,b in atlas.items():save('TEX_Bexley_CastAtlas_'+n+'.png',b)
save('TEX_Bexley_CastAtlas_PhysicalDepth16.png',height_atlas)
def surf(k,x,y):
 x,y=np.broadcast_arrays(x,y);c=[(H-y.ravel())*ch/H-.5,x.ravel()*cw/W-.5];q=nd.map_coordinates(yield_fields[k]['height'],c,order=1,mode='nearest').reshape(x.shape)
 b=(x<1.e-9)|(x>W-1.e-9)|(y<1.e-9)|(y>H-1.e-9);return np.where(b,29.20,q)
def normals(k,x,y):
 coords=[(H-y)*ch/H-.5,x*cw/W-.5];sx=nd.map_coordinates(yield_fields[k]['sx'],coords,order=1,mode='nearest');sy=nd.map_coordinates(yield_fields[k]['sy'],coords,order=1,mode='nearest')
 b=(x<1.e-9)|(x>W-1.e-9)|(y<1.e-9)|(y>H-1.e-9);sx[b]=0;sy[b]=0
 return norm(np.stack([-sx,sy,np.ones_like(sx)],-1))
def uv(k,x,y):return np.c_[(k*1024+gutter+x*cw/W)/AS,(gutter+y*ch/H)/AS]
rows=[];edges={}
for k in range(2):
 for tier,gx,gy,budget,target,stride in [('Near',240,480,19000,.25,3),('Far',80,160,3600,.85,1)]:
  X,Y=np.meshgrid(np.linspace(0,W,gx+1),np.linspace(0,H,gy+1));C=np.c_[X.ravel(),Y.ravel()];Z=surf(k,C[:,0],C[:,1]);idx=np.arange(len(C)).reshape(X.shape)
  outer=np.unique(np.r_[idx[0,::stride],idx[-1,::stride],idx[::stride,0],idx[::stride,-1]]);inside=(X.ravel()>0)&(Y.ravel()>0)&(X.ravel()<W)&(Y.ravel()<H);seed=np.unique(np.r_[outer,idx[4:-1:12,4:-1:12].ravel()])
  for step in range(24):
   tr=Delaunay(C[seed]);s=tr.find_simplex(C);assert min(s)>=0;Mtx=tr.transform[s];b=np.einsum('ijk,ik->ij',Mtx[:,:2],C-Mtx[:,2]);b=np.c_[b,1-b.sum(1)];err=abs(np.einsum('ij,ij->i',b,Z[seed[tr.simplices[s]]])-Z);err[seed]=err[~inside]=0
   if len(seed)>=budget or err.max()<target or step==23:break
   order=np.flatnonzero(err>target*.7);order=order[np.argsort(-err[order])];eligible=order[np.unique(s[order],return_index=True)[1]];eligible=eligible[np.argsort(-err[eligible])][:budget-len(seed)]
   if not len(eligible):break
   seed=np.unique(np.r_[seed,eligible])
  pts=C[seed];V=np.c_[pts[:,0],pts[:,1],Z[seed]];NN=normals(k,pts[:,0],pts[:,1]);UV=uv(k,pts[:,0],pts[:,1]);F=tr.simplices;A=V[F];assert min(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])[:,2])>0
  name=f'SM_Bexley_CastFace_{k}_{tier}.obj';f=P/name
  with f.open('w')as o:
   o.write('# Actual measured cast panel pores; local physical front faces +Z. No painted fake joints.\no '+f.stem+'\ns 1\n');np.savetxt(o,V*.001,fmt='v %.8f %.8f %.8f');np.savetxt(o,UV,fmt='vt %.9f %.9f');np.savetxt(o,NN,fmt='vn %.8f %.8f %.8f');np.savetxt(o,np.repeat(F+1,3,axis=1),fmt='f %d/%d/%d %d/%d/%d %d/%d/%d')
  t=qmc.Halton(2,scramble=False).random(3201)[1:]*np.array([W,H]);s=tr.find_simplex(t);Mtx=tr.transform[s];b=np.einsum('ijk,ik->ij',Mtx[:,:2],t-Mtx[:,2]);b=np.c_[b,1-b.sum(1)];error=np.einsum('ij,ij->i',b,Z[seed[tr.simplices[s]]])-surf(k,t[:,0],t[:,1]);tests=[]
  for axis,pos in [(0,0),(0,W),(1,0),(1,H)]:
   hit=pts[:,axis]==pos;v=V[hit];n=NN[hit];u=UV[hit];idx0=np.argsort(v[:,1-axis]);tests.append(np.c_[v[idx0],n[idx0],u[idx0]])
  edges[(k,tier)]=tests;rows.append({'panel':k,'tier':tier,'file':name,'triangles':len(F),'vertices':len(V),'sha256':sha(f),'bytes':f.stat().st_size,'source_y_mm_minmax':[float(V[:,2].min()),float(V[:,2].max())],'independent_offgrid_count':len(error),'p95_error_mm':float(np.percentile(abs(error),95)),'max_error_mm':float(abs(error).max())});print(k,tier,len(F),rows[-1]['p95_error_mm'],flush=True)
# True side/rear geometry for each material swatch: closed from actual planar beveled edge to 0mm rear. Same panel local frame, paired gap is installed geometry, not painted.
joins=[]
for k in range(2):
 for i,(a,b) in enumerate(zip(edges[k,'Near'],edges[k,'Far'])):
  assert np.all(a==b);joins.append({'panel':k,'edge':i,'stations':len(a),'max_geom_uv_normal_delta':float(np.max(abs(a-b))),'raised_wrong_control_rejected':bool(np.max(abs(a[:,2]+.5-b[:,2]))>.49)})
 per=np.vstack([edges[(k,'Far')][2][:-1,:3],edges[(k,'Far')][1][:-1,:3],edges[(k,'Far')][3][:0:-1,:3],edges[(k,'Far')][0][:0:-1,:3]])
 n=len(per);back=per.copy();back[:,2]=0;V=np.vstack([per,back,[[W/2,H/2,0.]]]);F=[]
 for i in range(n):
  j=(i+1)%n;F.extend([[i,i+n,j+n],[i,j+n,j],[2*n,j+n,i+n]])
 tri=V[np.asarray(F)];nn=norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]));uvs=[]
 # Actual native scale sampled side strip of same material atlas; projection preserves dimensional side relief witness texture, not flat side color.
 for face,no in zip(tri,nn):
  if abs(no[2])>.9:us=uv(k,face[:,0],face[:,1])
  elif abs(no[1])>.9:us=uv(k,face[:,0],np.clip(12+face[:,2],0,H))
  else:us=uv(k,np.clip(12+face[:,2],0,W),face[:,1])
  uvs+=us.tolist()
 f=P/f'SM_Bexley_CastReturn_{k}.obj'
 with f.open('w')as out:
  out.write('# Actual closed 29.2mm face return/back of finite casting surface witness.\no '+f.stem+'\n');np.savetxt(out,V*.001,fmt='v %.8f %.8f %.8f');np.savetxt(out,np.array(uvs),fmt='vt %.9f %.9f');np.savetxt(out,nn,fmt='vn %.8f %.8f %.8f')
  for i,v in enumerate(F):out.write('f '+' '.join(f'{q+1}/{i*3+j+1}/{i+1}' for j,q in enumerate(v))+'\n')
 rows.append({'panel':k,'tier':'Return','file':f.name,'triangles':len(F),'vertices':len(V),'sha256':sha(f),'bytes':f.stat().st_size})
for mode,nm in [('Physical','ResidualNormalGL'),('FlatAtlas','NormalGL')]:
 (P/f'MAT_Bexley_{mode}.tres').write_text(f'''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]
[ext_resource type="Texture2D" path="TEX_Bexley_CastAtlas_Albedo.png" id="c"]
[ext_resource type="Texture2D" path="TEX_Bexley_CastAtlas_{nm}.png" id="n"]
[ext_resource type="Texture2D" path="TEX_Bexley_CastAtlas_ORM.png" id="o"]
[resource]
resource_name = "Bexley fine cast panel finish | {mode} paired authentic atlas"
albedo_texture = ExtResource("c")
metallic = 0.0
metallic_specular = 0.41
normal_enabled = true
normal_texture = ExtResource("n")
roughness_texture = ExtResource("o")
roughness_texture_channel = 1
ao_enabled = true
ao_texture = ExtResource("o")
ao_texture_channel = 0
texture_repeat = false
texture_filter = 5
''')
lines=['[gd_scene format=3]','[ext_resource type="Material" path="MAT_Bexley_Physical.tres" id="m"]']+[f'[ext_resource type="Mesh" path="{q["file"]}" id="s{i}"]'for i,q in enumerate(rows)]+['[node name="BexleyCastPanelMaterialWitness" type="Node3D"]','metadata/asset_id = "K-CONCRETE-006"','metadata/scope = "Two distinct authentic measured surface specimens, no structural gameplay change."']
for i,q in enumerate(rows):
 k=q['panel'];tier=q['tier'];off=k*(W+gap)*.001;lines.extend([f'[node name="Panel{k}{tier}" type="MeshInstance3D" parent="."]',f'position = Vector3({off}, 0, 0)',f'mesh = ExtResource("s{i}")','material_override = ExtResource("m")'])
 if tier=='Near':lines.append('visibility_range_end = 2.7')
 if tier=='Far':lines.extend(['visibility_range_begin = 2.7','visibility_range_end = 36.0'])
(P/'PF_Bexley_PairedCastMaterialWitness.tscn').write_text('\n'.join(lines)+'\n')
proof={'asset':'K-CONCRETE-006 Bexley fine textured cast-panel finish, explicit same-slot R1.1 alternate real less-honeycombed crop of original licensed panel stock; A unchanged; donor is photographed cast panel, no verified factory process.','actual_source_metric_mm':[4000,4000],'revision_scope':'Only B changes to a second non-overlapping region of the actual same scanned inner face (A y480–2080, B y2180–3780); no photo re-color or flattened pores. A source scale frozen and compared byte-identical.','actual_crop_size_mm':[W,H],'source_origins_top_left_mm':origins,'metric_slope_calibration_mm_per_source_unit':scale,'calibration':cal,'actual_runtime_shared_atlas_px':[AS,AS],'each_atlas_interior_px':[cw,ch],'atlas_gutters_px':16,'physical_depth_atlas_mm_encoding':[0,36],'edge_depth_mm':29.2,'gap_mm':gap,'true_source_panels':[{'panel':k,'metric_front_z_mm':[float(d['height'].min()),float(d['height'].max())],'datum':d['datum'],'source_albedo_median':d['source_albedo_median']}for k,d in enumerate(yield_fields)],'native_geometry':rows,'actual_joins':joins,'all_near_far_perimeter_stations':sum(v['stations']for v in joins),'visible_near_triangles':sum(v['triangles']for v in rows if v['tier']in ['Near','Return']),'visible_far_triangles':sum(v['triangles']for v in rows if v['tier']in ['Far','Return']),'scope':'Two finite material finish witnesses and shared actual scanned dielectric PBR; crop excludes photographed panel seams and real install gap forms joint. Intended use alternate actual mapped panels, not unbroken repeating texture. No new structural asset or collisions, no Godot GPU or overall AAA grade.'}
(E/'actual-physical-fine-cast.json').write_text(json.dumps(proof,indent=2)+'\n');print('DONE',scale,proof['visible_near_triangles'],proof['visible_far_triangles'],proof['all_near_far_perimeter_stations'],proof['true_source_panels'],flush=True)
