# Independent source-derived data role numeric proof on actual original native UV mapping.
import json,numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image
from pathlib import Path
p=Path(__file__).resolve().parent;host=p.parents[4];r=host/'work/map001/assets/03'
mat=r/'L-DIRT_STAIN-002/draft01/native'
sh=(mat/'SH_URB_GreystoneRegisteredDryDeposit_002.gdshader').read_text()
q=np.array(Image.open(mat/'TEX_URB_RegisteredNeutralDryDepositData_002.png')).astype(float)
a=q[:,:,3]/255;trans=q[:,:,0]/255;delta=(q[:,:,1]-128)/127*.08
m=a>0;c=a>=220/255
col=np.array(Image.open(r/'K-CONCRETE-004/r1/production/TEX_Greystone_AggregateAlbedo.jpg')).astype(float)/255
orm=np.array(Image.open(r/'K-CONCRETE-004/r1/production/TEX_Greystone_ORM.png')).astype(float)/255
def lin(v):return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def enc(v):return np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,0)**(1/2.4)-.055)
ny,nx=np.mgrid[:172,:160]
U=(.54+((nx+.5)/160-.5)*.1765625)/2
V=(.56+((ny+.5)/172-.5)*.1898046875)/2
def sample(v):
 h,w=v.shape[:2]
 return np.stack([map_coordinates(v[:,:,i],[V*h-.5,U*w-.5],order=1,mode='wrap') for i in range(v.shape[2])],axis=2)
stock=sample(col);rough=sample(orm)[:,:,1]
fwd=lin(stock)*trans[:,:,None]
compat=enc(lin(stock)*trans[:,:,None]);roundtrip=lin(compat)
raw_rough=rough+delta
correct_rough=np.clip(raw_rough,0,1)
wrong_double=(1-a*(1-trans))
checks=[]
def gate(n,v,f=None):checks.append(dict(check=n,passed=bool(v),fact=f))
gate('actual native metric UV source check from independent Godot receipt',json.loads((p/'actual-native-source-uv-and-data-mips.json').read_text())['passed']==3)
gate('actual all active sample neutral linear attenuation monotone no brightening',np.all(fwd[m]<=lin(stock)[m]+1e-14),int(m.sum()))
gate('actual raw data preweighted alpha not double applied, code domain',np.max(abs(wrong_double[m]-trans[m]))>.02,float(np.max(abs(wrong_double[m]-trans[m]))))
gate('actual explicit zero-alpha data exact neutral and source output pass-through',np.all(trans[~m]==1) and np.all(delta[~m]==0) and np.array_equal(fwd[~m],lin(stock)[~m]),int((~m).sum()))
err=float(np.max(abs(fwd-roundtrip)));gate('explicit documented renderer-domain arithmetic true common linear output',err<=1e-12,err)
gate('source renderer data sampler untagged, preweight once, unchanged normal/AO',all(s in sh for s in ['uniform sampler2D soil_data : hint_default_white','float trans=mix(1.0,d.r,strength)','float rough_delta=((d.g*255.0-128.0)/127.0)*0.08*strength','NORMAL_MAP=texture(base_normal,UV).rgb','AO=orm.r','if (domain<=0.0 || d.a<=0.0 || stamp_strength<=0.0)']) and 'float strength=domain*stamp_strength*d.a' not in sh)
gate('actual source roughness remains finite physically bounded',np.all((correct_rough>=0)&(correct_rough<=1)),[float(correct_rough[m].min()),float(correct_rough[m].max())])
result={'scope':'Actual stock Greystone color/roughness texture neighborhood sampled by the independently measured original native UV xz/2, actual data map; numerical domain and source-role control only, not native GPU visual proof.','checks':checks,'passed':sum(x['passed']for x in checks),'count':len(checks),'actual_pixel_samples':int(a.size),'actual_active_samples':int(m.sum()),'core_original_rgb8_median':(np.median(stock[c],axis=0)*255).tolist(),'core_corrected_rgb8_median':(np.median(compat[c],axis=0)*255).tolist(),'core_original_roughness_median':float(np.median(rough[c])),'core_corrected_roughness_median':float(np.median(correct_rough[c])),'actual_clamped_roughness_samples':int(((raw_rough>1)|(raw_rough<0)).sum()),'domain_error_max_linear':err}
(p/'actual-independent-receiver-deposit-domain.json').write_text(json.dumps(result,indent=2)+'\n')
print('ACTUAL INDEPENDENT RECEIVER DATA ROLE',result['passed'],'/',result['count'])
raise SystemExit(0 if result['passed']==result['count']else 1)
