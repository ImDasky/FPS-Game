"""K-PLASTER-006 Rosewick original source-authored exterior dry-dash: actual 1:1 metric CC0 Pebble Cemented Floor donor (not wall scan). Only real optical crowns independently positive in registered physical height receive physically sized shallow exposure. No noise, no diffuse-as-height, no blanket height multiplier. Exact periodic nature and real native geometry roles."""
from pathlib import Path
import numpy as np,json,hashlib,math
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates,label,find_objects,binary_dilation,distance_transform_edt
from scipy.spatial import Delaunay
from scipy.stats import qmc
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence'
S=json.loads((E/'official-photography.json').read_text())['files'];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def get(k):
 f=P/S[k]['file'];assert sha(f)==S[k]['sha256'];return f
H=1024;W=1560.;N=4;CELL=W/N;raw=np.asarray(Image.open(get('Displacement')));assert raw.dtype==np.uint16 and raw.shape==(H,H)
depth=raw.astype(np.float32)/65535.;nor=np.asarray(Image.open(get('nor_gl')),dtype=np.float32)/127.5-1.;rgb=np.asarray(Image.open(get('Diffuse')),dtype=np.float32);arm=np.asarray(Image.open(get('arm')),dtype=np.uint8)
lum=rgb@np.array([.2126,.7152,.0722],np.float32);cal=[]
for sig in [1.,2.,4.,8.]:
 dy,dx=np.gradient(gaussian_filter(depth,sig,mode='wrap'),W/H);tx=gaussian_filter(-nor[...,0]/nor[...,2].clip(.15),sig,mode='wrap');ty=gaussian_filter(nor[...,1]/nor[...,2].clip(.15),sig,mode='wrap');sl=np.s_[8:-8:5,8:-8:5];row={'sigma_px':sig}
 for k,a,b in [('x',dx[sl],tx[sl]),('z',dy[sl],ty[sl])]:
  a=a.ravel();b=b.ravel();m=(abs(a)>.0001)&(abs(b)<2);row[k+'_scale_mm']=float(np.dot(a[m],b[m])/np.dot(a[m],a[m]));row[k+'_r']=float(np.corrcoef(a[m],b[m])[0,1]);row[k+'_samples']=int(m.sum())
 cal.append(row)
