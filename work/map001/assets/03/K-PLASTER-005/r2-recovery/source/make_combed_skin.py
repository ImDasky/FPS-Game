"""Heathwyn R2 NEW recovery, finite photographic upper skim for the authenticated Alderwick masonry, all dimensions mm. Run after fetch_stock.py."""
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import Delaunay
from scipy.stats import qmc
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';S=r/'licensed';W=2000.;H=1749.;YS=1251.;Z0=134.;SLOPE_SCALE=15.78; D=E/'official-photography.json';catalog=json.loads(D.read_text())['files']
def sh(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(k):
 f=S/catalog[k]['file'];assert sh(f)==catalog[k]['sha256'];return Image.open(f)
# Native 0.48828125 mm metres-locked capture; finite central crop over exactly 1.749 x 2.000 metres, no repeats/tiling. Bilinear phasing for physical coordinates.
depth=np.asarray(load('Displacement'),dtype='f')/65535;hz=gaussian_filter(depth,.85);n0=(np.asarray(load('nor_gl'),dtype='f')/127.5-1); cross=[]
for sig in [1.5,3.0]:
 dy,dx=np.gradient(gaussian_filter(depth,sig),2000/4096);tx=gaussian_filter(-n0[...,0]/n0[...,2].clip(.15),sig);ty=gaussian_filter(n0[...,1]/n0[...,2].clip(.15),sig);ss=np.s_[8:-8:8,8:-8:8];x=dx[ss].ravel();y=dy[ss].ravel();ax=tx[ss].ravel();ay=ty[ss].ravel();keep=(abs(x)+abs(y)>.003)&(abs(ax)+abs(ay)<1.4)
 cross.append({'source_sigma_px':sig,'scale_x_mm':float(np.dot(x[keep],ax[keep])/np.dot(x[keep],x[keep])),'scale_y_mm':float(np.dot(y[keep],ay[keep])/np.dot(y[keep],y[keep])),'pearson_x':float(np.corrcoef(x[keep],ax[keep])[0,1]),'pearson_y':float(np.corrcoef(y[keep],ay[keep])[0,1])})
assert all(14<a['scale_x_mm']<17 and 14<a['scale_y_mm']<17 and min(a['pearson_x'],a['pearson_y'])>.94 for a in cross)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def src(x,y):
 x,y=np.broadcast_arrays(x,y); u=x.ravel()*4096/2000-.5;t=(2000-(2000-H)/2-y.ravel())*4096/2000-.5;v=map_coordinates(hz,[t,u],order=1,mode='nearest').reshape(x.shape)
 # The skirt meets the actual measured 5.2mm-high terminal bead of the original glazed upper return. Do not cover a tile or the cleanout panel.
 raw=3.1+(v-.215)*SLOPE_SCALE; return 5.2+(np.maximum(raw,2.20)-5.2)*smooth(y/11.)
def pxsave(pa,a):Image.fromarray(a).save(P/pa,compress_level=5)
# Native material retains calibrated coarse slope in the geometry, only the high-pass tangent-normal residual is carried optically.
box=(0,int(round(((W-H)/2)/W*4096)),4096,int(round((1-((W-H)/2)/W)*4096))); dims=(2048,1791)
def crop(im):return im.crop(box).resize(dims,Image.Resampling.LANCZOS)
crop(load('Diffuse')).convert('RGB').save(P/'TEX_Heathwyn_Clay.jpg',quality=96,subsampling=0)
arm=np.asarray(crop(load('arm')).convert('RGB')).copy();arm[...,2]=0;pxsave('TEX_Heathwyn_ORM.png',arm)
lo=gaussian_filter(n0,(5.6,5.6,0));v=np.dstack([n0[...,0]-lo[...,0],n0[...,1]-lo[...,1],n0[...,2].clip(.3)]);v/=np.linalg.norm(v,axis=2,keepdims=True);dn=crop(Image.fromarray(np.rint(np.clip(v*.5+.5,0,1)*255).astype('uint8')));dn.save(P/'TEX_Heathwyn_MicroNormalGL.png',compress_level=5)
# Exact 16-bit licensed donor covers all chunks; recoverable physical map saved as 16-bit metric relative to 0..16mm application, not as a fake grayscale photo.
xx,yy=np.meshgrid((np.arange(2048)+.5)*W/2048,H-(np.arange(1791)+.5)*H/1791);metric=src(xx,yy);pxsave('TEX_Heathwyn_MetricDepth16.png',np.rint(np.clip(metric/16,0,1)*65535).astype('uint16'))
def name(tx,ty,l): return f'SM_Heathwyn_{tx}_{ty}_{l}'
cellW=W/3;cellH=H/3;records=[];edgefds={}
def bake(ix,iy,l):
 x0=ix*cellW;y0=iy*cellH;x1=(ix+1)*cellW;y1=(iy+1)*cellH;gx=240 if l=='Near' else 80;gy=210 if l=='Near' else 70
 # All patch borders use the SAME 80x70 segment grid in both distance tiers. No crack/skirt to hide a failure on a mixed-LOD boundary.
 xs=np.linspace(x0,x1,gx+1);ys=np.linspace(y0,y1,gy+1);X,Y=np.meshgrid(xs,ys);cv=np.stack([X.ravel(),Y.ravel()],axis=1);Z=src(cv[:,0],cv[:,1]);idx=np.arange(len(cv)).reshape(Y.shape);stride=3 if l=='Near'else 1; perimeter=np.unique(np.r_[idx[0,::stride],idx[-1,::stride],idx[::stride,0],idx[::stride,-1]])
 seeds=np.unique(np.r_[perimeter,idx[8:-1:12,8:-1:12].ravel()]);budget=5350 if l=='Near'else 1050;interior=np.ones(Y.shape,dtype=bool);interior[[0,-1]]=False;interior[:,[0,-1]]=False;interior=interior.ravel()
 for _ in range(26):
  tr=Delaunay(cv[seeds]);sim=tr.find_simplex(cv);M=tr.transform[sim.clip(min=0)];bc=np.einsum('ijk,ik->ij',M[:,:2],cv-M[:,2]);bc=np.c_[bc,1-bc.sum(1)];proj=np.einsum('ij,ij->i',bc,Z[seeds[tr.simplices[sim.clip(min=0)]]]);resid=np.abs(proj-Z);resid[~interior]=0;resid[seeds]=0
  if len(seeds)>=budget or np.max(resid)<(.20 if l=='Near'else .72):break
  order=np.flatnonzero(resid>(.16 if l=='Near'else .60));order=order[np.argsort(-resid[order])];_,first=np.unique(sim[order],return_index=True);eligible=order[first]; eligible=eligible[np.argsort(-resid[eligible])][:budget-len(seeds)]
  if not len(eligible):break
  seeds=np.unique(np.r_[seeds,eligible])
 C=cv[seeds];h=Z[seeds];F=tr.simplices.copy();V=np.c_[C[:,0],C[:,1]+YS,Z0+h];N=np.stack([-(src(C[:,0]+.65,C[:,1])-src(C[:,0]-.65,C[:,1]))/1.3,-(src(C[:,0],C[:,1]+.65)-src(C[:,0],C[:,1]-.65))/1.3,np.ones_like(h)],axis=1);N/=np.linalg.norm(N,axis=1,keepdims=True)
 uv=C/np.array([W,H]);f=P/(name(ix,iy,l)+'.obj');tri=V[F];area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2;assert min(area)>1e-8
 with f.open('w')as out:
  out.write('# Native +Z-facing upper render. Full metric coordinates; shared UV and exact derivative border normals.\no '+f.stem+'\ns 1\n');np.savetxt(out,V*.001,'v %.8f %.8f %.8f');np.savetxt(out,uv,'vt %.8f %.8f');np.savetxt(out,N,'vn %.8f %.8f %.8f');np.savetxt(out,np.repeat(F+1,3,axis=1),'f %d/%d/%d %d/%d/%d %d/%d/%d')
 # Sample an independent off-grid low-discrepancy sequence, not the donor vertices used to fit the triangulation.
 control=qmc.Halton(d=2,scramble=False).random(611)[1:];control=control*np.array([cellW,cellH])+np.array([x0,y0]);cs=tr.find_simplex(control);M=tr.transform[cs];cc=np.einsum('ijk,ik->ij',M[:,:2],control-M[:,2]);cc=np.c_[cc,1-cc.sum(1)];pred=np.einsum('ij,ij->i',cc,h[tr.simplices[cs]]);true=src(control[:,0],control[:,1]);err=abs(pred-true)
 edge_data={}
 for side,axis,cc in [('west',0,x0),('east',0,x1),('low',1,y0),('high',1,y1)]:
  match=np.isclose(C[:,axis],cc,atol=1e-7,rtol=0.);bb=V[match];nn=N[match];k=np.argsort(bb[:,1-axis]);edge_data[side]=np.round(np.column_stack((bb[k],nn[k])),6)
 edgefds[ix,iy,l]=edge_data;records.append({'x':ix,'y':iy,'tier':l,'mesh':f.name,'triangles':len(F),'vertices':len(V),'independent_checks':len(err),'off_grid_rms_mm':float(np.sqrt(np.mean(err**2))),'off_grid_p95_mm':float(np.percentile(err,95)),'off_grid_max_mm':float(max(err)),'signed_height_span_mm':float(np.ptp(h)),'min_face_area_mm2':float(min(area)),'sha256':sh(f)})
for iy in range(3):
 for ix in range(3):
  for l in ['Near','Far']:bake(ix,iy,l)
tests=[]
for iy in range(3):
 for ix in range(3):
  for l1 in ['Near','Far']:
   for l2 in ['Near','Far']:
    for dx,dy,s1,s2 in [(1,0,'east','west'),(0,1,'high','low')]:
     if ix+dx>=3 or iy+dy>=3:continue
     a=edgefds[ix,iy,l1][s1];b=edgefds[ix+dx,iy+dy,l2][s2];dif=float(np.max(np.abs(a-b)));assert dif<=1e-6
     tests.append({'interface':[ix,iy,s1,l1,l2],'stations':len(a),'max_abs_position_or_slope_delta_mm_or_unit':dif,'wrong_0_40mm_lip_rejected':bool(np.max(np.abs(a[:,2]+.4-b[:,2]))>.39)})
# A single perimeter and rear plane closes the 9 faced span, so adjacent drawing chunks have no internal coplanar hidden sides. Front and back never reverse; exact lower front is 5.2mm proud at measured cap end.
per=[]
for ix in range(3):per.extend(edgefds[ix,0,'Far']['low'][:-1,:3].tolist())
for iy in range(3):per.extend(edgefds[2,iy,'Far']['east'][:-1,:3].tolist())
for ix in [2,1,0]:per.extend(edgefds[ix,2,'Far']['high'][:0:-1,:3].tolist())
for iy in [2,1,0]:per.extend(edgefds[0,iy,'Far']['west'][:0:-1,:3].tolist())
T=np.array(per);n=len(T);B=T.copy();B[:,2]=Z0-.20 # rear face intentionally seated 0.20mm inside original wall; invisible, suppresses z fighting.
V=np.vstack([T,B,[[W/2,YS+H/2,Z0-.2]]]);F=[]
for i in range(n):
 j=(i+1)%n; F.extend([[i,i+n,j+n],[i,j+n,j],[2*n,j+n,i+n]])
with (P/'SM_Heathwyn_BrokenOutPerimeter.obj').open('w')as f:
 f.write('# One physical outer return and bedded back, all 9 upper faces remain joined.\no PlasterPerimeter\n');np.savetxt(f,V*.001,'v %.8f %.8f %.8f');A=V[np.array(F)];norm=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-12);uvs=[]
 for face,no in zip(A,norm):
  if abs(no[2])>.9:q=np.c_[face[:,0]/W,(face[:,1]-YS)/H]
  elif abs(no[1])>.9:q=np.c_[face[:,0]/W,.5+(face[:,2]-Z0)/H]
  else:q=np.c_[.5+(face[:,2]-Z0)/W,(face[:,1]-YS)/H]
  uvs+=q.tolist()
 uvs=np.asarray(uvs);uvflat=uvs.reshape(-1,3,2);da=uvflat[:,1]-uvflat[:,0];db=uvflat[:,2]-uvflat[:,0];assert np.all(abs(da[:,0]*db[:,1]-da[:,1]*db[:,0])>1.e-12)
 np.savetxt(f,uvs,'vt %.9f %.9f');np.savetxt(f,norm,'vn %.8f %.8f %.8f')
 for i,faces in enumerate(F):f.write('f '+' '.join(str(k+1)+'/'+str(i*3+j+1)+'/'+str(i+1)for j,k in enumerate(faces))+'\n')
