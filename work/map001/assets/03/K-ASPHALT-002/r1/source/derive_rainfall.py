"""Deterministic bounded rain retention over the genuine Asphalt033 survey, not gloss noise or decorative painted puddles."""
from pathlib import Path
import json,sys,tempfile,hashlib,subprocess
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates,label
from PIL import Image
OUT=Path(__file__).resolve().parents[1];base=Path(sys.argv[1]).resolve();tmp=Path(sys.argv[2]).resolve();tmp.mkdir(exist_ok=True,parents=True);ev=OUT/'evidence';p=OUT/'production'
def sh(z):return hashlib.sha256(z.read_bytes()).hexdigest()
real={'BaseColor':'4d7a3c3b07e55cff9c781ea3b14a8990483d71377a7eb83ed4bb1ad837e3e34c','NormalGL':'5b506a72ea48367339b124b374293942d8b2b86e88ff63c5ddcb38c15a8d8280','Roughness':'a0a68a23e5c3fd86d608ccb710bdd7ca6c1054c6f10290168d1e704fde45b618','AO':'d8acd79ba0620dc0f74e13c0078a33b470778a67239b760fcebb4074dcd59f67','HeightSource16':'0c673522c950ee4ef34dc472587f2396ffcee02b2fd5ba7e2a0f3d8a7169cab7'}
paths={k:base/('TEX_URB_Asphalt_Dry_001_'+k+'.png') for k in real};assert all(sh(f)==real[k] for k,f in paths.items())
cpp=OUT/'source/priority_spill.cpp';exe=tmp/'spill';subprocess.run(['c++','-std=c++17','-O2','-o',str(exe),str(cpp)],check=True)
def fill(d):
 d=np.ascontiguousarray(d,'<f4');q=subprocess.run([str(exe),*map(str,d.shape)],input=d.tobytes(),capture_output=True,check=True);return np.frombuffer(q.stdout,'<f4').reshape(d.shape).copy()
