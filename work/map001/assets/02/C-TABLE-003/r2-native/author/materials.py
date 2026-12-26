"""Sella original material authoring. Licensed photographic donor specified by exact authorized local ZIP.
No external download. Wood surface uses the original 1K field (not a generated grain). The endcut
and leather/brass/foot roles are original material studies, not labelled scans."""
from pathlib import Path
import sys,hashlib,zipfile,io,json
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1];A=R/'production/Map001/Props/C-TABLE-003';T=A/'textures';T.mkdir(exist_ok=True,parents=True)
Z=Path(sys.argv[1]);pin='f7acef43d30001538947b2e87aec41d0eaaa8c2696e40e5cce452ad1bbc40e92'
assert hashlib.sha256(Z.read_bytes()).hexdigest()==pin;z=zipfile.ZipFile(Z);ex={}
expected={'Color':'bd68ea79908d3c5d96fe6c2fb11d74aec5dd12b82051e1f33a2bfb8a07e923c2','NormalGL':'d9213b2897c705dc3a9d754efe76a248721286e7663497563ea3cdcdb2e1dad9','Roughness':'eb7eda8a72254bec750a355e4d06f1605eddc7bd6806c006d29f3a2a7799d555'}
for name,pinned in expected.items():
 data=z.read('Wood092_1K-PNG_'+name+'.png');assert hashlib.sha256(data).hexdigest()==pinned
 # Authoring source preserved in full in the cited archive. Original RGB samples (incl. data maps)
 # stay exact by using the source file. No RGB deflation/transfer trick for delivery.
 (T/('Wood092_'+name+'.png')).write_bytes(data);ex[name]=[pinned,len(data)]
size=256;Y,X=np.mgrid[0:size,0:size];u=(X+.5)/size;v=(Y+.5)/size
# Endcut has authored smooth growth rings and sparse physical-size vessel points. This is not reuse
# of face grain on an end. Only actual lengthwise-cut wood faces on the source are assigned here.
center=(1.18,-.22);r=np.hypot((u-center[0])*1.17,v-center[1])
phase=35*r+.17*np.sin((u*.8+v)*12)+.09*np.sin(v*15)
ring=(.5+.5*np.cos(phase*2*np.pi))**5
# spatially finite pores clustered mainly along earlywood, not undirected white grain.
pores=np.zeros((size,size));rng=np.random.default_rng(1939)
for _ in range(1470):
 x0,y0=rng.integers(1,size-1,size=2)
 if ring[y0,x0]<.24:continue
 pores[y0,x0]=.9;pores[y0,min(size-1,x0+1)]=.55
from scipy.ndimage import gaussian_filter
pores=gaussian_filter(pores,.51)
end=np.clip(np.array([149,91,52])[None,None,:]-(ring*13+pores*42)[:,:,None]*np.array([1,.90,.73]),0,255).astype('uint8')
Image.fromarray(end).save(T/'Sella_original_endcut.png',optimize=True)
# Three vertical role bands in native atlas, top=feet, middle=brass, bottom=leather.
N=384;W=256;y,x=np.mgrid[0:N,0:W];C=np.zeros((N,W,3),np.uint8);Rgh=np.zeros((N,W),np.uint8);metal=Rgh.copy();Nrm=np.zeros_like(C)
for i,kind in enumerate(['dark glides','worn satin brass rivet','oiled loop leather']):
 H=128;s=slice(i*H,(i+1)*H);xx=x[s];yy=y[s]-i*H
 if i==0:
  motif=.45*np.sin(xx*.36)*np.sin(yy*.17);base=np.array([47,49,46]);c=motif*.8;rough=.72+.025*motif;met=0;n=motif*.003
 elif i==1:
  motif=.51*np.sin(yy*.88+xx*.013)+.33*np.sin(yy*.33+.37*np.sin(xx*.022));base=np.array([163,143,104]);c=motif*2.0;rough=.365+motif*.042;met=.91;n=motif*.0029
 else:
  # Irregular crossing lines from directed leather folds: finite meandering creases, not noise.
  motif=np.zeros_like(xx,dtype=float)
  for j in range(-2,22):
   curve=6.9*j+4.7*np.sin(xx*.018+1.71*j)+1.9*np.sin(xx*.043+.87*j);weight=.32+.55*np.sin(.55*j+.3)**2
   motif+=weight*np.exp(-((yy-curve)/.85)**2)
  for j in range(-5,30):
   curve=11.4*j+yy*.31+3.3*np.sin(yy*.073+j*1.53);motif+=.34*np.exp(-((xx-curve)/1.15)**2)
  base=np.array([81,53,38]);soft=.5*np.sin(np.pi*xx/256)*np.sin(np.pi*yy/128)
  c=-motif*4+soft*5;rough=.49+.048*motif-.037*soft;met=0;n=-motif*.018
 C[s]=(base[None,None,:]+c[:,:,None]*np.array([1,.91,.84])).clip(0,255).astype('uint8');Rgh[s]=np.round(np.clip(rough,0,1)*255);metal[s]=int(round(met*255))
 dy,dx=np.gradient(n);vec=np.stack([-dx,dy,np.ones_like(dx)],2);vec/=np.linalg.norm(vec,axis=2)[:,:,None];Nrm[s]=np.round(127.5+127.5*vec).astype('uint8')
for name,a in [('BaseColor',C),('Roughness',Rgh),('Metallic',metal),('NormalGL',Nrm)]:Image.fromarray(a).save(T/f'Sella_fittings_{name}.png',optimize=True)
(R/'proof/donor-and-roles.json').write_text(json.dumps({'wood_face_source':'ambientCG Wood092 – Surface Photogrammetry, CC0, https://ambientcg.com/view?id=Wood092; nominal field 0.80m; no species claim','original_archive_sha256':pin,'material_images_exact':ex,'endcut':'Original curved growth bands/vessel field, not a scan; only put on true cut ends; never claim these are the scanned physical log ends.','fittings':'Original closed game-art profiles, original leather/metal/glide color roughness normal and metal atlas. No real equipment functionality or vendor artwork.'},indent=2)+'\n')