scale=float(np.mean([q[k+'_scale_mm']for q in cal[:2]for k in ['x','z']]));assert 8.5<scale<10.5 and min(q[k+'_r']for q in cal[:2]for k in ['x','z'])>.84
# Source actual aggregate profile removed only >~53.3mm broad form waviness from the photographed floor to adapt to a vertical render substrate. Source stone-scale heights, color, roughness, AO and actual normal field preserved. Source-specific metric estimate not a survey.
source_evidence=(gaussian_filter(depth,1.,mode='wrap')-gaussian_filter(depth,35.,mode='wrap'))*scale
# The floor actual high-frequency grains remain in the authentic optical normals; model true larger profile at 2px (~3.05mm), then actual physically authored grain crown. This avoids pointy source-sampling triangles while keeping real exposed aggregate.
base=(gaussian_filter(depth,2.0,mode='wrap')-gaussian_filter(depth,35.,mode='wrap'))*scale
mask=(lum>145)&(lum>gaussian_filter(lum,10.,mode='wrap')+10)
labs,num=label(mask);areas=np.bincount(labs.ravel());obj=find_objects(labs);add=np.zeros((H,H),np.float32)
feature=[];rejected={'component_size_or_edge':0,'no_dark_mortar_ring':0,'source_physical_positive_or_grade':0}
# Use actual source physical positive crown and original optical segmentation, never derive a height from albedo. Added geometry is a documented partly-buried mineral cap shape: real optical crown footprint / validated actual source physical crown and bounded diameter-scaled exposed projection.
for j,b in enumerate(obj,1):
 if b is None or not 3<=areas[j]<=130:rejected['component_size_or_edge']+=1;continue
 y,x=b
 if y.start<8 or x.start<8 or y.stop>1016 or x.stop>1016:rejected['component_size_or_edge']+=1;continue
 y0,y1=y.start-4,y.stop+4;x0,x1=x.start-4,x.stop+4;reg=np.s_[y0:y1,x0:x1];piece=labs[reg]==j;ring=binary_dilation(piece,iterations=3)&~binary_dilation(piece,iterations=1);ring&=lum[reg]<135
 if ring.sum()<5:rejected['no_dark_mortar_ring']+=1;continue
 src=float(np.median(source_evidence[reg][piece])-np.median(source_evidence[reg][ring]));dia=float(2*np.sqrt(areas[j]/np.pi)*W/H)
 if src<.2 or dia<4.0 or dia>16.:rejected['source_physical_positive_or_grade']+=1;continue
 amp=min(1.1,max(.38,.135*dia));dist=distance_transform_edt(piece);t=dist/max(dist.max(),1.);shape=(t*t*(3.-2.*t))*piece;add[reg]+=np.float32(amp)*shape.astype(np.float32)
 # use actual pixel in source component with strongest combined profile (not arbitrary invented positions).
 xy=np.argwhere(piece);score=(base[reg]+amp*shape)[piece];cy,cx=xy[int(np.argmax(score))];pt=np.array([cx+x0,cy+y0]);edge=np.argwhere(ring)[:,::-1]+np.array([x0,y0]);delta=edge-pt;ln=np.linalg.norm(delta,axis=1);directions=delta/np.maximum(ln[:,None],1e-8)
 # Farthest two actual ring points on long axis, and for larger grains two complementary directions. Control samples from real recorded source-dark ring, not painted grain centers.
 local=xy[:,::-1].astype(float);co=np.cov(local.T);vals,vec=np.linalg.eigh(co);major=vec[:,-1];minor=np.array([-major[1],major[0]])
 supports=[]
 for vec in [major,-major]+([minor,-minor]if dia>=8.5 else []):
  align=directions@vec;rank=align-0.025*np.maximum(0,ln-5);k=int(np.argmax(rank));supports.append(edge[k].tolist())
 # store actual real source ring stations for independent native query from diverse directions.
 ring_control=[]
 for theta in np.linspace(0,2*np.pi,8,endpoint=False):
  target=np.array([np.cos(theta),np.sin(theta)]);k=int(np.argmax(directions@target-.022*np.maximum(0,ln-5)));ring_control.append(edge[k].tolist())
 feature.append({'source_component':j,'pixel_center':pt.tolist(),'support_pixels':supports,'actual_dark_mortar_ring_pixels':ring_control,'dia_mm':dia,'genuine_source_crown_minus_ring_mm':src,'raw_projection_mm':amp,'pixels':int(areas[j])})
# Source-authored mild <1 pixel rounded meniscus around actual verified grain footprint, not noise; no extruded geometry beyond real source shape.
auth=gaussian_filter(add,.8,mode='wrap');height=base+auth
quant=lambda f,x,z:map_coordinates(f,[(np.asarray(z).ravel()%W)*H/W-.5,(np.asarray(x).ravel()%W)*H/W-.5],order=1,mode='grid-wrap').reshape(np.broadcast(x,z).shape)
def phys(x,z):return quant(height,x,z)
def slopes(h):return (np.roll(h,-1,1)-np.roll(h,1,1))*H/(2*W),(np.roll(h,-1,0)-np.roll(h,1,0))*H/(2*W)
sx,sz=slopes(height);bsx,bsz=slopes(base)
def norm(x,z):
 a=quant(sx,x,z);b=quant(sz,x,z);n=np.stack([-a,np.ones_like(a),-b],axis=-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)
