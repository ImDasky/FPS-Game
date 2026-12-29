"""Bramwell floated cement repair finish, K-CONCRETE-005 explicit R2 correction. A true photo-registered 1.0m mortar tile plus 1.4m bounded transition: original Concrete040 cast material physically prepared and filled by measured mortar source. Original nominal substrate/collision unchanged."""
from pathlib import Path
import json,hashlib,shutil
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import Delaunay
from scipy.stats import qmc
r=Path(__file__).resolve().parents[1];S=r/'licensed';B=r/'receiver';P=r/'production';E=r/'evidence';H=2048;W=1400.;M=1000.;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
donor=json.loads((E/'official-photography.json').read_text())['files'];old=json.loads((E/'receiving-existing-cast-source.json').read_text())['files']
def src(k):f=S/donor[k]['file'];assert sha(f)==donor[k]['sha256'];return f
def rx(k):
 f=next(B.glob('*_'+k+'.png'));entry=next(q for q in old if q['file']==f.name);assert sha(f)==entry['sha256'];return f
def im(f):return np.asarray(Image.open(f),dtype=np.float32)
def out(n,a):Image.fromarray(a).save(P/n,compress_level=5)
def u8(z):return np.round(np.clip(z,0,1)*255).astype('uint8')
def norm(n):return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1.e-9)
def sm(x):x=np.clip(x,0,1);return x*x*(3.-2.*x)
def lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x):return np.where(x<=.0031308,x*12.92,1.055*np.maximum(0,x)**(1./2.4)-.055)
from png_gray16_exact import decode_gray16_alpha
true16,source_alpha=decode_gray16_alpha(src('Displacement'));h0=true16.astype(np.float32)/65535.;n0=im(src('nor_gl'))/127.5-1.;a0=im(src('arm'))/255.;c0=im(src('Diffuse'))/255.;cal=[]
for sigma in [.5,.8,1.,2.,4.]:
 dy,dx=np.gradient(gaussian_filter(h0,sigma,mode='wrap'),M/H);nx=gaussian_filter(-n0[...,0]/n0[...,2].clip(.16),sigma,mode='wrap');ny=gaussian_filter(n0[...,1]/n0[...,2].clip(.16),sigma,mode='wrap');sl=np.s_[8:-8:5,8:-8:5];record={'source_sigma':sigma}
 for k,x,y in [('x',dx[sl],nx[sl]),('z',dy[sl],ny[sl])]:
  x=x.ravel();y=y.ravel();keep=(abs(x)>.0008)&(abs(y)<1.6);record[k+'_mm_per_source_unit']=float(np.dot(x[keep],y[keep])/np.dot(x[keep],x[keep]));record[k+'_r']=float(np.corrcoef(x[keep],y[keep])[0,1])
 cal.append(record)
scale=float(np.mean([q[k+'_mm_per_source_unit']for q in cal[1:3]for k in ['x','z']]))
assert scale>0 and min(q[k+'_r']for q in cal[1:3] for k in ['x','z'])>.85,(scale,cal)
# Finer source slopes align, broader vendor normal detail does not. Retain original full PBR, apply only high-pass original optical components to the physical patch so coarse photographic slope does not double or contradict geometry.
# Separate reusable 1.0m authentic dielectric mortar material, not blended with receiving base.
shutil.copyfile(src('Diffuse'),P/'TEX_Bramwell_FloatedAlbedo.jpg');shutil.copyfile(src('nor_gl'),P/'TEX_Bramwell_FloatedNormalGL.jpg');out('TEX_Bramwell_TrueHeight16.png',true16)
a=a0.copy();a[...,2]=0;out('TEX_Bramwell_FloatedORM.png',u8(a))
# Full 1.4m receiving stock period at original physical scale. A once-applied repair patch crops a bounded non-repeating region of the 1.0m mortar photograph.
X,Z=np.meshgrid((np.arange(H,dtype='f')+.5)*W/H,(np.arange(H,dtype='f')+.5)*W/H)
oldh=im(rx('HeightSource16'))/65535.;old_h=(gaussian_filter(oldh,1.15)-np.median(oldh))*8.0
oldcolor=im(rx('BaseColor'))/255.;oldn=im(rx('NormalGL'))/127.5-1.;oldrough=im(rx('Roughness'))/255.;oldao=im(rx('AO'))/255.
def mortar(f):
 # Non-rotated physically measured source capture; no stretching or repeated decorative stamp.
 coords=[(Z-225)*H/M-.5,(X-196)*H/M-.5]
 if f.ndim==2:return map_coordinates(f,coords,order=1,mode='nearest')
 return np.stack([map_coordinates(f[...,i],coords,order=1,mode='nearest')for i in range(f.shape[-1])],-1)
