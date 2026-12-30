# Independent source reconstruction and actual receiver sampled shader arithmetic. No graphical/native pixel claim.
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
from scipy.ndimage import gaussian_filter,label,binary_closing,distance_transform_edt
p=Path(__file__).resolve().parent;r=p.parents[4];s=r/'work/map001/assets/04/F-TWISTED_METAL-004/r2/author/stock';n=r/'work/map001/assets/03/L-RUST_STAIN-002/draft01/native';t=r/'work/map001/assets/03/K-CONCRETE-007/r1/production'
auth=json.loads((p/'actual-ochre-contact-source.json').read_text());nat=json.loads((p/'actual-native-ochre-contact.json').read_text())
load=lambda p:np.asarray(Image.open(p))
d=load(n/'TEX_OchreContactPatina_LinearRatioMask.png');rd=load(n/'TEX_OchreContactPatina_RoughnessDelta.png')
c=load(s/'face0_diff.png')/255.;rgh=load(s/'face0_rough.png')/65535.
checks=[]
def gate(k,v,d=None):checks.append({'check':k,'pass':bool(v),'observed':d})
def lin(v):return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def gamma(v):return np.where(v<=.0031308,12.92*v,1.055*np.maximum(v,0)**(1/2.4)-.055)
def ss(v):q=np.clip(v,0,1);return q*q*(3-2*q)
lum=c@[.2126,.7152,.0722];chrom=(c[:,:,0]-c[:,:,2])/np.maximum(c[:,:,0]+c[:,:,2],.01)
dark=1-lum/gaussian_filter(lum,8);warm=chrom-gaussian_filter(chrom,8)
lab,count=label(binary_closing((dark>.12)&(warm>.012),iterations=1),np.ones((3,3)))
# Independent locate by source bbox witness, not source producer component count ID.
nc=np.bincount(lab[158:258,503:651].ravel());nc[0]=0;k=int(nc.argmax());m=lab==k
y,x=np.where(m)
gate('actual independent original source component bbox and pixel count',int(m.sum())==4264 and (x.min(),y.min(),x.max(),y.max())==(503,158,650,257))
distance=distance_transform_edt(~m);alpha=ss((5.5-distance)/5.5)*ss((dark-.08)/.30)*ss((warm+.005)/.075)
l=lin(c);ratio=np.clip(l/np.maximum(gaussian_filter(l,(8,8,0)),1e-9),0,1)
q=1-(1-ratio)*alpha[...,None]
rough_delta=(rgh-gaussian_filter(rgh,8))*alpha
sel=(slice(136,280),slice(480,674))
d0=np.dstack([np.round(q[sel]*255),np.where(distance[sel]<=5.5,255,0)]).astype(np.uint8)
r0=np.round(128+rough_delta[sel]*255).astype(np.uint8)
gate('independent true source spatial RGB absorption and roughness data exact every 27936 pixel center',np.array_equal(d0,d) and np.array_equal(r0,rd),[hashlib.sha256(d.tobytes()).hexdigest(),hashlib.sha256(rd.tobytes()).hexdigest()])
gate('actual source measured zero-coded channel retained, uncapped full strength is real black-channel risk',int(d[:,:,:3].min())==0,int((d[:,:,:3]==0).sum()))
# Actual exact source receiver texture sampled at intended original metric UV coordinates.
uv=(np.stack(np.meshgrid((np.arange(194)+.5)/194,(np.arange(144)+.5)/144),-1)-.5)*np.array([.033154296875,.024609375])/2.1023159+np.array([.42,.21])
def sample(k):
 a=load(t/k)/255.;uvp=uv*np.array(a.shape[:2][::-1])-.5
 x=np.floor(uvp[:,:,0]).astype(int);y=np.floor(uvp[:,:,1]).astype(int);fx=(uvp[:,:,0]-x)[:,:,None];fy=(uvp[:,:,1]-y)[:,:,None]
 return (1-fy)*((1-fx)*a[y,x]+fx*a[y,x+1])+fy*((1-fx)*a[y+1,x]+fx*a[y+1,x+1])