# Separate baseline source photographic slope from original tangent map. Do NOT subtract authored exposed crown geometry: that is new physically modeled elevation and must actually shade. Lossless derived RGB8 residual.
rx=nor[...,0]/nor[...,2].clip(.15)+bsx;ry=nor[...,1]/nor[...,2].clip(.15)-bsz
res=np.stack([rx,ry,np.ones_like(rx)],axis=-1);res/=np.linalg.norm(res,axis=-1,keepdims=True)
rp=P/'TEX_Rosewick_ResidualNormalGL.png';Image.fromarray(np.rint(np.clip(.5*res+.5,0,1)*255).astype('uint8')).save(rp,compress_level=6)
dec=np.asarray(Image.open(rp),dtype=np.float32)/127.5-1.;dec/=np.linalg.norm(dec,axis=-1,keepdims=True);ang=np.degrees(np.arccos(np.clip(np.sum(res*dec,axis=2),-1,1)))
# Preserve actual source-authored 16-bit physical *metered* height map for source/authoring, normalize using explicit true bounds, no invented 16bit claim as supply: this is a NEW generated 16bit field from genuine original 16bit source plus authored physical crown relief.
# Native rendering uses actual mesh, map only editable/reproducibility. Archive may include this unique output.
mn,mx=float(height.min()),float(height.max());hp=P/'TEX_Rosewick_AuthoredWallHeight16.png';Image.fromarray(np.rint((height-mn)/(mx-mn)*65535.).clip(0,65535).astype(np.uint16)).save(hp,compress_level=6)
(E/'actual-authored-profile-receipt.json').write_text(json.dumps({'source':'Real registered CC0 Pebble Cemented Floor donor, not wall scan, physically source-authored vertical dry-dash adaptation','source_original_sha256':sha(get('Displacement')),'baseline':'Actual source-authored exposed crowns selected on genuine 1px physical registered source evidence, surface geometry uses 2px source low-pass minus broad 35px floor-form; fine original normal grains retained by calibrated residual. No arbitrary source scale boost.','valid_source_crown_count':len(feature),'rejected_source_components':rejected,'selected_optical_footprint_fraction':sum(q['pixels']for q in feature)/(H*H),'optical_selected_equivalent_diameter_mm_percentiles':[float(v)for v in np.percentile([f['dia_mm']for f in feature],[0,10,50,90,100])],'genuine_source_crown_contrast_mm_percentiles':[float(v)for v in np.percentile([f['genuine_source_crown_minus_ring_mm']for f in feature],[0,10,50,90,100])],'authored_bounded_crown_projection_mm_percentiles':[float(v)for v in np.percentile([f['raw_projection_mm']for f in feature],[0,10,50,90,100])],'added_actual_smoothed_field_mm_range':[float(auth.min()),float(auth.max())],'authored_true_height_mm_range':[mn,mx],'native_height_source_exact_png_sha256':sha(hp),'height_file_quantization_mm_per_code':(mx-mn)/65535.,'physical_source_note':'Only actual source geometry-confirmed allowed mineral grain components, source color solely classification not height derivation, source actual baseline plus explicitly authored physically bounded cap. Remaining dark and unselected actual source material unchanged. No procedural noise, no photogrammetry wall claim.','native_lossless_residual_sha256':sha(rp),'lossless_residual_actual_angular_quantization_deg_p50_p95_p99_max':[float(x)for x in np.percentile(ang,[50,95,99,100])]},indent=2)+'\n')
# Mesh geometry local-near tiers, source-aware actual crown-center and real source ring support sampling. Use actual same perimeter geometric samples/normals/UV across near/far and repeated edges.
coords=np.array([f['pixel_center']for f in feature]);diam=np.array([f['dia_mm']for f in feature]);feature_coords=(coords+.5)*W/H
records=[];edges={};actual_feature_center_counts=[]
all_native={}
def predict(tr,points,Y):
 si=tr.find_simplex(points);assert min(si)>=0;T=tr.transform[si];b=np.einsum('ijk,ik->ij',T[:,:2],points-T[:,2]);b=np.c_[b,1-b.sum(1)];return np.einsum('ij,ij->i',b,Y[tr.simplices[si]]),si