newh=mortar(gaussian_filter(h0,1.10,mode='wrap'))
newy=(newh-np.median(newh))*scale
# Irregular hand-cut repair perimeter: rounded squared shoulders with occasional actual receiver asperities remaining. No procedural noise; boundary displacement derives from direct scanned source height.
cx,cz=696.,725.;sx,sz=325.,430.
q=((abs(X-cx)/sx)**10+(abs(Z-cz)/sz)**10)**(1/10)
d=(1-q)*min(sx,sz); contact_defect=np.clip(old_h*2.0,-4.0,4.0);d+=contact_defect
m=sm(d/11.);m[m<1e-6]=0
# Physically ruled upper repair mortar around original walk reference, leaving restrained real original scan relief (no photometric height invented from albedo).
repair=newy+1.45
lip=1.35*sm(d/3.)*(1-sm((d-3.)/11.))
newy_final=old_h*(1-m)+repair*m+lip
# Explicit prepared surface removed beneath the patch; final fill thickness positive where new mortar is actually present. Untouched stock remains outside.
prepped=np.minimum(old_h-3.25*m,newy_final-1.25*m)
physical_fill=newy_final-prepped
# 32mm outer contact zone transitions smoothly to original planar carrier at the exact 1.4m module edge; no visible overlap, preserve substrate collider.
shore=np.minimum(np.minimum(X,W-X),np.minimum(Z,W-Z));edge=sm(shore/32.)
y=newy_final*edge
alpha=m
out('TEX_Bramwell_RepairAlbedo.png',u8(srgb(lin(oldcolor)*(1-alpha[...,None])+lin(mortar(c0))*alpha[...,None])))
oa=mortar(a0);rough=oldrough*(1-alpha)+oa[...,1]*alpha;ao=oldao*(1-alpha)+oa[...,0]*alpha
out('TEX_Bramwell_RepairORM.png',u8(np.stack([ao,rough,np.zeros_like(alpha)],-1)))
# Optical micro slopes: actual source normal minus each source's macro physical slope, additional physical transition slope already exists in mesh.
dt=W/H
oyz,oyx=np.gradient(old_h,dt);nyz,nyx=np.gradient(newy,dt);fromsrc=mortar(n0)
oldrx=oldn[...,0]/oldn[...,2].clip(.2)+oyx*edge;oldry=oldn[...,1]/oldn[...,2].clip(.2)-oyz*edge
nsx=fromsrc[...,0]/fromsrc[...,2].clip(.2);nsy=fromsrc[...,1]/fromsrc[...,2].clip(.2);newrx=nsx-gaussian_filter(nsx,3.5);newry=nsy-gaussian_filter(nsy,3.5)
res=norm(np.stack([oldrx*(1-alpha)+newrx*alpha,oldry*(1-alpha)+newry*alpha,np.ones_like(alpha)],-1))
out('TEX_Bramwell_RepairResidualNormalGL.png',u8(.5*res+.5))
ylo=min(-8.,float(y.min()));yhi=max(8.,float(y.max()));out('TEX_Bramwell_RepairMetricHeight16.png',np.rint(np.clip((y-ylo)/(yhi-ylo),0,1)*65535).astype('uint16'));out('TEX_Bramwell_ApplicationMask.png',u8(alpha))
source_sy,source_sx=np.gradient(y,dt)
# Ensure exact flat planar boundary y=0 and normal (0,1,0) at every whole 1.4m native joining station.
def surf(x,t):
 x,t=np.broadcast_arrays(x,t);flatx=x.ravel();flatz=t.ravel();coords=[flatz*H/W-.5,flatx*H/W-.5];z=map_coordinates(y,coords,order=1,mode='nearest').reshape(x.shape)
 edge_at=(x<=1e-9)|(t<=1e-9)|(x>=W-1e-9)|(t>=W-1e-9);return np.where(edge_at,0,z)
def normals(x,t):
 coords=[t*H/W-.5,x*H/W-.5];a=map_coordinates(source_sx,coords,order=1,mode='nearest');b=map_coordinates(source_sy,coords,order=1,mode='nearest')
 boundary=(x<=1e-9)|(t<=1e-9)|(x>=W-1e-9)|(t>=W-1e-9);a[boundary]=0;b[boundary]=0;return norm(np.stack([-a,np.ones_like(a),-b],-1))