mat='''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]
[ext_resource type="Texture2D" path="TEX_Heathwyn_Clay.jpg" id="a"]
[ext_resource type="Texture2D" path="TEX_Heathwyn_MicroNormalGL.png" id="n"]
[ext_resource type="Texture2D" path="TEX_Heathwyn_ORM.png" id="o"]
[resource]
resource_name = "Heathwyn | hand-combed earth finish"
albedo_texture = ExtResource("a")
metallic = 0.0
metallic_specular = 0.25
normal_enabled = true
normal_texture = ExtResource("n")
roughness_texture = ExtResource("o")
roughness_texture_channel = 1
ao_enabled = true
ao_texture = ExtResource("o")
ao_texture_channel = 0
texture_repeat = false
texture_filter = 5
'''
(P/'MAT_Heathwyn_CombedClay.tres').write_text(mat)
# Meshes are authored in parent local space; Godot visibility ranges use geometric AABB centres, not a shared zero pivot.
lines=['[gd_scene format=3]','[ext_resource type="Material" path="MAT_Heathwyn_CombedClay.tres" id="m"]','[ext_resource type="Mesh" path="SM_Heathwyn_BrokenOutPerimeter.obj" id="p"]']+[f'[ext_resource type="Mesh" path="{d["mesh"]}" id="s{i}"]'for i,d in enumerate(records)]+['[node name="HeathwynBoundedUpperFinish" type="Node3D"]','metadata/asset_id = "K-PLASTER-005"','metadata/revision = "Heathwyn R2 explicitly new recovery, photometric matched physical combs"','[node name="BeddedReturns" type="MeshInstance3D" parent="."]','mesh = ExtResource("p")','material_override = ExtResource("m")']
for i,q in enumerate(records):
 lines.extend([f'[node name="Panel{q["x"]}{q["y"]}{q["tier"]}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("s{i}")','material_override = ExtResource("m")'])
 if q['tier']=='Near':lines.append('visibility_range_end = 2.8')
 else:lines+=['visibility_range_begin = 2.8','visibility_range_end = 34.0']