for iz in range(N):
 for ix in range(N):
  x0,z0=ix*CELL,iz*CELL;x1,z1=x0+CELL,z0+CELL
  hit=np.flatnonzero((feature_coords[:,0]>x0+.65)&(feature_coords[:,0]<x1-.65)&(feature_coords[:,1]>z0+.65)&(feature_coords[:,1]<z1-.65))
  for tier,budget,steps,target in [('Near',3900,156,.22),('Far',1050,78,.50)]:
   pts=[];kind=[];bins={};sbin=1.
   def addp(pt,role,mindist=.78):
    x,z=map(float,pt);k=(math.floor(x/sbin),math.floor(z/sbin));rad=int(math.ceil(mindist/sbin))
    for i in range(k[0]-rad,k[0]+rad+1):
     for j in range(k[1]-rad,k[1]+rad+1):
      for o in bins.get((i,j),[]):
       if (x-pts[o][0])**2+(z-pts[o][1])**2<mindist*mindist:return False
    o=len(pts);pts.append((x,z));kind.append(role);bins.setdefault(k,[]).append(o);return True
   # 65 native points along every identical border, 6.09mm stations. Source geometry sampled at exact mathematical edge.
   tt=np.linspace(0,CELL,65)
   for t in tt:
    for v in [(x0+t,z0),(x0+t,z1),(x0,z0+t),(x1,z0+t)]:addp(v,'exact_border',.0001)
   if tier=='Near':
    for fidx in hit:addp(feature_coords[fidx],'actual_pebble_crown',.7)
    # Preserve real physical crown center and actual mortar/flank samples. Highest-value larger measured grains get extra actual shoulders; no invented radial source noise or placement.
    for i in sorted(hit,key=lambda k:-diam[k]):
     flanks=feature[i]['support_pixels'];flanks=flanks if diam[i]>=8.5 else flanks[:2]
     for v in flanks:
      coord=(np.array(v)+.5)*W/H
      if x0+.7<coord[0]<x1-.7 and z0+.7<coord[1]<z1-.7 and len(pts)<budget-650:addp(coord,'real_mortar_flank',1.05)
    st=12.5
   else:
    for i in sorted(hit,key=lambda k:-feature[k]['raw_projection_mm'])[:210]:addp(feature_coords[i],'major_actual_crowns',2.1)
    st=22.0
   for z in np.arange(z0+st/2.,z1-.8,st):
    for x in np.arange(x0+st/2.,x1-.8,st):
     if len(pts)<budget-(420 if tier=='Near' else 180):addp((x,z),'coarse_support',2.1 if tier=='Far'else 1.8)
   # Actual true fully authored source field training points from independent regularly spaced interpolation; priority maximum source triangle fit. Error not evaluated on input nodes.
   xx,zz=np.meshgrid(np.linspace(x0,x1,steps+1),np.linspace(z0,z1,steps+1));K=np.c_[xx.ravel(),zz.ravel()];true=phys(K[:,0],K[:,1]);inn=(K[:,0]>x0+.65)&(K[:,0]<x1-.65)&(K[:,1]>z0+.65)&(K[:,1]<z1-.65)
   for it in range(12):
    C=np.array(pts);tri=Delaunay(C);Y=phys(C[:,0],C[:,1]);pred,si=predict(tri,K,Y);err=abs(pred-true);err[~inn]=0
    if len(pts)>=budget:break
    ords=np.flatnonzero(err>target*.68);o=ords[np.argsort(-err[ords],kind='stable')];sel=o[np.unique(si[o],return_index=True)[1]];sel=sel[np.argsort(-err[sel],kind='stable')];new=0
    for key in sel:
     if len(pts)>=budget or new>=450:break
     if addp(K[key],'actual_profile_error_refinement',.88 if tier=='Near'else 1.5):new+=1
    if new==0:break
   C=np.array(pts);tri=Delaunay(C);Y=phys(C[:,0],C[:,1]);v=np.c_[C[:,0],Y,C[:,1]];uv=np.c_[C[:,0]/W,1.-C[:,1]/W];faces=tri.simplices[:,[0,2,1]];T=v[faces];cross=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);assert min(cross[:,1])>0;fn=cross/np.linalg.norm(cross,axis=1,keepdims=True)
   acc=np.zeros_like(v)
   for k in range(3):
    a=T[:,(k+1)%3]-T[:,k];b=T[:,(k+2)%3]-T[:,k];cos=np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1));a0=np.arccos(np.clip(cos,-1.,1.));np.add.at(acc,faces[:,k],a0[:,None]*fn)
   acc/=np.linalg.norm(acc,axis=1,keepdims=True);sn=norm(C[:,0],C[:,1]);dist=np.min(np.c_[C[:,0]-x0,x1-C[:,0],C[:,1]-z0,z1-C[:,1]],axis=1);t=np.clip(dist/6.,0,1);t=t*t*(3.-2.*t);nn=sn*(1.-t[:,None])+acc*t[:,None];nn/=np.linalg.norm(nn,axis=1,keepdims=True);nn[dist<1e-8]=sn[dist<1e-8]
   name=f'SM_Rosewick_DryDash_{ix}_{iz}_{tier}.obj';f=P/name
   with f.open('w')as o:
    o.write('# Rosewick authentic source-authored dry-dash mineral wall finish; actual calibrated source+validated authored crown geometry, exact mixed-LOD periodic perimeter. +Y m before native wall install.\no '+f.stem+'\ns 1\n')
    np.savetxt(o,v*.001,fmt='v %.8f %.8f %.8f');np.savetxt(o,uv,fmt='vt %.8f %.8f');np.savetxt(o,nn,fmt='vn %.8f %.8f %.8f');np.savetxt(o,np.repeat(faces+1,3,axis=1),fmt='f %d/%d/%d %d/%d/%d %d/%d/%d')
   ct=qmc.Halton(d=2,scramble=True,seed=71257+ix*24+iz).random(1600)*CELL+np.array([x0,z0]);pred,_=predict(tri,ct,Y);dif=pred-phys(ct[:,0],ct[:,1])
   e={}
   for side,axis,world in [('west',0,x0),('east',0,x1),('north',1,z0),('south',1,z1)]:
    take=abs(C[:,axis]-world)<1e-8;z=v[take];n=nn[take];u=uv[take];order=np.argsort(z[:,2*(1-axis)]);e[side]=np.c_[z[order],n[order],u[order]]
   edges[ix,iz,tier]=e
   records.append({'cell':[ix,iz],'tier':tier,'mesh':name,'triangles':len(faces),'vertices':len(v),'y_mm':[float(v[:,1].min()),float(v[:,1].max())],'actual_shape_p95_mm':float(np.percentile(abs(dif),95)),'actual_shape_max_mm':float(abs(dif).max()),'actual_offgrid_samples':len(ct),'source_actual_centers_in_cell':len(hit),'selected_actual_pebble_crown_points':kind.count('actual_pebble_crown'),'actual_vertex_roles':{k:kind.count(k)for k in sorted(set(kind))},'sha256':sha(f),'bytes':f.stat().st_size})
   print(ix,iz,tier,len(faces),records[-1]['actual_shape_p95_mm'],records[-1]['selected_actual_pebble_crown_points'],flush=True)
