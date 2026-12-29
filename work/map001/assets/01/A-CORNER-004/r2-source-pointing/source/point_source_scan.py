"""Shared Cresset original proven source contour method adapted; original source SHA 4f56b917ed8e3acfb0617de5130cf9f2834cb55eb35b23f4b02c6a26cf7cf1c1. Source-conforming mortar bed topology, not regenerated bricks or painted AO.
Usage: python point_existing_scan.py <K-BRICK-001 production/textures> <output directory>
Original image positions, colour/normal maps, physical scale, object bounds, and collision are unchanged.
"""
import numpy as np, contourpy, json,hashlib,sys
from pathlib import Path
from scipy.ndimage import gaussian_filter,label,distance_transform_edt,map_coordinates
from scipy.spatial import Delaunay
from PIL import Image
M,O=map(Path,sys.argv[1:]);O.mkdir(parents=True,exist_ok=True)
def load(tag,pin):
 p=M/('TEX_URB_Brick_Aged_001_'+tag+'.png');assert hashlib.sha256(p.read_bytes()).hexdigest()==pin
 return np.asarray(Image.open(p))
rgb=load('BaseColor','a2b7b831f3e64e2882d315e6ea490027a1bee185aae60536ff59826a3d196836').astype('f4')
h=load('HeightSource16','beaa3e41feeaafbf7e0b9fc757a0ad56f0ff550c9beddab3448f5f4ce12779cf').astype('f4')/65535
# Pale pointing vs fired red clay: select only connected color regions incident on a whole photographed mortar bed.
# Isolated salt flecks, brick-face scuffs and pale printing never become stand-alone "mortar dents".
neutral=gaussian_filter(rgb[:,:,0]-rgb[:,:,1],1.0,mode='wrap')<23.5
labs,n=label(neutral);full_bed=neutral.mean(axis=1)>.82
select=np.unique(labs[full_bed]);select=select[select>0];mask=np.isin(labs,select);assert .15<mask.mean()<.48
# Euclidean distance in original pixels. Pad cyclically so material seams don't introduce false cut boundaries.
padded=np.pad(mask,32,mode='wrap')
dist=(distance_transform_edt(padded)-distance_transform_edt(~padded))[32:-32,32:-32].astype('f4')
dist=gaussian_filter(dist,.55,mode='wrap'); assert dist.shape==h.shape
x0,x1,y0,y1=0.045,0.3792640687119285,0.495,2.435
def info(P):
 x,y=P.T;uv=np.column_stack((x/2.4+0.137,y/1.2+0.413));px=np.vstack((((1-uv[:,1])*1024-.5)%1024,(uv[:,0]*2048-.5)%2048))
 hh=map_coordinates(h,px,order=1,mode='grid-wrap').astype('f8');sd=map_coordinates(dist,px,order=1,mode='grid-wrap').astype('f8')
 t=np.clip((sd+3.6)/8.4,0.,1.); seat=t*t*(3-2*t)*.0028 # added authored repointing seat, explicit, not supplier metrology
 return -0.069+.060*(hh-.75)-seat,uv,sd,-0.069+.060*(hh-.75)
xs=np.linspace(x0,x1,665);ys=np.linspace(y0,y1,673);xx,yy=np.meshgrid(xs,ys);sample=np.column_stack((xx.ravel(),yy.ravel()));dd=info(sample)[2].reshape(xx.shape);cg=contourpy.contour_generator(x=xs,y=ys,z=dd,line_type='Separate')
GX,GY=np.meshgrid(np.linspace(x0,x1,293),np.linspace(y0,y1,299));fixed=np.column_stack((GX.ravel(),GY.ravel()));target,_,fixed_sdf,unseated=info(fixed)
def interp(D,vv,probe):
 k=D.find_simplex(probe,tol=2e-10);assert np.min(k)>=0
 tx=D.transform[k];bb=np.einsum('ijk,ik->ij',tx[:,:2],probe-tx[:,2]);w=np.column_stack((bb,1-bb.sum(axis=1)));return (w*vv[D.simplices[k]]).sum(1)
