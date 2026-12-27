"""Build R2's distinct native asset and measure native-candidate geometry against absolute gravitational water levels.
Old canonical dry sources and R1 stay untouched. The corrected stage is supported by exact source evidence."""
from pathlib import Path
import numpy as np,json,sys,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];P=R/'production';E=R/'evidence';r1=Path(sys.argv[1]).resolve();don=Path(sys.argv[2]).resolve();re=json.loads((E/'enclosed-component-and-flats.json').read_text());rec=json.loads((r1/'evidence/authentic-spill-and-source.json').read_text());hs=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=r1/'source/build_serein_resources.py';prior=r1/'evidence/actual-source-first.json';old=json.loads(prior.read_text());assert hs(s)==old['files']['source/build_serein_resources.py']['sha256']
base=s.read_text().replace("r=Path(__file__).resolve().parents[1];p=r/'production';ev=r/'evidence';e=json.loads((ev/'authentic-spill-and-source.json').read_text());","r=R;p=R/'production';ev=R/'evidence';e=rec;")
base=base.replace("Z=(np.asarray(Image.open(p/('Serein_'+fn+'.png'))).astype('d')/65535.*12.-7.)*.001;yx=","src=(r1/'production' if fn=='SettledBed16' else p)/('Serein_'+fn+'.png'); ly,lx=np.ogrid[:2048,:2048]; GX,GY=re['drainage_grade_mm_per_m']; actual_grade=((lx+.5)*GX+(ly+.5)*GY)*pitch;Z=(np.asarray(Image.open(src)).astype('d')/65535.*12.-7.+actual_grade)*.001;yx=")
base=base.replace('res://textures/TEX_URB_Asphalt_Dry_001_NormalGL.png','Serein_BedOpticalGL.png')
assert 'src=(r1/' in base and 'e=rec' in base and 'actual_grade' in base
# Original fully observed pigments and microslope converted to a dry normal on the actual settled/sloping substrate.
H=np.asarray(Image.open(r1/'production/Serein_SettledBed16.png')).astype('f')/65535.*12.-7.;F=np.asarray(Image.open(don/'TEX_URB_Asphalt_Dry_001_HeightSource16.png')).astype('f')/65535.;H0=(F-.5)*8.;assert hs(don/'TEX_URB_Asphalt_Dry_001_NormalGL.png')==rec['baseline']['NormalGL']
N=np.asarray(Image.open(don/'TEX_URB_Asphalt_Dry_001_NormalGL.png').convert('RGB')).astype('f')/127.5-1.;gx,gy=re['drainage_grade_mm_per_m'];pitch=2.5/2048
dd=lambda a,k:(np.roll(a,-1,k)-np.roll(a,1,k))/(2*pitch*1000)
x=N[:,:,0]/np.maximum(.2,N[:,:,2])-dd(H-H0,1)-gx/1000.;y=N[:,:,1]/np.maximum(.2,N[:,:,2])+dd(H-H0,0)+gy/1000.;nn=np.sqrt(1+x*x+y*y);npic=np.uint8(np.rint(255*np.clip(.5+.5*np.stack([x/nn,y/nn,1./nn],2),0,1)));Image.fromarray(npic).save(P/'Serein_BedOpticalGL.png',compress_level=6)
oldsh=r1/'production/serein_rain.gdshader';assert hs(oldsh)==old['files']['production/serein_rain.gdshader']['sha256'];shader=oldsh.read_text().replace('q.z=sqrt(max(.00001,','q.xy=mix(q.xy,vec2(0.),smoothstep(.92,1.,pool));\n q.z=sqrt(max(.00001,');(P/'serein_rain.gdshader').write_text(shader)
exec(compile(base,str(s),'exec'),dict(__file__=str(s),R=R,r1=r1,rec=rec,re=re))
# Frozen fixed-site matched R1 physical controls, calculated from input arrays at actual OBJ sample centers.
I=np.asarray(Image.open(P/'Serein_BasinID.png'));oldtop=np.asarray(Image.open(r1/'production/Serein_WetTop16.png')).astype('d')/65535.*12.-7.;new=np.asarray(Image.open(P/'Serein_WetTop16.png')).astype('d')/65535.*12.-7.;x0,y0=rec['witness']['origin_x_y_pixels'];L=rec['witness']['size_intervals_px'];ix=np.arange(x0,x0+L+1,2);iy=np.arange(y0,y0+L+1,2);Y,X=np.meshgrid(iy,ix,indexing='ij');gr=((X+.5)*gx+(Y+.5)*gy)*pitch;groups=[]
for g in re['fullres_actual_groups']:
 loc=I[Y,X]==g['id'];n=int(loc.sum())
 if n<10:continue
 target=g['water_world_elevation_mm'];a=oldtop[Y,X][loc]+gr[loc];b=new[Y,X][loc]+gr[loc];bed=H[Y,X][loc]+gr[loc]
 groups.append({'id':g['id'],'native_expected_sites':n,'native_expected_absolute_world_y_mm':target,'source_max_error_after_16bit_mm':float(np.max(abs(b-target))),'former_R1_same_subset_p95_abs_error_to_R2_level_mm':float(np.percentile(abs(a-target),95)),'former_R1_same_subset_range_mm':float(np.ptp(a)),'R2_same_subset_range_mm':float(np.ptp(b)),'unfilled_bed_all_true_geometric_depth_percentiles_mm':np.percentile(target-bed,[0,10,50,90,100]).tolist()})
assert groups and all(q['source_max_error_after_16bit_mm']<.00011 for q in groups);(E/'same-native-sites-original-vs-level-head.json').write_text(json.dumps({'source':hs(s),'R1_source_first':hs(prior),'stage_by_id':{str(q['id']):q['water_world_elevation_mm'] for q in re['fullres_actual_groups']},'witness_origin_px':[x0,y0],'original_lattice_pitch_m':pitch,'matched_groups':groups},indent=2)+'\n');print(groups,flush=True)