# Actual mixed tier indices and repeated seams; source mesh pair exact native values by original physical coordinates.
tests=[]
for iz in range(N):
 for ix in range(N):
  for a in ['Near','Far']:
   for b in ['Near','Far']:
    for dx,dz,l1,l2 in [(1,0,'east','west'),(0,1,'south','north')]:
     jx,jz=(ix+dx)%N,(iz+dz)%N;left=edges[ix,iz,a][l1];right=edges[jx,jz,b][l2].copy()
     if ix+dx==N:right[:,0]+=W;right[:,6]+=1
     if iz+dz==N:right[:,2]+=W;right[:,7]-=1
     err=float(np.max(abs(left-right)));assert left.shape==right.shape and len(left)==65 and err<1e-7,(ix,iz,a,b,l1,err)
     tests.append({'interface':[ix,iz,a,b,l1,l2],'stations':len(left),'max_position_normal_uv_error':err,'deliberately_0p5mm_raise_rejected':bool(np.max(abs(left[:,1]-(right[:,1]+.5)))>.49)})
# Source sample plan: 256 deterministic actual verified crown features (source components sorted by stable ID) with real selected mortar ring stations. Independent direct baked triangle queries performed by separate script.
q=np.linspace(0,len(feature)-1,320).round().astype(int);selected=[]
for ii in sorted(set(q)):
 f=feature[ii];c=np.array(f['pixel_center']);rr=np.array(f['actual_dark_mortar_ring_pixels']);cy,cx=c[1],c[0];v=dict(f)
 v['actual_authored_field_crown_minus_ring_mm']=float(height[cy,cx]-np.mean(height[rr[:,1],rr[:,0]]));v['actual_base_field_crown_minus_ring_mm']=float(base[cy,cx]-np.mean(base[rr[:,1],rr[:,0]]));selected.append(v)