def mesh(tier):
 step=.021 if tier=='Near' else .055;tols=(-4.0,.3,4.8) if tier=='Near' else (-3.5,4.5);start=.065 if tier=='Near' else .113
 xg,yg=np.meshgrid(np.linspace(x0,x1,max(3,round((x1-x0)/start))),np.linspace(y0,y1,max(3,round((y1-y0)/start))))
 pp=[np.column_stack((xg.ravel(),yg.ravel()))];counts=[]
 for gate in tols:
  n=0
  for curve in cg.lines(gate):
   if len(curve)<3:continue
   ds=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(curve,axis=0),axis=1))];ll=ds[-1]
   if ll<step*2.7:continue
   tt=np.linspace(0,ll,max(3,round(ll/step))+1);g=np.column_stack((np.interp(tt,ds,curve[:,0]),np.interp(tt,ds,curve[:,1])));pp.append(g);n+=len(g)
  counts.append(n)
 pts=np.unique(np.round(np.concatenate(pp),7),axis=0)
 # Put persistent analysis vertices inside each brick too, targeting actual scan deviations from the registered relief.
 ids=np.arange(len(fixed));D=Delaunay(pts);dep=info(pts)[0];pred=interp(D,dep,fixed);err=np.abs(target-pred)
 cell=D.find_simplex(fixed);order=np.argsort(-err,kind='stable');hit=np.unique(cell[order],return_index=True)[1];tops=order[np.sort(hit)];tops=tops[err[tops]>(.00125 if tier=='Near' else .0029)][: (4500 if tier=='Near' else 800)]
 pts=np.unique(np.round(np.vstack([pts,fixed[tops]]),7),axis=0);D=Delaunay(pts);dep,uv,sdf,_=info(pts);ff=D.simplices.copy();area2=(pts[ff[:,1],0]-pts[ff[:,0],0])*(pts[ff[:,2],1]-pts[ff[:,0],1])-(pts[ff[:,2],0]-pts[ff[:,0],0])*(pts[ff[:,1],1]-pts[ff[:,0],1]);assert area2.min()>1e-13
 pred=interp(D,dep,fixed);er=np.abs(pred-target);er0=np.abs(pred-unseated);mid=np.abs(fixed_sdf)<7
 # Rim orientation from the source triangles, preserve every collinear border and all index pairs.
 ed={};faces=[tuple(v) for v in ff];vs=[(x,y,z) for (x,y),z in zip(pts,dep)];uvs=[tuple(q) for q in uv]
 for a,b,c in faces:
  for i,j in ((a,b),(b,c),(c,a)):
   key=(min(i,j),max(i,j))
   if key in ed:del ed[key]
   else:ed[key]=(i,j)
 outer={i:j for i,j in ed.values()};i=next(iter(outer));loop=[i]
 while outer[loop[-1]]!=i:loop.append(outer[loop[-1]])
 assert len(loop)==len(outer);back={}
 for i in loop:back[i]=len(vs);vs.append((pts[i,0],pts[i,1],-0.107))
 cen=len(vs);vs.append(((x0+x1)/2,(y0+y1)/2,-0.107))
 extras=[];faceuv=[tuple(f) for f in faces]
 for a,b in zip(loop,loop[1:]+loop[:1]):
  for f in [(b,a,back[a]),(b,back[a],back[b]),(back[b],back[a],cen)]:
   v=np.array([vs[i] for i in f]);norm=np.cross(v[1]-v[0],v[2]-v[0]);assert np.linalg.norm(norm)>1e-13
   k=np.argmax(abs(norm));u=v[:,0] if k!=0 else -v[:,2];w=v[:,1] if k!=1 else -v[:,2];ids=[]
   for U,V in zip(u,w):ids.append(len(uvs));uvs.append((U/2.4,V/1.2))
   extras.append(f);faceuv.append(tuple(ids))
 fn='SM_URB_AmberleyInsetBrick'+tier+'_004.obj';p=O/fn
 with p.open('w') as f:
  f.write('# A-CORNER-004 R2, closed actual source-pointed brick receiver in original coordinate and UV frame; no image-only relief.\n')
  for vx,vy,vz in vs:f.write('v %.8f %.8f %.8f\n'%(0.7+vx*0.7071067811865476+vz*0.7071067811865476,vy,0.0+vx*-0.7071067811865476+vz*0.7071067811865476))
  for q in uvs:f.write('vt %.8f %.8f\n'%q)
  f.write('s 1\n')
  for j,(v,t) in enumerate(zip(faces+extras,faceuv)):
   if j==len(faces):f.write('s off\n')
   f.write('f '+' '.join(f'{int(a)+1}/{int(b)+1}'for a,b in zip(v,t))+'\n')
 return {'file':fn,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'vertices':len(vs),'triangles':len(faces)+len(extras),'front_faces':len(faces),'scan_front_points':len(pts),'minimum_m':np.min(vs,0).round(5).tolist(),'maximum_m':np.max(vs,0).round(5).tolist(),'source_mortar_gate_sdf_px':tols,'candidate_contour_stations':counts,'unchanged_independent_raster_stations':len(fixed),'actual_joint_station_subset':int(mid.sum()),'mean_fidelity_to_authored_physical_surface_mm':round(er.mean()*1000,4),'p95_fidelity_to_authored_physical_surface_mm':round(float(np.percentile(er,95))*1000,4),'mean_error_along_photographed_pointing_mm':round(er[mid].mean()*1000,4),'p95_error_along_photographed_pointing_mm':round(float(np.percentile(er[mid],95))*1000,4),'mean_difference_from_unmodified_vendor_height_mm':round(er0.mean()*1000,4),'source_height_gain_m':.060,'intentional_extra_shallow_mortar_seat_m':.0028,'max_permission':'Original collision, trim and material unchanged; actual physical contour topology only.'}
r={tier:mesh(tier) for tier in ['Near','Far']};report={'asset':'A-CORNER-004 R2 source-aligned pointing','mortar_area_fraction':float(mask.mean()),'donor_native_aspect':list(h.shape[::-1]),'mortar_band_rows_covered':int(full_bed.sum()),'material_textures_unchanged':True,'roles':r};(O/'source-pointing.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:[v['triangles'],v['mean_error_along_photographed_pointing_mm']]for k,v in r.items()}))
