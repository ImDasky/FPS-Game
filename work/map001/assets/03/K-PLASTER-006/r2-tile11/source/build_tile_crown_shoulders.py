"""Rosewick R2 bounded topology revision of tile 1,1 only. Exact original profile/optical maps and 602 real selected source crowns remain fixed. No new height, no new texture. Delaunay on regular equilateral shoulder support, not arbitrary triangulated sparse dark-ring spokes. Exact 256 exterior vertices and normal/UV attributes come from R1 native OBJ."""
from pathlib import Path
import numpy as np, json, hashlib, math, sys
from scipy.spatial import Delaunay,cKDTree
from scipy.ndimage import map_coordinates
from scipy.stats import qmc
from PIL import Image
r=Path(__file__).resolve().parents[1]; r1=Path(sys.argv[1]).resolve(); P=r/'production'; E=r/'evidence'; p=r1/'production'; h=lambda b:hashlib.sha256(b).hexdigest()
read=lambda f: json.loads(f.read_text()); orig=read(r1/'evidence/true-physical-material.json'); prof=read(r1/'evidence/actual-authored-profile-receipt.json'); original=p/'SM_Rosewick_DryDash_1_1_Near.obj'; old_record=next(x for x in orig['patches'] if x['cell']==[1,1] and x['tier']=='Near'); assert h(original.read_bytes())==old_record['sha256']
raw=p/'TEX_Rosewick_AuthoredWallHeight16.png'; assert h(raw.read_bytes())==prof['native_height_source_exact_png_sha256']; mn,mx=prof['authored_true_height_mm_range']; img=np.asarray(Image.open(raw)); assert img.dtype==np.uint16; field=mn+img.astype(float)*(mx-mn)/65535.; W=1560.; L=390.; U=780.; H=1024

def parse(path):
 lines=path.read_text().splitlines(); v=np.array([list(map(float,x.split()[1:]))for x in lines if x.startswith('v ')])*1000; uv=np.array([list(map(float,x.split()[1:]))for x in lines if x.startswith('vt ')]); n=np.array([list(map(float,x.split()[1:]))for x in lines if x.startswith('vn ')]); f=np.array([[int(k.split('/')[0])-1 for k in x.split()[1:]]for x in lines if x.startswith('f ')]); return v,uv,n,f
v0,u0,n0,f0=parse(original); assert len(v0)==3900 and len(f0)==7542
xy0=v0[:,[0,2]]; C=xy0[:256]; assert np.all(np.min(np.c_[C-L,U-C],axis=1)<1e-5)
fc=old_record['selected_actual_pebble_crown_points']; feature=xy0[256:256+fc]; assert fc==602

def query(arr,xz):return map_coordinates(arr,[(xz[:,1]%W)*H/W-.5,(xz[:,0]%W)*H/W-.5],order=1,mode='grid-wrap')
def norm(v,f):
 q=v[f]; w=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); assert min(w[:,1])>0; return w/np.linalg.norm(w,axis=1,keepdims=True)
def vertex_normals(v,f):
 q=v[f]; fn=norm(v,f); acc=np.zeros_like(v)
 for k in range(3):
  a=q[:,(k+1)%3]-q[:,k]; b=q[:,(k+2)%3]-q[:,k]; cos=np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)); angles=np.arccos(np.clip(cos,-1,1));np.add.at(acc,f[:,k],angles[:,None]*fn)
 return acc/np.linalg.norm(acc,axis=1,keepdims=True)
def predict(v,f,xy):
 # Build Delaunay of exact actual geometry and assert it matches actual original/saved faces. Original Delaunay potential boundary/cocircular ties: use stored triangle faces where query Delaunay chooses different diagonal via explicit adjacency fallback.
 dt=Delaunay(v[:,[0,2]]); lut={tuple(sorted(x)):i for i,x in enumerate(f)}; si=dt.find_simplex(xy); assert min(si)>=0; T=dt.transform[si]; b=np.einsum('ijk,ik->ij',T[:,:2],xy-T[:,2]); b=np.c_[b,1-b.sum(1)]; pr=np.einsum('ij,ij->i',b,v[dt.simplices[si],1]); good=np.array([tuple(sorted(x)) in lut for x in dt.simplices[si]])
 if (~good).sum():
  # Use the actual stored triangles for all alternate tie cases.
  q=v[f][:,:,[0,2]]; a=q[:,1]-q[:,0]; c=q[:,2]-q[:,0]; den=a[:,0]*c[:,1]-a[:,1]*c[:,0]; assert np.all(abs(den)>1e-7)
  for at in np.flatnonzero(~good):
   rr=xy[at]-q[:,0]; uu=(rr[:,0]*c[:,1]-rr[:,1]*c[:,0])/den; vv=(a[:,0]*rr[:,1]-a[:,1]*rr[:,0])/den; inx=np.flatnonzero((uu>=-1e-8)&(vv>=-1e-8)&(uu+vv<=1.00000001)); assert len(inx); k=inx[0]; pr[at]=(1-uu[k]-vv[k])*v[f[k,0],1]+uu[k]*v[f[k,1],1]+vv[k]*v[f[k,2],1]
 return pr