stock=sample('TEX_Tavernell_CastPanelAlbedo.jpg')[:,:,:3];orm=sample('TEX_Tavernell_ORM.png')[:,:,:3]
base=lin(stock);coverage=d[:,:,3]>0;raw=d[:,:,:3]/255;delta=(rd.astype(float)-128)/255.
def apply(strength,on=True,guard=True):
 z=np.clip(strength,0,.8) if guard else np.clip(strength,0,1)
 a=coverage & on & (z>0)
 amount=1+(raw-1)*z
 f=np.where(a[...,None],base*amount,base)
 compat=np.where(a[...,None],gamma(base*amount),stock)
 rough=np.where(a,np.clip(orm[:,:,1]+delta*z,0,1),orm[:,:,1])
 return f,compat,rough,amount
f,b,rough,amount=apply(.8);wrong,wrong_b,_,wrong_ratio=apply(1,guard=False)
gate('actual capped default keeps all source channel ratios at least .2, unguarded original counterexample zero retained',amount.min()>=.2-1e-12 and wrong_ratio.min()==0 and np.any(wrong< f-1e-8),[float(amount.min()),float(wrong_ratio.min())])
gate('actual same sampled stock forward/compat numeric domain parity and no brighten',float(np.max(abs(lin(b)-f)))<1e-12 and np.all(f<=base+1e-12),float(np.max(abs(lin(b)-f))))
gate('actual original receiver samples outside support unchanged exactly',np.array_equal(b[~coverage],stock[~coverage]) and np.array_equal(rough[~coverage],orm[:,:,1][~coverage]))
for strength,on in [(0,True),(-1,True),(1,False)]:
 f0,b0,r0,q0=apply(strength,on)
 gate('actual disabled/outside-domain source stock exact '+str((strength,on)),np.array_equal(b0,stock) and np.array_equal(r0,orm[:,:,1]))
f9,b9,r9,_=apply(9)
gate('actual excessive transfer parameter clamp same as selected default',np.array_equal(b9,b) and np.array_equal(r9,rough))
gate('native real data/mips and original local UV probes both LODs verified',nat['passed']==nat['total'] and all(x['actual_samples_hit']==81 for x in nat['actual_native_metrics']))
gate('actual spatial relative colour/roughness nonuniform and original stock remains visible',np.std((amount[:,:,0]-amount[:,:,2])[coverage])>.03 and np.any(rough[coverage]!=orm[:,:,1][coverage]),[float(np.std((amount[:,:,0]-amount[:,:,2])[coverage])),float((rough-orm[:,:,1])[coverage].min()),float((rough-orm[:,:,1])[coverage].max())])
sh=(n/'SH_OchreContactPatina_RegisteredReceiver.gdshader').read_text()
gate('actual shader explicit source-role arithmetic matches independent tests and base normal/AO retained',all(q in sh for q in ['clamp(transfer_strength,0.0,0.8)','mix(vec3(1.0),d.rgb,s)','OUTPUT_IS_SRGB','NORMAL_MAP=texture(base_normal,UV).rgb','AO=orm.r','if(domain*d.a>0.0 && s>0.0)']))
report={'scope':'Independent source actual pixel reconstruction and exact native source sampled receiver numerical controls. No actual GPU, visual, material chemical or contact diagnosis.','checks':checks,'passed':sum(x['pass']for x in checks),'total':len(checks),'raw_zero_source_channel_count':int((d[:,:,:3]==0).sum()),'actual_min_effective_default_ratio':float(amount.min()),'actual_default_rough_delta_min_max':[float((rough-orm[:,:,1]).min()),float((rough-orm[:,:,1]).max())],'actual_active_pixels':int(coverage.sum())}
(p/'actual-independent-ochre-contact.json').write_text(json.dumps(report,indent=2)+'\n')
print('INDEPENDENT',report['passed'],report['total'],report['raw_zero_source_channel_count'],report['actual_min_effective_default_ratio'],report['actual_default_rough_delta_min_max'])
for c in checks:
 if not c['pass']:print(c)
raise SystemExit(0 if report['passed']==report['total']else 1)
