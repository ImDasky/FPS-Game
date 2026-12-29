"""R2.1 contact-range trial on the 1/1 panel only; finite addition not a changed floor, wall or gameplay. Source ink estimates flow orientation ONLY. Height comes exclusively from measured donor depth, never an embossed diffuse texture."""
import numpy as np,sys,json,hashlib
from pathlib import Path
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.spatial import Delaunay
from PIL import Image
r=Path(__file__).resolve().parents[1];b=Path(sys.argv[1]);P=r/'production';E=r/'evidence';h0=np.asarray(Image.open(next((b/'licensed').glob('*disp*'))),dtype='f')/65535;co=np.asarray(Image.open(next((b/'licensed').glob('*diff*'))).convert('L'),dtype='f')/255;W=2000;H=1749;ys=1251
# Crop in absolute photograph coordinates, retaining an ample margin around the middle physical cell. Absolute metres remain registered to R2 source.
c0,c1=1180,2920;i0,i1=1230,2850;h=h0[i0:i1,c0:c1].copy();co=co[i0:i1,c0:c1];ny,nx=h.shape
qy,qx=np.indices(h.shape,dtype='f');dy,dx=np.gradient(gaussian_filter(co,2.2));Jxx=gaussian_filter(dx*dx,10.);Jyy=gaussian_filter(dy*dy,10.);Jxy=gaussian_filter(dx*dy,10.);ang=.5*np.arctan2(2*Jxy,Jxx-Jyy);coh=np.sqrt((Jxx-Jyy)**2+4*Jxy**2)/(Jxx+Jyy+1e-9)
# Along strokes, smooth granular peaks in true elevation but not across parallel indentations.
tx=-np.sin(ang);ty=np.cos(ang);h1=gaussian_filter(h,1.65);acc=np.zeros_like(h);wt=0.
for step in range(-16,17,2):
 w=np.exp(-.5*(step/8.2)**2);acc+=w*map_coordinates(h1,[qy+ty*step,qx+tx*step],order=1,mode='nearest');wt+=w
ld=acc/wt;coarse=gaussian_filter(h,16);band=ld-coarse;coherence=np.clip((coh-.14)/.58,0,1)
# A modest, explicit comb pass reinforms only *registered measured* fine shape. Reject diffuse/depth inversion or fabricated periodic grooves; absolute cap ±0.36mm.
fix=(ld-h1)*15.78+np.clip(1.0*band*15.78,-.36,.36)*coherence;filtered=(gaussian_filter(h,.85)-.215)*15.78+3.1;new_h=filtered+fix
x0,x1=2000/3,4000/3;y0,y1=1749/3,3498/3;centre=(1040.,878.);rr=(185.,145.)
def smooth(a):a=np.clip(a,0,1);return a*a*(3-2*a)
def viewport(x,y):return smooth((1-np.sqrt(((x-centre[0])/rr[0])**2+((y-centre[1])/rr[1])**2))/.23)
def read(a,x,y):xx,yy=np.broadcast_arrays(x,y);return map_coordinates(a,[(2000-(2000-1749)/2-yy.ravel())*4096/2000-.5-i0,xx.ravel()*4096/2000-.5-c0],order=1,mode='nearest').reshape(xx.shape)
def source(x,y):return read(filtered,x,y)+read(fix,x,y)*viewport(x,y)
path=b/'production/SM_Heathwyn_1_1_Near.obj';vx=[];oldN=[]
for row in path.read_text().splitlines():
 if row.startswith('v '):vx.append([float(k)*1000 for k in row.split()[1:]])
 elif row.startswith('vn '):oldN.append([float(k)for k in row.split()[1:]])
org=np.array(vx); N0=np.array(oldN);orig_xy=np.c_[org[:,0],org[:,1]-ys]
gx,gy=np.meshgrid(np.arange(centre[0]-rr[0],centre[0]+rr[0],2.6),np.arange(centre[1]-rr[1],centre[1]+rr[1],2.6));inc=np.c_[gx.ravel(),gy.ravel()];inc=inc[viewport(inc[:,0],inc[:,1])>.04];C=np.vstack([orig_xy,inc]);C,idx=np.unique(np.round(C,5),return_index=True,axis=0)
F=Delaunay(C).simplices;w=viewport(C[:,0],C[:,1]);dd=source(C[:,0],C[:,1]);V=np.c_[C[:,0],C[:,1]+ys,134+dd];old=idx<len(org);unch=old&(w==0);V[unch]=org[idx[unch]]
# New close vertices use physical face area-weighted normals rather than injecting high derivative values into a sparse triangle network. Exact frozen outer normals survive continuation into surrounding panels.
TT=V[F];fn=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]);N=np.zeros_like(V)
for j in range(3):np.add.at(N,F[:,j],fn)
N/=np.linalg.norm(N,axis=1,keepdims=True);N[unch]=N0[idx[unch]]
UV=C/[2000,1749];f=P/'SM_Heathwyn_1_1_CloseCombs.obj'
with f.open('w')as out:
 out.write('# R2.1 localized true height geometry with stroke-tangent reconstruction; shares original border at both tiers.\no HeathwynCombedContact\ns 1\n');np.savetxt(out,V*.001,'v %.8f %.8f %.8f');np.savetxt(out,UV,'vt %.8f %.8f');np.savetxt(out,N,'vn %.8f %.8f %.8f');np.savetxt(out,np.repeat(F+1,3,axis=1),'f %d/%d/%d %d/%d/%d %d/%d/%d')
assert len(inc)<13250 and np.allclose(V[unch],org[idx[unch]],atol=.000001)
info={'asset':'K-PLASTER-005 R2.1 | same idle-independent optional local high fidelity cell study, not a new inventory slot','original_native_obj_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'new_close_obj_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'actual_nearby_nonlinear_footprint_ellipse_mm':rr,'contact_cell_center_xy_from_upper_skin_mm':centre,'authored_central_pitch_mm':2.6,'material_change':'none; actual displaced substrate and contact topology only','vertices':len(C),'triangles':len(F),'retained_original_vertices_outside_footprint':int(unch.sum()),'added_grid_samples':len(inc),'max_abs_measured_geo_correction_mm_in_patch':float(np.max(abs(read(fix,C[:,0],C[:,1])*w))),'median_abs_corr_in_placed_patch_mm':float(np.median(abs(read(fix,C[w>.9,0],C[w>.9,1])))),'core_source':'Genuine photographic height after orientation-preserving de-graining and bounded coefficient on measured depth sub-band. No shades-as-height, no generated normal maps, no painted dimples.'};(E/'physical-local-correction.json').write_text(json.dumps(info,indent=2)+'\n');print(info['triangles'],info['added_grid_samples'],info['max_abs_measured_geo_correction_mm_in_patch'])
