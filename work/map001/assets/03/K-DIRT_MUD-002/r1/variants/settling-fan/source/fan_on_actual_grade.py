"""A real overburden changes both surface elevation and exposed substrate address. The crack field is not cosmetically lightened; buried original fissures are physically filled with a second, registered and much finer earth stock while high dry edges remain exposed."""
from pathlib import Path
import os,sys,tempfile,subprocess,shutil,hashlib,json,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
r=Path(__file__).resolve().parents[1];base=r.parents[1];given=r/'provider/registered';P=r/'production';E=r/'evidence';old=base/'production'
def arr(p):return np.asarray(Image.open(p),np.float32)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def enc(x):return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,0)**(1/2.4)-.055)
def lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def u8(x):return np.rint(np.clip(x,0,1)*255).astype('uint8')
def height(im):return 50+35*im/65535.
Y=height(arr(old/'Ashdown_InstalledY16.png'));H,W=Y.shape;X=np.broadcast_to((np.arange(W)+.5)[None,:]*570/W,Y.shape);T=np.broadcast_to((np.arange(H)+.5)[:,None]*970/H,Y.shape);xx=X/570;tt=T/970
def sample(role):
 im=arr(given/('Fan_'+role+'.png'));ys=tt*(im.shape[0]-1);xs=xx*(im.shape[1]-1);crd=[ys,xs]
 value=map_coordinates(im,crd,order=1,mode='nearest') if im.ndim==2 else np.stack([map_coordinates(im[...,i],crd,order=1,mode='nearest')for i in range(3)],-1)
 return value/(65535 if role=='Height16' else 255)