rows=[];edge_sets={}
for tier,budget,target in [('Near',27500,.15),('Far',5200,.65)]:
 g=320 if tier=='Near'else 160;stride=2 if tier=='Near'else 1
 xx,tt=np.meshgrid(np.linspace(0,W,g+1),np.linspace(0,W,g+1));C=np.c_[xx.ravel(),tt.ravel()];Y=surf(C[:,0],C[:,1]);ij=np.arange(len(C)).reshape(xx.shape);per=np.unique(np.r_[ij[0,::stride],ij[-1,::stride],ij[::stride,0],ij[::stride,-1]])
 keep=((C[:,0]>0)&(C[:,0]<W)&(C[:,1]>0)&(C[:,1]<W));seed=np.unique(np.r_[per,ij[4:-1:12,4:-1:12].ravel()])
 for i in range(24):
  tr=Delaunay(C[seed]);s=tr.find_simplex(C);assert min(s)>=0;Mtx=tr.transform[s];b=np.einsum('ijk,ik->ij',Mtx[:,:2],C-Mtx[:,2]);b=np.c_[b,1-b.sum(1)];err=abs(np.einsum('ij,ij->i',b,Y[seed[tr.simplices[s]]])-Y);err[seed]=err[~keep]=0
  if len(seed)>=budget or err.max()<target or i==23:break
  order=np.flatnonzero(err>target*.7);order=order[np.argsort(-err[order])];elig=order[np.unique(s[order],return_index=True)[1]];elig=elig[np.argsort(-err[elig])][:budget-len(seed)]
  if not len(elig):break
  seed=np.unique(np.r_[seed,elig])
 xyz=C[seed];V=np.c_[xyz[:,0],Y[seed],xyz[:,1]];N=normals(xyz[:,0],xyz[:,1]);uv=np.c_[xyz[:,0]/W,1-xyz[:,1]/W];F=tr.simplices[:,[0,2,1]];assert np.all(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,1]>0)
 fname=f'SM_Bramwell_RepairContact_{tier}.obj';f=P/fname
 with f.open('w')as w:
  w.write('# Real cast receiving top and floated repair physical coat. Exact 1.4m planar-compatible edges + exact native UV.\no '+f.stem+'\ns 1\n');np.savetxt(w,V*.001,fmt='v %.8f %.8f %.8f');np.savetxt(w,uv,fmt='vt %.8f %.8f');np.savetxt(w,N,fmt='vn %.8f %.8f %.8f');np.savetxt(w,np.repeat(F+1,3,axis=1),fmt='f %d/%d/%d %d/%d/%d %d/%d/%d')
 u=qmc.Halton(2,scramble=False).random(4001)[1:]*W;ss=tr.find_simplex(u);Mtx=tr.transform[ss];b=np.einsum('ijk,ik->ij',Mtx[:,:2],u-Mtx[:,2]);b=np.c_[b,1-b.sum(1)];dd=np.einsum('ij,ij->i',b,Y[seed[tr.simplices[ss]]])-surf(u[:,0],u[:,1]);edges=[]
 for ax,pos in [(0,0),(0,W),(1,0),(1,W)]:
  ind=xyz[:,ax]==pos;v=V[ind];n=N[ind];u=uv[ind];k=np.argsort(v[:,2*(1-ax)]);assert np.all(v[:,1]==0)and np.all(n[:,1]==1);edges.append(np.c_[v[k],n[k],u[k]])
 edge_sets[tier]=edges
 rows.append({'tier':tier,'mesh':fname,'triangles':len(F),'vertices':len(V),'physical_y_mm':[float(V[:,1].min()),float(V[:,1].max())],'rms_mm':float(np.sqrt(np.mean(dd**2))),'p95_mm':float(np.percentile(abs(dd),95)),'max_mm':float(abs(dd).max()),'independent_samples':len(dd),'sha256':sha(f),'bytes':f.stat().st_size})
 print(tier,len(F),rows[-1]['p95_mm'],flush=True)
seams=[]
for i,(near,far) in enumerate(zip(edge_sets['Near'],edge_sets['Far'])):
 assert np.all(near==far);seams.append({'edge':i,'stations':len(near),'max_position_normal_uv_error':float(abs(near-far).max()),'flat_host_compatible':True,'wrong_raised_control_rejected':bool(np.max(abs(near[:,1]+.4-far[:,1]))>.39)})