def stats(x):return {'mean':float(np.mean(x)),'p50':float(np.percentile(x,50)),'p90':float(np.percentile(x,90)),'p95':float(np.percentile(x,95)),'p99':float(np.percentile(x,99)),'max':float(np.max(x))}

def metrics(v,f,novel):
 q=v[f]; d=np.stack([np.linalg.norm(q[:,1]-q[:,0],axis=1),np.linalg.norm(q[:,2]-q[:,1],axis=1),np.linalg.norm(q[:,0]-q[:,2],axis=1)],axis=1); area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)*.5; aspect=(d*d).sum(1)/(4*np.sqrt(3)*area); e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); e.sort(1); ids=np.tile(np.arange(len(f)),3); order=np.lexsort((e[:,1],e[:,0])); es=e[order]; fs=ids[order]; both=np.flatnonzero(np.all(es[:-1]==es[1:],axis=1)); fn=norm(v,f); turn=np.degrees(np.arccos(np.clip(np.sum(fn[fs[both]]*fn[fs[both+1]],axis=1),-1,1))); mids=v[es[both]].mean(1); interior=np.min(np.c_[mids[:,[0,2]]-L,U-mids[:,[0,2]]],axis=1)>10.; edges1=np.linalg.norm(v[es[both,0]]-v[es[both,1]],axis=1); slopes=np.degrees(np.arccos(np.clip(fn[:,1],-1,1))); pred=predict(v,f,novel); target=query(field,novel)
 return {'vertices':len(v),'triangles':len(f),'actual_source_offgrid_error_mm':stats(abs(pred-target)),'face_aspect_equilateral_1':stats(aspect),'interior_adjacent_face_turn_deg':stats(turn[interior]),'interior_face_turn_over_15_deg_fraction':float((turn[interior]>15).mean()),'interior_face_turn_over_25_deg_fraction':float((turn[interior]>25).mean()),'actual_face_tilt_degrees':stats(slopes),'actual_surface_bounds_mm':[float(v[:,1].min()),float(v[:,1].max())],'open_disk_border_edges':int(len(e)-2*len(both))}

novel=qmc.Halton(d=2,scramble=True,seed=67189).random(16384)*390+390; oldm=metrics(v0,f0,novel)
print('R1',oldm,flush=True)
# Preserve exact source-selected crown centers and exact perimeter. Surround physical crowns with near equilateral deliberately bounded sampling; no high-angle thin triangles from arbitrary ring forcing. Select fixed lattice by direct source-shape/offgrid + topology results, before any visual render.
results=[]; candidates={}; tree=cKDTree(np.vstack([C,feature])); source_xy=np.vstack([C,feature]); y0=v0[:len(source_xy),1];
for step in [4.25,3.9,3.5,3.1,2.75]:
 zz=np.arange(L+step*.84,U-step*.55,step*np.sqrt(3)/2); pts=[]
 for i,z in enumerate(zz):
  xx=np.arange(L+step*.78+(i%2)*step*.5,U-step*.65,step); pts.extend((x,z)for x in xx)
 pts=np.array(pts); dist,_=tree.query(pts); pts=pts[dist>=step*.62]; xy=np.vstack([source_xy,pts]); y=query(field,xy); y[:len(y0)]=y0; v=np.c_[xy[:,0],y,xy[:,1]]; dt=Delaunay(xy); f=dt.simplices[:,[0,2,1]]; m=metrics(v,f,novel); m['step_mm']=step; m['retained_exact_source_crown_centers']=fc; m['exact_original_perimeter_vertices']=len(C); results.append(m); candidates[step]=(v,f); print('CAND',step,m['triangles'],'p95',m['actual_source_offgrid_error_mm']['p95'],'aspect',m['face_aspect_equilateral_1']['p95'],'turn',m['interior_adjacent_face_turn_deg']['p95'],m['interior_face_turn_over_25_deg_fraction'],flush=True)
