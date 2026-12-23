"""Single bounded original authored finish revision from exact G167 seed; raw visual game geometry unchanged."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
p=Path(__file__).resolve().parents[1];o=p/'production/metal-review';N=1024
def interp(grid):
 at=np.linspace(0.,grid.shape[0],N,endpoint=False);a=np.floor(at).astype(int);f=at-a;f=f*f*(3-2*f);h=(1-f[:,None])*grid[a]+f[:,None]*grid[(a+1)%len(grid)];return h[:,a]*(1-f)[None,:]+h[:,(a+1)%len(grid)]*f[None,:]
def smooth(x,l,h):v=np.clip((x-l)/(h-l),0,1);return v*v*(3-2*v)
def mix(a,b,t):return np.asarray(a)[None,None,:]*(1-t[:,:,None])+np.asarray(b)[None,None,:]*t[:,:,None]
def enc(x):return np.where(x<=.0031308,12.92*x,1.055*np.power(x,1/2.4)-.055)
rng=np.random.default_rng(16722);f0,f1,f2,f3=[interp(rng.random((x,x))) for x in [7,54,223,459]];grain=rng.random((N,N));rust=smooth(.62*f0+.26*f1+.12*f2,.54,.79)*.86;cast=.68*np.clip(.57*f1+.36*f2+.07*f3,.13,.85)+.28*f0
# Restrained original iron response: old orange stain saturation reduced; separate oxide coverage lowers metal reflectance. No new noise or amplified displacement.
body=mix((.081,.088,.092),(.147,.102,.078),rust*.72)*(.82+.27*cast[:,:,None]);lug=mix((.17,.184,.19),(.215,.15,.112),rust*.30)*(.87+.22*cast[:,:,None]);oxide=smooth(rust,.15,.74);metal=.88-.75*oxide;wear_m=.93-.50*smooth(rust,.30,.78);br=.68+.155*oxide+.085*f1+.04*(f3-.5);lr=.51+.13*oxide+.095*f1+.04*(grain-.5)
files={'body-base':enc(body),'body-roughness':br,'body-metallic':metal,'lug-base':enc(lug),'lug-roughness':lr,'lug-metallic':wear_m}
for name,a in files.items():
 if a.ndim==2:a=np.repeat(a[...,None],3,axis=2)
 Image.fromarray(np.uint8(np.rint(np.clip(a,0,1)*255))).save(o/(name+'.png'))
# Existing source normal retained exactly, not exaggerated. Native original metal source raw untouched.
normal=next(p.glob('production/G167-Original-Metal_iron-grain-normal.png'));import shutil;shutil.copy2(normal,o/'original-grain-normal.png')
(p/'evidence/metal-response.json').write_text(json.dumps({'source':'exact original G167 authored synthetic seed16722 and original grain normal, no third-party scan or claimed cast alloy','new_body_bare_metal_median':float(np.median(metal[oxide<.1])),'oxidized_coverage_fraction':float(np.mean(oxide>.5)),'body_roughness_q05_50_95':np.quantile(br,[.05,.5,.95]).tolist(),'metal_range':[float(metal.min()),float(metal.max())],'new_lug_roughness_q05_50_95':np.quantile(lr,[.05,.5,.95]).tolist(),'files':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in o.glob('*.png')},'scope':'bounded source finish only, raw cap/ring/host geometry unchanged, actual matched visuals needed, no game or real manufacturing'},indent=2))