for name,color,n,orm in [('Floated','FloatedAlbedo.jpg','FloatedNormalGL.jpg','FloatedORM.png'),('Repair','RepairAlbedo.png','RepairResidualNormalGL.png','RepairORM.png')]:
 (P/('MAT_Bramwell_'+name+'.tres')).write_text(f'''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]
[ext_resource type="Texture2D" path="TEX_Bramwell_{color}" id="c"]
[ext_resource type="Texture2D" path="TEX_Bramwell_{n}" id="n"]
[ext_resource type="Texture2D" path="TEX_Bramwell_{orm}" id="o"]
[resource]
resource_name = "Bramwell floated repair mortar | {name}"
albedo_texture = ExtResource("c")
metallic = 0.0
metallic_specular = 0.38
normal_enabled = true
normal_texture = ExtResource("n")
roughness_texture = ExtResource("o")
roughness_texture_channel = 1
ao_enabled = true
ao_texture = ExtResource("o")
ao_texture_channel = 0
texture_repeat = {'true'if name=='Floated'else'false'}
texture_filter = 5
''')
(P/'PF_Bramwell_RepairContact.tscn').write_text('''[gd_scene format=3]
[ext_resource type="Material" path="MAT_Bramwell_Repair.tres" id="m"]
[ext_resource type="Mesh" path="SM_Bramwell_RepairContact_Near.obj" id="n"]
[ext_resource type="Mesh" path="SM_Bramwell_RepairContact_Far.obj" id="f"]
[node name="Bramwell_RepairContact" type="Node3D"]
metadata/asset_id = "K-CONCRETE-005"
metadata/scope = "Optional physical replacement of original visible 1.4m cast skin; original collision stays intact."
[node name="Near" type="MeshInstance3D" parent="."]
mesh = ExtResource("n")
material_override = ExtResource("m")
visibility_range_end = 2.7
[node name="Far" type="MeshInstance3D" parent="."]
mesh = ExtResource("f")
material_override = ExtResource("m")
visibility_range_begin = 2.7
visibility_range_end = 36.0
''')
info={'asset':'K-CONCRETE-005 Bramwell floated repair R2 explicitly revised visual witness; same inventory slot','authentic_source_period_mm':M,'original_receiver_period_mm':W,'original_receiver_pin':'fdad222e73dd958e4ca08723af4c703d3b1eebfc','original_receiver':'K-CONCRETE-001 authentic Concrete040 pinned actual source bytes, baseline authored 8mm/unit, not re-calibrated survey','height_to_normal_scale_mm':scale,'new_source_calibration':cal,'calibration_scope':'Use sigma .8 and 1.0 where both axes source height and normal correlate .861.. .910; broader source normal slopes disagree (actual measured lower r retained). No broad photogrammetric calibration claim; near-scale estimate and high-pass optical residual only.','physical_patch_bbox_mm':[2*sx,2*sz],'physical_trowelled_rolled_edge_max_mm':float(lip.max()),'feather_width_mm':11.0,'undisturbed_outer_no_new_material_percent':float(100*np.mean(alpha==0)),'new_fully_repaired_percent':float(100*np.mean(alpha>.999)),'prepared_cut_volume_cm3':float(np.sum(np.maximum(old_h-prepped,0))*dt**2/1000),'new_mortar_filled_volume_cm3':float(np.sum(physical_fill)*dt**2/1000),'fully_applied_min_fill_mm':float(min(physical_fill[alpha>.999])),'signed_native_y_mm_range':[float(y.min()),float(y.max())],'metric_height_encoding_mm_range':[ylo,yhi],'outer_edge_planar_width_mm':32.0,'outermost_actual_pixel_height_max_mm':float(np.max(abs(y[shore<.4]))),'paired_native_meshes':rows,'edge_checks':seams,'new_supplier_note':'CC0 Grey Plaster 03, actual light troweled plaster-concrete photo; supplier does not certify binder chemistry. Selected to represent fine cementitious finish optically rather than dark stained R1.','exact_16bit_gray_alpha_preservation':{'source_sha256':sha(src('Displacement')),'decoded_gray_sha256':hashlib.sha256(true16.tobytes()).hexdigest(),'decoded_native_minmax':[int(true16.min()),int(true16.max())],'source_alpha_minmax':[int(source_alpha.min()),int(source_alpha.max())]},'source_color_term_only':'No diffuse used to derive heights; repair bounds are hand-shaped, local contact microvariation derived from actual stock height. Color, normals, AO/roughness use actual independently sourced maps, transformed together.','scope':'Source geometry and material candidate only; no host scene changes or new collision. Exact planar outer contact and shared unchanged support collision.'}
(E/'physical-repair-construction.json').write_text(json.dumps(info,indent=2)+'\n');print('DONE',scale,info['signed_native_y_mm_range'],info['fully_applied_min_fill_mm'],info['new_mortar_filled_volume_cm3'],flush=True)