(P/'PF_Heathwyn_UpperFinish.tscn').write_text('\n'.join(lines)+'\n')
data={'asset':'K-PLASTER-005 Heathwyn R2 new recovery; NOT historical R1.','source_file':str(D.name),'source_model':'CC0 source metric dimensions 2.0m square; source normal/height gradient-derived displacement scale, not a claim of surveyed wall thickness.','fitted_span_mm':[2000,1749],'actual_native_host_mount_mm':[0,1251,134],'contains_new_gameplay_collision':False,'skin_thickness_mm_minmax':[float(metric.min()),float(metric.max())],'calibrated_displacement_scale_mm_per_normalized_source':SLOPE_SCALE,'height_to_normal_calibration':cross,'metric_crop_source_px':box,'runtime_pbr_res':dims,'sources':{n:v['sha256'] for n,v in catalog.items()},'native_handoff':'Keep original A-INT-007 unchanged. Fitted optional upper skin only; no new inventory claim.','patches':records,'individual_seam_tests':tests,'all_lod_pairs':len(tests),'seam_station_comparisons':sum(q['stations']for q in tests),'total_near_triangles':sum(q['triangles']for q in records if q['tier']=='Near')+len(F),'total_far_triangles':sum(q['triangles']for q in records if q['tier']=='Far')+len(F),'max_visible_draw_surfaces_before_occlusion':10,'performance':'Geometry inventory, not target hardware frame time.'}
(E/'calibrated-native-geometry.json').write_text(json.dumps(data,indent=2)+'\n');print(data['total_near_triangles'],data['total_far_triangles'],len(tests),data['seam_station_comparisons'],data['skin_thickness_mm_minmax'],flush=True)
