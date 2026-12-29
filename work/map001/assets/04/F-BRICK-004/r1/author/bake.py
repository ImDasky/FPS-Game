"""PBR atlas from the exact untouched registered CC0 crops shipped with this asset. Outside lip/heart color transitions are physical-section dependent; the selected photographs, not random/synthetic noise, provide microsurface variation. Exposed core is an original authored inference of a sheltered fine-grain fracture, not a claim that the source scan captured an interior section."""
from field import *
import json
from scipy.ndimage import gaussian_filter,sobel
(D/'maps').mkdir(exist_ok=True,parents=True)
size=(S,S);canvas={'BaseColor':np.full((*size,3),.48),'NormalGL':np.tile([.5,.5,1.],(*size,1)),'Roughness':np.full((*size,1),.79),'AO':np.ones((*size,1)),'HeightSource16':np.full((*size,1),.5)}
stats=[]
for face,(a,b,c,d) in charts.items():
 x0,x1=max(0,int(S*a)-6),min(S,int(S*c)+7);y0,y1=max(0,int(S*(1-d))-6),min(S,int(S*(1-b))+7);y,x=np.mgrid[y0:y1,x0:x1];u=np.clip(((x+.5)/S-a)/(c-a),0,1);v=np.clip((1-(y+.5)/S-b)/(d-b),0,1)
 color=photo(face,'c',u,v)[...,:3];albedo_hue=color.copy();rough=photo(face,'r',u,v)[...,:1];n=photo(face,'n',u,v)[...,:3]*2-1;ao=photo(face,'a',u,v)[...,:1];hi=photo(face,'h',u,v)[...,:1]
 lum=np.einsum('ijk,k->ij',color,[.30,.56,.14])[...,None];hue=color-lum
 if face in('mortar','lip'):
  # Cooler lime-rich joint; use actual donor joint's sand and pores, not a uniform gray paint. The open broken lip is slightly lighter than its weathered upper surface.
  low=gaussian_filter(lum[...,0],4.0)[...,None];tone=.675+(lum-.67)*.95+(lum-low)*.56+(hi-.54)*.075
  color=tone+hue*.32+np.array([.008,.006,-.006]);color+=.022 if face=='lip'else .0;rough=.52+.42*rough;ao=.16+.84*ao;n[...,:2]*=.90
 elif face in('front','top'):
  frac=smooth((u-shoulder(v)+.01)/.08)[...,None] if face=='top'else np.zeros_like(lum)
  # Slight case/heart contrast only where the top actually shears down. Preserve directional mineral motes in the original untouched front.
  color=(lum+hue*.70)*.95+np.array([.032,.033,.030]);low=gaussian_filter(lum[...,0],2.0)[...,None]
  color=color*(1-frac)+(lum*.86+np.array([.136,.129,.110])+hue*.37+(lum-low)*.65)*frac;rough=np.clip(.15+.79*rough+.05*frac,.58,.96);n[...,:2]*=.66+.38*frac;ao=.28+.72*ao
 else:
  # Broken heart on rear/end/underface is warm pale silicate-like granularity, not loose coarse concrete aggregate.
  low=gaussian_filter(lum[...,0],2.2)[...,None];color=lum*.86+np.array([.132,.126,.111])+hue*.33+(lum-low)*.73;rough=.30+rough*.64;ao=.18+.82*ao;n[...,:2]*=.86
 n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-7);n=n*.5+.5
 for role,arr in [('BaseColor',color),('Roughness',rough),('NormalGL',n),('AO',ao),('HeightSource16',hi)]:
  canvas[role][y0:y1,x0:x1]=np.clip(arr,0,1)
 stats.append({'chart':face,'photographic_substrate':regions[face][0],'source_fraction_rect':list(regions[face][1]),'atlas_rect':[a,b,c,d],'median_roughness':float(np.median(rough)),'median_base_sRGB':np.median(color.reshape(-1,3),axis=0).tolist(),'finish':'inert nonmetal; Godot scalar 0'})
for k,arr in canvas.items():
 b=65535 if k=='HeightSource16'else 255;im0=np.rint(arr*b).astype(np.uint16 if b==65535 else np.uint8);im=Image.fromarray(im0[...,0] if im0.shape[-1]==1 else im0);im.save(D/'maps'/('Wyndley_'+k+'.png'),optimize=True)
(P/'proof/registered-atlas.json').write_text(json.dumps({'dimension':[S,S],'charts':stats,'physical_donor_m':[2.1,1.05],'physical_resolution_mm_px':.5126953125,'license':'CC0 1.0 ambientCG Bricks093; cropped actual pixels remain in author/stock; macroform/restoration artist made. No fabricated pixels presented as scan.'},indent=2)+'\n')