# The planted mound-free plane retains nothing. A 4mm enclosed test hollow reaches 4mm, a cut to the boundary drains to zero.
flat=np.full((13,13),4.,'f');bowl=flat.copy();bowl[4:9,4:9]=0;drain=bowl.copy();drain[6,:9]=0;assert np.array_equal(fill(flat),flat) and fill(bowl)[6,6]==4. and fill(drain)[6,6]==0.
H=np.asarray(Image.open(paths['HeightSource16'])).astype('f')/65535.;N=H.shape[0];assert H.shape==(2048,2048);rawZ=(H-.5)*8.
# One physically authored, bounded wheel-path settlement in the original asphalt course, not a gloss mask.
# 1.62x0.62m at 16 degrees; 2.55mm maximum bed lowering and a modest down-grade patch edge.
Y0,X0=np.ogrid[:N,:N];xm=(X0+.5)*2.5/N;ym=(Y0+.5)*2.5/N;th=.27925268
u=(xm-1.24)*np.cos(th)+(ym-1.36)*np.sin(th);v=-(xm-1.24)*np.sin(th)+(ym-1.36)*np.cos(th)
r2=(u/.81)**2+(v/.31)**2;settlement=-2.55*np.maximum(0.,1.-r2)**2
lip=.48*np.maximum(0.,1.-((u-.43)/.32)**2-((v-.012)/.245)**2)**2
Z=(rawZ+settlement+lip).astype('f');C=256;step=N//C;metres=2.5;Q=gaussian_filter(Z.reshape(C,step,C,step).mean((1,3)),.57,mode='wrap');grade_mm_per_m=np.array([-1.45,.28], 'f')
def depth_at_centre(n):
 a=np.tile(Q,(n,n));cy,cx=np.ogrid[:n*C,:n*C];grade=(cx+.5)*grade_mm_per_m[0]*metres/C+(cy+.5)*grade_mm_per_m[1]*metres/C
 surface=np.asarray(a+grade,'f');missing=fill(surface)-surface;slice0=slice(n//2*C,(n//2+1)*C);return missing[slice0,slice0]
d3=depth_at_centre(3);d5=depth_at_centre(5);assert np.max(abs(d3-d5))<.002  # full additional drainage ring provides same center
Y,X=np.ogrid[:N,:N];iy=np.broadcast_to((Y+.5)/step-.5,(N,N));ix=np.broadcast_to((X+.5)/step-.5,(N,N))
def up(a):return map_coordinates(a,[iy,ix],order=1,mode='grid-wrap')
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
# 72% of the isolated coarse depression’s possible fill, capped at 0.65mm. There is no infinite water source or simulated weather.
co=up(Q);d=up(d5);support=smooth((d-.025)/.155);wl=co+np.minimum(d*.72,.65);dz=np.maximum(wl-Z,0);dep=np.minimum(dz,1.55)*support
# A small optical wetting halo can rise on the adjacent mineral capillaries; no liquid geometry outside retained wet body.
pore=smooth((co-Z+.09)/.57);tint=np.clip(.10+.48*pore+.32*support,0,1);film=smooth((dep-.018)/.235)
# Film coverage changes the top surface itself; enforce continuous rise where film vanishes, no full bump twice.
top=Z+dep;enc=np.uint16(np.rint(np.clip((top+7.)/12.,0,1)*65535));bed=np.uint16(np.rint(np.clip((Z+7.)/12.,0,1)*65535));mask=np.uint8(np.rint(255*np.stack([film,tint,np.clip(dep/1.55,0,1)],axis=-1)))
arr=np.asarray(Image.open(paths['NormalGL']).convert('RGB')).astype('f')/127.5-1.;rawnx=arr[:,:,0]/np.maximum(.2,arr[:,:,2]);rawny=arr[:,:,1]/np.maximum(.2,arr[:,:,2]);pitch=2500./N
der=lambda ar,ax:(np.roll(ar,-1,axis=ax)-np.roll(ar,1,axis=ax))/(2*pitch)
wall=Z-rawZ;bx=rawnx-der(wall,1);by=rawny+der(wall,0);wx=-der(top,1);wy=der(top,0);sx=bx*(1-film)+wx*film;sy=by*(1-film)+wy*film;le=np.sqrt(1+sx*sx+sy*sy)
we=np.uint8(np.rint(255*np.clip(.5+.5*np.stack([sx/le,sy/le,1/le],axis=-1),0,1)));Image.fromarray(we).save(p/'Serein_WetOpticalGL.png',compress_level=6)
Image.fromarray(bed).save(p/'Serein_SettledBed16.png',compress_level=6);Image.fromarray(mask).save(p/'Serein_RainRetention.png',compress_level=6);Image.fromarray(enc).save(p/'Serein_WetTop16.png',compress_level=6)
# Choose a bounded 420mm witness by a deterministic coverage test, not the easiest photogenic spot. Central 40% and nearest target diverse retention.
sz=344;choices=[]
for y in range(256,N-256-sz,80):
 for x in range(256,N-256-sz,80):
  sl=np.s_[y:y+sz,x:x+sz];fr=float((film[sl]>.6).mean());dr=float((film[sl]<.07).mean());lb,ct=label(film[sl]>.65);areas=np.bincount(lb.ravel())[1:];big=int((areas>170).sum())
  if big>=1 and dr>.24 and fr>.10:choices.append((abs(fr-.29)+abs(dr-.55)*.25+max(0,big-18)*.002,y,x,fr,dr,big))
assert choices
_,y,x,fr,dr,big=sorted(choices)[0];out={'id':'K-ASPHALT-002 Serein after-rain asphalt / authored condition, not a second dry asphalt','vendor':'ambientCG Asphalt033, 2.5m shared CC0 photographic asphalt chart. Original K-ASPHALT-001 source and 8mm normalized height gain are preserved. Physical height gain authors choice, not supplier ground truth.','license':'https://docs.ambientcg.com/license/','supplier':'https://ambientcg.com/view?id=Asphalt033','baseline':real,'input_picture_wh':[N,N],'metre_footprint':[metres,metres],'height_gain_mm_per_normalized_unit':8.,'nominal_broad_drainage_grade_mm_per_m':grade_mm_per_m.tolist(),'encoded_bed_and_top_range_mm':[-7.0,5.0],'authored_deformation':'One bounded 1.62 x 0.62m wheel-path settlement up to 2.55mm deep, plus a 0.48mm down-grade patch lip, on exact captured dry 8mm-normalized material. Deliberately authored road condition, not a vendor claim or random wetness. No deformation beyond these bounded supports.','largest_geometric_settlement_mm':float((-settlement-lip).max()),'coarse_spill_grid':[C,C],'8_connected_escape_and_precise_3x3_vs_5x5_periodic_test_delta_max_mm':float(abs(d3-d5).max()),'planted_controls_mm':{'constant_plane_fill':0,'enclosed_bowl_fill':4,'cut_bowl_fill':0},'coarse_depressions_beyond_0p10mm_fraction':float((d5>.10).mean()),'closed_coarse_depth_percentiles_mm':np.percentile(d5,[0,25,50,75,90,95,99,100]).tolist(),'protected_exposed_peaks_fraction':float((film<.02).mean()),'additive_water_film_above_.20mm_fraction':float((dep>.20).mean()),'film_coverage_above_80pct_fraction':float((film>.8).mean()),'water_depth_percentiles_mm':np.percentile(dep,[0,25,50,75,90,95,99,100]).tolist(),'max_encoded_clipped_height_sites':int(((np.minimum(top,Z)<-7.)|(np.maximum(top,Z)>5.)).sum()),'witness':{'origin_x_y_pixels':[x,y],'size_intervals_px':sz,'footprint_m':sz*metres/N,'strong_water_optical_fraction':fr,'dry_optical_fraction':dr,'separate_pools_over_170pixels':big},'source_and_outputs_map_as_byte_evidence':{s.name:{'sha256':sh(s),'bytes':s.stat().st_size} for s in p.glob('*.png')},'limits':'Closed-basin after-rain material reconstruction. No weather simulation, vendor-measured film, gameplay wetness, reflection frame/performance or approved visual score.'}
assert out['max_encoded_clipped_height_sites']==0 and .005<out['film_coverage_above_80pct_fraction']<.75 and out['protected_exposed_peaks_fraction']>.15
(ev/'authentic-spill-and-source.json').write_text(json.dumps(out,indent=2)+'\n');print(out['witness'],out['water_depth_percentiles_mm'],out['protected_exposed_peaks_fraction'],out['film_coverage_above_80pct_fraction'],flush=True)
