"""Passing synthetic stub for checking propagation only. No actual releases."""
import json,numpy as np
from PIL import Image
from quality import digest
def contract():
    return dict(profile='fixture',basis='reset every run',family='concrete',tier='test',platform='test',renderer='test',rig='T',receiver='test',uv='v+',exposure_id='fixed',rgb_max=.005,data_max=.002,normal_deg=.5,angular_abs=.05,mip_abs=.1,shimmer_max=.2,gpu_ms=.7,resident_mib=15,owners={'paste':0,'stone':0},fit=['a','b'],held_out=['c'],normal_convention='+Y',packing='film-r-m',color='sRGB')
def surface():
    a=np.zeros((12,12),dtype='f')
    v=np.stack([a,a,a+1],axis=2)
    return dict(base=v*0,roughness=a+128/255,metallic=a,film=a,normal=v,labels=np.array(['paste','stone']),weights=np.stack([a+1,a],2),allowed=a==0,absorbed=a,film_allowed=a==0)
def mips():
    return dict(space='scene_linear',levels=[1,2],phases=[0,.5],runs=[dict(level=l,phase=a,peak_error=.04,shimmer=.1,leaks=0)for l in (1,2)for a in (0,.5)])
def angular():
    return dict(rig='T',exposure_id='fixed',space='scene_linear',samples=[dict(id=i,angle_deg=a,reference=[.4,.2,.1],observed=[.39,.2,.1]) for i,a in zip('abc',[0,42,70])])
def write_test(obj,label,p,fs):
    def prior(st,k):return obj.r['concrete.'+st]['files'][k]['sha256']
    def dump(x):p.write_text(json.dumps(x))
    if label=='contract':dump(dict(contract(),form_sha256=prior('form','depth')))
    elif label in ['signal','readback']:
        with p.open('wb') as fp:np.savez(fp,**surface())
    elif label=='series':dump(angular())
    elif label=='angular':dump(dict(angular(),signal_sha256=prior('r_mix','signal')))
    elif label in ['candidate_frame','rejected_frame']:
        Image.fromarray(np.arange(100,dtype='uint8').reshape(10,10)*(1+(label=='rejected_frame'))).save(p,'PNG')
    elif label=='pyramid':dump(mips())
    elif label in ('base_png','normal_png','pack_png'):
        im=Image.new('RGB',(12,12),{'base_png':(0,0,0),'normal_png':(128,128,255),'pack_png':(0,128,0)}[label]);im.save(p,'PNG')
    elif label=='bundle':
        linked={'base_png':'sRGB','normal_png':'linear +Y','pack_png':'linear film-r-m'}
        dump(dict({k:dict(encoding=v,sha256=fs[k]['sha256'])for k,v in linked.items()},signal_sha256=prior('r_mix','signal')))
    elif label=='runtime':dump(dict(angular(),build='sim',renderer='test',platform='test',tier='test',gpu_ms=.6,resident_mib=14,mips=mips(),signal_sha256=prior('r_mix','signal'),bundle_sha256=prior('r_pack','bundle'),readback_sha256=fs['readback']['sha256']))
    else:return False
    return True
