"""Original restrained lead-free-looking glaze, raw ceramic heel, brushed exterior fittings and recessed decorative face for Fen lavatory art. No scans/borrowed photographs."""
from pathlib import Path
import numpy as np
from PIL import Image
base=Path(__file__).resolve().parents[1];dst=base/'project/Map001/Props/C-BATHROOM_FIXTURE-001/textures'
W,H=1536,1024;yy,xx=np.mgrid[:H,:W];u=(xx+.5)/W;v=1-(yy+.5)/H
bowl=u<.603;glaze=(u>=.603)&(u<.687);raw=(u>=.687)&(u<.772);inner=(u>=.772)&(u<.804);metal=(u>=.804)&(u<.907);waste=(u>=.907)&(u<.955);seal=(u>=.955)&(u<.979);face=u>=.979
rgb=np.zeros((H,W,3));rough=np.zeros((H,W));height=np.zeros((H,W));du=np.ones((H,W));dv=np.ones((H,W));met=np.zeros((H,W))
for role,tone,r in [(bowl,[208,214,205],52.),(glaze,[207,213,204],56.),(raw,[171,159,136],174.),(inner,[158,165,152],102.),(metal,[192,191,181],68.),(waste,[187,185,175],79.),(seal,[44,46,42],153.),(face,[73,74,66],154.)]:
 rgb[role]=tone;rough[role]=r
met[metal|waste]=255.
# Linked, soft sub-millimetric firing relief. This does not stand in for the modelled rim,
# bowl, overflow or drain geometry. The bowl is a clean intact glazed fixture, not chipped.
X=(u-.011)/.587*510-255.;Z=(v-.025)/.95*380.
def fired(mask,A,B,sx,sz,amp):
 p=(.43*np.cos(2*np.pi*(A/.98+.12*np.sin(B/1.69)))*
    np.cos(2*np.pi*B/1.18)+.27*np.cos(2*np.pi*(A/1.82+B/2.17)+.9*np.cos(B/6.37))+
    .2*np.cos(2*np.pi*(A/2.96-B/2.54))+.1*np.cos(2*np.pi*A/4.05))
 height[mask]=amp*p[mask];du[mask]=sx;dv[mask]=sz;rough[mask]+=(1.9*p)[mask]
fired(bowl,X,Z,510/(.587*W),380/(.95*H),.0081)
fired(glaze,(u-.61)/.075*377,(v-.025)/.95*280,377/(.075*W),280/(.95*H),.006)
# Three loose, incomplete, extremely slight mineral traces at the observed real low point and
# one softly rubbed reach zone by the rim; neither should make a maintained sink look filthy.
dx=X+28.5;dz=Z-159.5;rad=np.hypot(dx,dz);ang=np.arctan2(dz,dx)
trace=np.zeros((H,W))
for rr,a,w in [(27.15,.45,.65),(29.40,-1.73,.51),(33.1,2.5,.41)]:
 gate=np.exp((np.cos(ang-a)-1)*4.1);bend=.50*np.sin(ang*2.4+a)+.19*np.cos(ang*6.9)
 trace+=gate*np.exp(-((rad-rr-bend)/w)**2)
trace*=bowl;rim=np.exp(-((X-90)/48.)**2-((Z-322)/15.)**2)*bowl
rough+=trace*22-rim*3.3
for k,d in enumerate([4.1,3.3,1.3]):rgb[:,:,k]+=trace*d
# The molded raw pad/underheel is rougher, warmer and has small open body pores. Spatially bounded
# structured pores, not indiscriminate speckle or fake wear over all glazed faces.
A=(u-.691)/.079*320;B=(v-.025)/.95*285
def bumps(A,B):
 row=np.floor(B/2.75);aw=A/2.78+.35*np.sin(row*2.17);col=np.floor(aw)
 ax=(aw%1)-.46-.12*np.sin(col*.89+row*1.79);by=(B/2.75%1)-.49-.10*np.sin(col*.99-row*2.01)
 return np.exp(-(ax**2/.016+by**2/.022))*(.46+.54*(.5+.5*np.cos(col*2.11+row*1.87)))
rh=bumps(A,B)*raw;height-=rh*.10;du[raw]=320/(.079*W);dv[raw]=285/(.95*H);rough+=rh*8
for k,c in enumerate([8.2,7.8,6.4]):rgb[:,:,k]-=rh*c
# Quiet lengthwise fine-satin return on the spout; die-cast broad faces are not mirror chrome.
S=(u-.809)/.092*50.;T=(v-.026)/.948*94.
lay=.57*np.sin(2*np.pi*(S/.72+.035*np.sin(T/13.7)))+.29*np.sin(2*np.pi*S/1.13+.17*np.sin(T/4.7))+.14*np.sin(2*np.pi*S/2.8)
rough+=metal*(lay*7.5+2*np.cos(T*.13));height+=metal*lay*.004;du[metal]=50/(.092*W);dv[metal]=94/(.948*H)
for k,c in enumerate([2.4,2.3,2.0]):rgb[:,:,k]+=metal*lay*c
# Waste ring has a different process/finish: interrupted circumferential marks and a small amount
# of localized anaemic mineral scale at its outside lip, never black albedo pretending to be holes.
U=(u-.914)/.038*52-26;V=(v-.026)/.948*52-26;rr=np.hypot(U,V);a=np.arctan2(V,U);turn=np.cos(2*np.pi*(rr/.73+.08*np.sin(a*3.12)))
mark=waste*(.52+.48*np.cos(a-.56))*np.exp(-((rr-22.45)/.73)**2)
rough+=waste*turn*6.1+mark*13.;height+=waste*turn*.0038;du[waste]=52/(.038*W);dv[waste]=52/(.948*H)
for k,c in enumerate([3.1,3.2,2.9]):rgb[:,:,k]+=waste*turn*c+mark*2
# Actual inset outlet face is a neutral passive ornament; no operating ports or plumbing internals.
ny,nx=np.gradient(height);vec=np.stack([-nx/du,ny/dv,np.ones_like(height)],axis=-1);vec/=np.linalg.norm(vec,axis=-1,keepdims=True)
for name,arr in [('BaseColor',rgb),('Roughness',rough),('Metallic',met),('NormalGL',(vec+1)*127.5)]:
 Image.fromarray(np.clip(arr.round(),0,255).astype('uint8')).save(dst/('FenBasin_'+name+'.png'),optimize=True)