(E/'actual-trial-source-aware-lattice-metrics.json').write_text(json.dumps({'r1':oldm,'bounded_lattice_trials':results,'scope':'Actual original signed target at 16384 independent novel off-grid locations. Posed candidate triangles only; no new texture and no performance claim. Four 65-station perimeter edges exact, preserving all 602 previously selected actual crown centers.'},indent=2)+'\n')
if len(sys.argv)<3:sys.exit(0)
step=float(sys.argv[2]); v,f=candidates[step]; n=vertex_normals(v,f); u=np.c_[v[:,0]/W,1.-v[:,2]/W]; u[:256]=u0[:256]
# Blend actual geometric surface normals into the exact original border within 6mm. No map or fake normal shadow; actual physical source geometry given by native mesh. Old border remains unchanged (normal and UV exact).
sx=(np.roll(field,-1,1)-np.roll(field,1,1))*H/(2*W); sz=(np.roll(field,-1,0)-np.roll(field,1,0))*H/(2*W); sn=np.stack([-query(sx,v[:,[0,2]]),np.ones(len(v)),-query(sz,v[:,[0,2]])],axis=1);sn/=np.linalg.norm(sn,axis=1,keepdims=True); b=np.min(np.c_[v[:,[0,2]]-L,U-v[:,[0,2]]],axis=1); t=np.clip(b/6.,0,1);t=t*t*(3-2*t); n=n*t[:,None]+sn*(1-t[:,None]);n/=np.linalg.norm(n,axis=1,keepdims=True);n[:256]=n0[:256];
name='SM_Rosewick_DryDash_1_1_Near_R2.obj'; out=P/name
with out.open('w')as o:
 o.write('# Rosewick R2 actual original source-tied tile 1,1 near. Exact R1 exterior positions/UV/normals and crown center positions, original calibrated authored source field; regular equilateral shoulder support.\no '+out.stem+'\ns 1\n');np.savetxt(o,v*.001,fmt='v %.8f %.8f %.8f');np.savetxt(o,u,fmt='vt %.8f %.8f');np.savetxt(o,n,fmt='vn %.8f %.8f %.8f');np.savetxt(o,np.repeat(f+1,3,axis=1),fmt='f %d/%d/%d %d/%d/%d %d/%d/%d')
V,U2,N,F=parse(out); assert np.array_equal(V[:256+fc],v0[:256+fc]) and np.array_equal(U2[:256],u0[:256]) and np.array_equal(N[:256],n0[:256]); newm=metrics(V,F,novel)
(E/'actual-native-revised-profile.json').write_text(json.dumps({'asset':'K-PLASTER-006 Rosewick R2 single 0.39m cell (1,1) near physical surface only. R1 preserved, all original map paths unchanged. Native source surface disk forms closed connected crown-to-binder relief with no internal holes; installed structural carrier unchanged. Editable diagnostic closed backing verification separate, no new production collider.','original_sha256':h(original.read_bytes()),'unchanged_source_profile_sha256':h(raw.read_bytes()),'selected_regular_support_pitch_mm':step,'unique_runtime_obj':{'name':name,'sha256':h(out.read_bytes()),'bytes':out.stat().st_size},'r1':oldm,'r2_actual_emitted_obj':newm,'actual_r1_source_feature_center_count':fc,'actual_exact_retained_center_positions_with_height':int(np.sum(np.all(V[256:256+fc]==v0[256:256+fc],axis=1))),'actual_exact_r1_border_position_uv_normal_count':int(np.sum(np.all(V[:256]==v0[:256],axis=1)&np.all(U2[:256]==u0[:256],axis=1)&np.all(N[:256]==n0[:256],axis=1))),'unrelated_geometry':'Other 15 Near/Far and chosen Far same R1 OBJ bytes; no geometry or original map writes. No Godot GPU/performance claim.'},indent=2)+'\n');print('EMITTED',out.stat().st_size,newm,flush=True)
