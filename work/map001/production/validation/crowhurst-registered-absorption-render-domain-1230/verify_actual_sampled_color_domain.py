# Actual registered source donor and actual receiver texture samples, numeric-only.
import json,hashlib,numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import map_coordinates
p=Path(__file__).resolve().parent
host=p.parents[4]
root=host/'work/map001/assets/03'
old=root/'L-RUST_STAIN-001/r11/production'
new=root/'L-RUST_STAIN-001/r12/production'
ref=json.loads((root/'L-RUST_STAIN-001/r11/evidence/actual-measured-absorption-reference.json').read_text())
source=np.array(Image.open(root/'L-RUST_STAIN-001/r1/production/TEX_Crowhurst_ActualOchreStreak_AlbedoAlpha.png')).astype(float)/255
def lin(v):return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def enc(v):return np.where(v<=.0031308,12.92*v,1.055*np.maximum(v,0)**(1/2.4)-.055)
alpha=source[...,3]
mask=alpha>0
core=alpha>.8
ref_rgb=np.array(ref['clean_reference_linear_RGB'])
r=lin(source[0,0,:3])/ref_rgb
legacy=source[0,0,:3]/ref_rgb
checks=[]
def gate(n,c,f=None):checks.append(dict(check=n,passed=bool(c),fact=f))
gate('actual entire donor RGB constant and alpha identity',np.all(source[:,:,:3]==source[0,0,:3]) and mask.sum()==1343 and core.sum()==127,[int(mask.sum()),int(core.sum())])
gate('exact prior measured linear ratio = actual source RGB8 and clean reference',np.max(abs(r-np.asarray(ref['actual_linear_attenuation_ratio'])))<=1e-12,r.tolist())
gate('old hypothetical encoded-source reference wrong all active components brighten',np.all(legacy>2) and np.all(r<1),legacy.tolist())
olds=(old/'SH_Crowhurst_RegisteredAbsorption.gdshader').read_text();news=(new/'SH_Crowhurst_RegisteredAbsorption.gdshader').read_text()
gate('old stamp geometry anchor and mask unchanged source arithmetic',olds.split('void fragment() {')[1].split('    vec3 measured_ratio')[0]==news.split('void fragment() {')[1].split('    // Exact actual donor')[0])
gate('old roughness/normal/AO/specular shader roles unchanged exact',olds.split('    ROUGHNESS=')[1]==news.split('    ROUGHNESS=')[1])
gate('actual corrected shader uses output domain branch and zero-alpha bypass',all(w in news for w in ['else if (OUTPUT_IS_SRGB)','ALBEDO=encode_srgb(decode_srgb(stock)*amount)','ALBEDO=stock*amount','if (a<=0.0)']))
gate('actual receiver fixture source bytes exact old and new',all((old/n).read_bytes()==(new/n).read_bytes() for n in ['PF_Crowhurst_TavernellReceiver.tscn','PF_Crowhurst_Concrete040Receiver.tscn']))
obs={}
for name,path,center,period in [('Tavernell',root/'K-CONCRETE-007/r1/production/TEX_Tavernell_CastPanelAlbedo.jpg',(.32,.278),2.1023159),('Concrete040',root/'K-CONCRETE-001/revision/production/textures/TEX_URB_Concrete_Cast_001_BaseColor.png',(.52,.37),1.4)]:
 pix=np.array(Image.open(path).convert('RGB')).astype(float)/255
 h,w=pix.shape[:2]
 gy,gx=np.mgrid[0:111,0:98]
 ux=center[0]+((gx+.5)/98-.5)*.100599101/period
 vy=center[1]+((gy+.5)/111-.5)*.113943879/period
 # Independently sampled actual original receiver texture pixel neighborhood, not GPU pixel readback.
 enc_stock=np.stack([map_coordinates(pix[:,:,i],[vy*h-.5,ux*w-.5],order=1,mode='wrap') for i in range(3)],axis=2)
 # To test equivalent color-domain arithmetic, both start from an equal decoded color.
 stock=lin(enc_stock);amt=1-alpha[:,:,None]+alpha[:,:,None]*r
 fwd=stock*amt;compat=enc(lin(enc_stock)*amt);decoded=lin(compat)
 legacy_enc=np.clip(enc_stock*(1-alpha[:,:,None]+alpha[:,:,None]*legacy),0,1)
 error=float(abs(fwd-decoded).max())
 gate(name+' equivalent explicit color-domain result numeric decoded error <=1e-12',error<=1e-12,error)
 gate(name+' physically measured result attenuates all active stock channels',bool(np.all(fwd[mask]<=stock[mask]+1e-14)),int(mask.sum()))
 gate(name+' zero alpha source exact before conversion branch',bool(np.array_equal(fwd[~mask],stock[~mask])),int((~mask).sum()))
 gate(name+' independent old hypothetical encoded case brightens all core channels',bool(np.all(legacy_enc[core]>enc_stock[core])),int(core.sum()))
 obs[name]={'actual_sample_count':int(alpha.size),'actual_active_samples':int(mask.sum()),'source_RGB8_resolution':[w,h],'core_original_rgb8_median':(np.median(enc_stock[core],axis=0)*255).tolist(),'core_corrected_rgb8_median':(np.median(compat[core],axis=0)*255).tolist(),'core_wrong_legacy_encoded_rgb8_median':(np.median(legacy_enc[core],axis=0)*255).tolist(),'domain_error_max_linear':error}
result={'scope':'Independent script uses actual registered donor and actual original receiver texture neighborhood; numerical color-domain arithmetic only (not GPU pixel/visual proof).','checks':checks,'observations':obs,'pass_count':sum(x['passed'] for x in checks),'count':len(checks)}
(p/'actual-independent-registered-color-domain.json').write_text(json.dumps(result,indent=2)+'\n')
print('ACTUAL SOURCE DOMAIN',result['pass_count'],'/',result['count'],obs)
for c in checks:
 if not c['passed']:print(c)
raise SystemExit(0 if result['pass_count']==result['count'] else 1)
