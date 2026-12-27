"""Measured discrete closed-water connectivity and uniform gravitational head. Reads original R1 family/CC0 dry source; no R1 mutation."""
from pathlib import Path
from PIL import Image
from scipy.ndimage import label,gaussian_filter,map_coordinates,binary_fill_holes
import numpy as np,sys,json,hashlib,subprocess
root=Path(__file__).resolve().parents[1];P=root/'production';E=root/'evidence';r1=Path(sys.argv[1]).resolve();src=Path(sys.argv[2]).resolve();tmp=Path(sys.argv[3]).resolve();tmp.mkdir(exist_ok=True,parents=True)
def hx(f):return hashlib.sha256(f.read_bytes()).hexdigest()
a=json.loads((r1/'evidence/authentic-spill-and-source.json').read_text());dry=src/'TEX_URB_Asphalt_Dry_001_HeightSource16.png';assert hx(dry)==a['baseline']['HeightSource16'];g=r1/'production/Serein_SettledBed16.png';assert hx(g)==a['source_and_outputs_map_as_byte_evidence'][g.name]['sha256']
bed=np.asarray(Image.open(g)).astype('f')/65535.*12.-7.;un=(np.asarray(Image.open(dry)).astype('f')/65535.-.5)*8.;N=2048;C=256;step=N//C;pitch=2.5/N;Y,X=np.ogrid[:N,:N];gx,gy=a['nominal_broad_drainage_grade_mm_per_m']
# Physical world grade is measured from a single shared survey origin; absolute water height must be constant within each closed group.
grade=((X+.5)*gx+(Y+.5)*gy)*pitch;world=bed+grade
Q=gaussian_filter(bed.reshape(C,step,C,step).mean((1,3)),.57,mode='wrap');q3=np.tile(Q,(3,3));yy,xx=np.ogrid[:3*C,:3*C];co_grade=((xx-C+.5)*gx+(yy-C+.5)*gy)*2.5/C;z3=np.asarray(q3+co_grade,'<f4');exe=tmp/'spill-r2';subprocess.run(['c++','-O2','-std=c++17',str(r1/'source/priority_spill.cpp'),'-o',str(exe)],check=True);pro=subprocess.run([str(exe),*map(str,z3.shape)],input=z3.tobytes(),capture_output=True,check=True);spill=np.frombuffer(pro.stdout,'<f4').reshape(z3.shape);win=np.s_[C:2*C,C:2*C];orig=z3[win];spill=spill[win];depth=spill-orig
# Enumerate coarse connected bowls; groups are only preliminary geometry. A bank of the physical 2K chart must prove the actual candidate is enclosed.
candidates=[];diag=np.ones((3,3),'u1')
for level in np.unique(spill[depth>.07]):
 plausible=(abs(spill-level)<.00001)&(depth>.018)
 lab,n=label(plausible,structure=diag)
 for id in range(1,n+1):
  cy,cx=np.where(lab==id)
  if len(cx)<18:continue
  if min(cx.min(),cy.min())<6 or max(cx.max(),cy.max())>C-7:continue # intentionally bounded wheel-path receiver; never rely on edge-clipped puddles.
  low=float(orig[cy,cx].min());hi=float(level);amp=hi-low
  if amp<.18:continue
  candidates.append({'cx':cx,'cy':cy,'low':low,'spill':hi,'depth':amp,'coarse_cells':len(cx)})
assert candidates, 'no genuine coarse bowls'
candidates.sort(key=lambda q:-q['coarse_cells']*q['depth']);active=np.zeros((N,N),'i');top=world.copy();reports=[];reject=[];counter=0
for k in candidates[:24]:
 cx,cy=k['cx'],k['cy'];stage=k['low']+min(.74*k['depth'],1.65) # cap the basin's unique *level*, never individual pixel depth.
 x0=max(0,int(cx.min()*step)-104);x1=min(N,int((cx.max()+1)*step)+104);y0=max(0,int(cy.min()*step)-104);y1=min(N,int((cy.max()+1)*step)+104);wr=world[y0:y1,x0:x1]
 wetlabels,num=label(wr<stage,structure=diag)
 seed=np.zeros(wr.shape,'?')
 for ix,iy in zip(cx,cy):
  ss=np.s_[iy*step-y0:(iy+1)*step-y0,ix*step-x0:(ix+1)*step-x0];seed[ss]=True
 ids=np.unique(wetlabels[seed]);escape=set(np.r_[wetlabels[0],wetlabels[-1],wetlabels[:,0],wetlabels[:,-1]])
 good=[]
 for labid in ids:
  if labid==0 or labid in escape:continue
  if int((wetlabels==labid).sum())>=24:good.append(labid)
 if not good:reject.append({'coarse_sites':len(cx),'spill_mm':k['spill'],'stage_world_mm':stage,'reason':'Every registered full-resolution wet site either drained to the search perimeter or was <24 pixels.'});continue
 wet=np.isin(wetlabels,good);dest=active[y0:y1,x0:x1]
 if np.any(dest[wet]):reject.append({'coarse_sites':len(cx),'reason':'Overlapping already-claimed full-resolution pocket; no stacking or double filling.'});continue
 counter+=1;dest[wet]=counter;top[y0:y1,x0:x1][wet]=stage
 # One guard band must contain no used pixels: spilled components touching edge were explicitly discarded.
 assert not np.any(wet[0]) and not np.any(wet[-1]) and not np.any(wet[:,0]) and not np.any(wet[:,-1])
 reports.append({'id':counter,'coarse_sites':len(cx),'true_fullres_subpockets':len(good),'retained_sites':int(wet.sum()),'fullres_border_connected_groups_rejected':len(set(ids)&escape-{0}),'est_coarse_spill_world_mm':k['spill'],'water_world_elevation_mm':float(stage),'bounds_xyxy':[x0,y0,x1,y1],'fullres_max_depth_mm':float((stage-wr[wet]).max()),'retained_head_range_mm':float(np.ptp(top[y0:y1,x0:x1][wet]))})
