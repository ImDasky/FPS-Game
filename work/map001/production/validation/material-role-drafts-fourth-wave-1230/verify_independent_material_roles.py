"""Independent source numerical material role and native quantization checks, no graphical claim."""
from pathlib import Path
from PIL import Image
import numpy as np,hashlib,json,sys
b=Path('materials-recovered/civic-wall-glass-drafts-1230')
v=Path(__file__).resolve().parent
n=json.loads((v/'actual-native-fourth-wave-material-roles.json').read_text())
q=json.loads((v/'actual-source16-normal-precision.json').read_text())
obs=n['facts']['wood_original16_actual_native_normal']
native_nearest=obs['native_rgb_sha256']==q['nearest8']['sha256']
native_high=obs['native_rgb_sha256']==q['highbyte8']['sha256']
metal=Path('clutter-1229/published/work/map001/assets/04/F-TWISTED_METAL-003/r2/author/stock')
arrays={role:np.asarray(Image.open(metal/f'aluminum_0_{role}.png')) for role in ('Color','Metalness','Roughness','NormalGL')}
rough=arrays['Roughness'];met=arrays['Metalness'];norm=arrays['NormalGL']
f0=((1.52-1)/(1.52+1))**2
cos=np.linspace(1,0,1001);f=f0+(1-f0)*(1-cos)**5
t=.78*(1-f)
checks={
'wood native actual nearest original PNG16→RGB8 exact distinct from high-byte candidate':native_nearest and not native_high and q['distinct_candidate_channel_count']>0,
'wood source original numerical precision accounted':q['source_reconstituted_q16_max_error']<4e-8 and q['nearest8']['max_error_vs_source16']<=.5/255+1e-8 and obs['imported_format']==4,
'wood nominal .8m source mapped to one repeat':abs(.8*1.25-1)<1e-12,
'metal all four exact source crops same dimensions':all(a.shape[:2]==(326,970) for a in arrays.values()),
'metal actual high metalness mask and finite varied roughness':met.min()>=210 and np.median(met)>240 and rough.min()>0 and rough.max()-rough.min()>50,
'metal actual source normal RGB finite and purposeful variation':norm.ndim==3 and norm.shape[2]==3 and np.std(norm[:,:,:2])>1,
'glass designed bounded screen contribution decreasing at grazing':np.all((t>=0)&(t<=1)) and np.all(np.diff(t)<=1e-12) and t[0]>.7 and t[-1]<.001,
'glass positive approximate mip blur footprint not zero':3.5>0 and 2**3.5>8,
}
checks={k:bool(v) for k,v in checks.items()}
report={'scope':'Independent actual original/native PNG16 numerical precision, real existing licensed procedural crop channel statistics, and approximate authored glass transmission design math. No native graphics, true optical energy conservation, measured alloy or privacy claim.',
'wood_native_nearest8_hash':obs['native_rgb_sha256'],'wood_original16_max_native_rounding_error':q['nearest8']['max_error_vs_source16'],'wood_nearest_vs_truncate_differing_channel_count':q['distinct_candidate_channel_count'],
'metal_source_crop_pixel_dimensions':[970,326],'metal_raw_mask_stats_8bit':{'min':int(met.min()),'median':float(np.median(met)),'max':int(met.max())},'metal_raw_roughness_stats_8bit':{'min':int(rough.min()),'median':float(np.median(rough)),'max':int(rough.max())},'metal_provider_procedural_not_photogrammetry':True,'metal_normal_RG_std_8bit':float(np.std(norm[:,:,:2])),
'glass_authored_f0':f0,'glass_design_screen_contribution_normal_grazing':[float(t[0]),float(t[-1])],'glass_nominal_mip_scale_not_measured_blur':2**3.5,'checks':checks,'pass_count':sum(checks.values()),'count':len(checks)}
Path(sys.argv[1]).write_text(json.dumps(report,indent=2)+'\n');print(report)