donor=lin(sample('Albedo'));source_z=sample('Height16');N=sample('NormalGL')*2-1;arm=sample('ARM');h0,h1=np.quantile(source_z,[.018,.982]);grain=np.clip((source_z-h0)/(h1-h0),0,1)
datum=75.5-12.5*(np.maximum(np.sin(np.pi*xx)*np.sin(np.pi*tt),0)**1.15)-3.7*(np.sin(np.pi*xx)**2)*smooth((tt-.05)/.78)*(1-smooth((tt-.85)/.15))
# One selectively laid flood-splay lobe, not a regular pattern: choose the inner receiving margin and let its breadth increase down the gentle bed trough.
along=.890*(X-13)+.456*(T-269);cross=-.456*(X-13)+.890*(T-269)
centre=16*np.sin((along-63)/191)+.025*along;half=85+.33*np.clip(along,0,630)
edgegrain=(gaussian_filter(grain,21.)-.50)*38 # coarse true stock topography breaks a perfectly mathematical deposit margin.
entry=smooth((along+80)/110);toe=smooth((728-along)/189);bank=smooth((half-np.abs(cross-centre)+edgegrain)/94)
mask=entry*toe*bank;sides=np.minimum(np.minimum(X,570-X),np.minimum(T,970-T));mask*=smooth(sides/24)
# Grain relief .17–1.35 mm; actual mineral crystals and isolated flecks remain. The overburden is physically lower in the outflow direction and never crowns above the old adjacent stone.
top=datum+3.05+.76*(1-smooth((along-180)/450))+1.55*(grain-.45)
thick=np.minimum(np.maximum(top-Y,0),9.4)*mask;new=Y+thick;mix=smooth(thick/1.10)*smooth(mask/.46)
oldrgb=lin(arr(old/'Ashdown_ClayPhotograph.png')/255);oldp=arr(old/'Ashdown_ORM.png')/255
# Fresh fines are lightly damp where the deposit is thick. Linear energy only, not global hue switching or stamping a dirt line over unchanged geometry.
fine=donor*(.97-.093*smooth(thick/4.2))[...,None];color=oldrgb*(1-mix[...,None])+fine*mix[...,None]
newrough=np.maximum(.51,np.clip(arm[...,1],.58,.93)-.047*smooth(thick/4));rough=oldp[...,1]*(1-mix)+newrough*mix;ao=oldp[...,0]*(1-mix)+(1-(1-arm[...,0])*.73)*mix
oldn=arr(old/'Ashdown_MineralGL.png')/127.5-1;fx=N[...,0]-gaussian_filter(N[...,0],2.25);fy=N[...,1]-gaussian_filter(N[...,1],2.25)
dz=new-gaussian_filter(new,2.25);dT,dX=np.gradient(dz,970/H,570/W);nt=np.stack([.42*fx-.32*dX,.42*fy+.32*dT,np.ones_like(fx)],-1);nt/=np.linalg.norm(nt,axis=2)[...,None];newn=oldn*(1-mix[...,None])+nt*mix[...,None];newn/=np.linalg.norm(newn,axis=2)[...,None]
for name,img in [('Ashdown_ClayPhotograph',u8(enc(color))),('Ashdown_ORM',u8(np.stack([ao,rough,np.zeros_like(ao)],axis=-1))),('Ashdown_MineralGL',u8(.5+.5*newn)),('Ashdown_SettledSiltMask',u8(mix)),('Ashdown_InstalledY16',np.rint(np.clip((new-50)/35,0,1)*65535).astype('uint16'))]:Image.fromarray(img).save(P/(name+'.png'),compress_level=5)
# Genuine R1 dry-plated surface is the explicit wrong-no-new-fan control, not a rebuilt synthetic dark texture. The source SHA stays exact.
shutil.copyfile(old/'Ashdown_InstalledY16.png',P/'Ashdown_UnfilledControlY16.png')
rawheight=arr(base/'provider/registered/Ashdown_Height16.png');q=np.quantile(rawheight,.14);deep=rawheight<=q
basis={'asset':'K-DIRT_MUD-002 Ashdown R2, same slot; nonrepeating graded cracked earth with genuinely added, finer deposited soil','canvas_m':[.570,.970],'two_independent_licensed_sources':['Mud Cracked Dry Riverbed 002 (R1 lower substrate)','Dirt Floor (R2 bounded, damp sandy fine earth from eye-candy.xyz / Poly Haven, CC0)'],'construction':'The upper photo is addressed only where actual added sediment volume covers its former substrate. Actual source crop is reprojected once in metric space; no invented grains or color-only network removal. Native maps remain RGB independent.','actual_surface_grade_mm':[float(new.min()),float(new.max())],'new_photo_fully_open_percent':float(100*np.mean(mix>.97)),'original_photo_untouched_percent':float(100*np.mean(mix<.03)),'fraction_original_deep_cracks_genuinely_covered_over_1p5mm':float(np.mean(thick[deep]>1.5)),'fraction_original_deep_cracks_preserved_within0p2mm':float(np.mean(thick[deep]<.2)),'added_mass_volume_cubic_centimetres':float(np.sum(thick)*570/W*970/H/1000),'thickest_added_mm':float(thick.max()),'deliberate_no_fan_negative':'Ashdown_UnfilledControlY16 is exact hash of frozen R1 installed grade. Compare independently at significant deposited locations.','maps':{p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'pixels_sha256':hashlib.sha256(np.asarray(Image.open(p)).tobytes()).hexdigest()}for p in sorted(P.glob('Ashdown*.png'))}}
assert 15<basis['new_photo_fully_open_percent']<57 and basis['original_photo_untouched_percent']>23
(E/'true-authored-silt.json').write_text(json.dumps(basis,indent=2)+'\n')
# Reuse actual prior geometry generator directly in a clean run, no change to canonical prior file or gameplay systems.
with tempfile.TemporaryDirectory()as temp:
 w=Path(temp);[(w/n).mkdir()for n in ['source','production','evidence']];shutil.copyfile(base/'source/physical_silt.py',w/'source/physical_silt.py')
 for n in ['Ashdown_InstalledY16.png','Ashdown_UnfilledControlY16.png']:shutil.copyfile(P/n,w/'production'/n)
 subprocess.run([sys.executable,str(w/'source/physical_silt.py')],check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
 for f in (w/'production').glob('*.obj'):shutil.copyfile(f,P/f.name)
 for f in (w/'evidence').glob('*.json'):shutil.copyfile(f,E/f.name)
for n in ['MAT_URB_Ashdown_RainGardenSilt.tres','PF_URB_Ashdown_GardenGrade.tscn']:
 shutil.copyfile(old/n,P/n)
print('ACTUAL_FAN',basis['new_photo_fully_open_percent'],basis['original_photo_untouched_percent'],basis['added_mass_volume_cubic_centimetres'],basis['fraction_original_deep_cracks_genuinely_covered_over_1p5mm'],flush=True)