assert reports and counter<256
dep=np.maximum(0.,top-world);local=top-grade;assert np.min(local)>=-7 and np.max(local)<=5 and dep.max()<6.
def smooth(f):f=np.clip(f,0,1);return f*f*(3-2*f)
film=smooth((dep-.015)/.190);por=gaussian_filter(bed,4.,mode='wrap')-bed;damp=np.clip(.13+.40*smooth((por+.11)/.56)+.38*gaussian_filter(np.float32(film),9.,mode='wrap')+.09*film,0,1)
mask=np.uint8(np.rint(255*np.stack([film,damp,dep/6],axis=-1)));enc=np.uint16(np.rint((local+7.)/12*65535));I=lambda n,v:Image.fromarray(v).save(P/n,compress_level=6)
I('Serein_WetTop16.png',enc);I('Serein_RainRetention.png',mask);I('Serein_BasinID.png',active.astype('u1'))
# Source-shaped optical normal until covered; a hydrostatic free surface on the true nominal grade has zero world slope, i.e., exactly counter-grade relative to the substrate's local chart.
nmap=src/'TEX_URB_Asphalt_Dry_001_NormalGL.png';assert hx(nmap)==a['baseline']['NormalGL'];ar=np.asarray(Image.open(nmap).convert('RGB')).astype('f')/127.5-1;rawx=ar[:,:,0]/np.maximum(.2,ar[:,:,2]);rawy=ar[:,:,1]/np.maximum(.2,ar[:,:,2]);grad=lambda f,idx:(np.roll(f,-1,axis=idx)-np.roll(f,1,axis=idx))/(2*pitch*1e3)
# dry survey optical+registered authored deformation; top physical world meshes include the same small grade.
bx=rawx-grad(bed-un,1)-gx/1000.;by=rawy+grad(bed-un,0)+gy/1000.;sx=bx*(1-film);sy=by*(1-film);le=np.sqrt(1.+sx*sx+sy*sy)
I('Serein_WetOpticalGL.png',np.uint8(np.rint(255*np.clip(.5+.5*np.stack([sx/le,sy/le,1/le],axis=-1),0,1))))
# Existing urban 420mm control remains fixed, no flattering reframing or first-candidate rescoring.
x0,y0=a['witness']['origin_x_y_pixels'];sz=a['witness']['size_intervals_px'];sl=np.s_[y0:y0+sz,x0:x0+sz];witnessIDs=np.unique(active[sl]);assert np.mean(film[sl]>.8)>.12 and np.mean(film[sl]<.05)>.24
stats={'asset':'K-ASPHALT-002 Serein R2 genuine enclosed hydrostatic repair','source_license':'ambientCG Asphalt033 CC0; existing R1 owned urban-settlement geometry; no new supplier acquisition.','prior_unfilled_bed_sha256':hx(g),'source_code_cpp':hx(r1/'source/priority_spill.cpp'),'drainage_grade_mm_per_m':[gx,gy],'coarse_preliminary_candidates':len(candidates),'fullres_actual_groups':reports,'explicit_rejected':reject,'selected_wet_pixel_count':int((active!=0).sum()),'max_true_depth_mm':float(dep.max()),'wet_degree_in_unchanged_registered_witness':float((film[sl]>.8).mean()),'exposed_degree_in_unchanged_registered_witness':float((film[sl]<.05).mean()),'witness_component_IDs':witnessIDs.tolist(),'held_from_r1':'R1 stopped depth at 1.55mm per cell and used an interpolation, so some floor shapes persisted where actual rested water should have one level. R2 uses actual full-resolution 8-connected reachable components below one stage, rejects all components touching the search boundary and caps the stage of a whole basin, never individual local depths. A physically grounded effective static rain case, not a complete rain/hydrology simulation.','original_dry_dependencies':a['baseline'],'witness':a['witness'],'quantized_local_top_plus_world_grade_max_error_mm':max(float(np.abs((np.asarray(enc,'d')/65535*12-7+grade)[active==o['id']]-o['water_world_elevation_mm']).max()) for o in reports),'produced':{f.name:{'sha256':hx(f),'bytes':f.stat().st_size} for f in sorted(P.glob('*.png'))}}
assert stats['quantized_local_top_plus_world_grade_max_error_mm']<.0001
(E/'enclosed-component-and-flats.json').write_text(json.dumps(stats,indent=2)+'\n');print('groups',len(reports),'retained',stats['selected_wet_pixel_count'],'mm',stats['max_true_depth_mm'],'witness',stats['wet_degree_in_unchanged_registered_witness'],stats['exposed_degree_in_unchanged_registered_witness'], 'planarity error',stats['quantized_local_top_plus_world_grade_max_error_mm'],flush=True)