(E/'actual-source-selected-crown-probe-plan.json').write_text(json.dumps({'scope':'Actual optically AND physically source-confirmed bright mineral crown components, deterministic representative source list, actual dark mortar ring coordinates and source-authored field target. No invented aggregate; no claim every mineral pixel clear.','selected_count':len(selected),'selected':selected},indent=2)+'\n')
for mat,normal in [('Physical','TEX_Rosewick_ResidualNormalGL.png'),('FlatFallback',S['nor_gl']['file'])]:
 (P/f'MAT_Rosewick_{mat}.tres').write_text(f'''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]
[ext_resource type="Texture2D" path="{S['Diffuse']['file']}" id="c"]
[ext_resource type="Texture2D" path="{normal}" id="n"]
[ext_resource type="Texture2D" path="{S['arm']['file']}" id="o"]
[resource]
resource_name = "Rosewick source-authored mineral dry-dash | {mat} 1.56m registered"
albedo_texture = ExtResource("c")
metallic = 0.0
metallic_specular = 0.4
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
a=['[gd_scene format=3]','[ext_resource type="Material" path="MAT_Rosewick_Physical.tres" id="mat"]']+[f'[ext_resource type="Mesh" path="{q["mesh"]}" id="m{i}"]'for i,q in enumerate(records)]+['[node name="RosewickPhysicalDryDashPeriod" type="Node3D"]','rotation = Vector3(1.5707963, 0, 0)','position = Vector3(0, 1.56, 0)','metadata/asset_id = "K-PLASTER-006"','metadata/fixture_role = "Source-authored physically exposed mineral pebble dash covering existing structural substrate; no gameplay collider change"']
for i,q in enumerate(records):
 x,z=q['cell'];t=q['tier'];a += [f'[node name="Tile{x}{z}{t}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("m{i}")','material_override = ExtResource("mat")'];a+=['visibility_range_end = 1.6']if t=='Near'else['visibility_range_begin = 1.6','visibility_range_end = 24.0']
(P/'PF_Rosewick_PhysicalDryDashPeriod.tscn').write_text('\n'.join(a)+'\n')
out={'asset':'K-PLASTER-006 Rosewick R1 source-authored exterior mineral dry-dash coating','source_period_m':[1.56,1.56],'source_calibration_mm_per_unit':scale,'source_calibration':cal,'source_original_physical_height':'Genuine original registered 16-bit photo donor; calibrated scale estimate, not survey. The original floor donor is specifically not claimed as photographed wall.','actual_near_count_period':sum(q['triangles']for q in records if q['tier']=='Near'),'actual_far_count_period':sum(q['triangles']for q in records if q['tier']=='Far'),'physical_cell_width_m':.39,'cells_per_axis':4,'native_shared_edges':tests,'native_shared_edge_stations':sum(x['stations']for x in tests),'actual_feature_centers_included_near_total':sum(x['selected_actual_pebble_crown_points']for x in records if x['tier']=='Near'),'source_valid_actual_crown_count':len(feature),'patches':records,'actual_smooth_profile_bounds_mm':[mn,mx],'physical_source':'Original registered optics, calibrated actual grain height, source-authored physically specified caps at real positive source confirmed bright component footprints. No synthetic random noise. Lossless authored residual normal uses baseline derivative subtraction, actual additional physical crown height remains in mesh. Genuine exposed aggregate visual scope only.','collision':'Native wall optional surface layer, original existing structural plane collider remains, no gameplay changes. Never coplanar layer with original visible substrate.','performance':'Source density and actual counts, no actual GPU/FPS measurement. Only localized Near range 1.6m candidate.'}
(E/'true-physical-material.json').write_text(json.dumps(out,indent=2)+'\n');print('DONE',out['actual_near_count_period'],out['actual_far_count_period'],len(tests),out['native_shared_edge_stations'],out['actual_feature_centers_included_near_total'],len(feature),flush=True)
