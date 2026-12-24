"""Original authored micro-skin for a fictional cast-metal prop.
RGB stores measurable relief, micro-roughness and sheltered oxidation tendency.
It is not a photograph, donor scan, or replacement for modelled apertures.
Grid is periodic in both directions; coordinates span a 51.2mm square.
"""
from pathlib import Path
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]; size=256
rng=np.random.default_rng(711042)
yy,xx=np.mgrid[:size,:size].astype(float);x=(xx+.5)/size; y=(yy+.5)/size
# Two smooth directional cooling bands, then shallow clipped-crown islands.
# Values use real metres before quantising the final relief channel.
height=np.zeros_like(x)+.000004*np.cos(2*np.pi*(2*x+y))*np.sin(2*np.pi*(x-3*y))
rough=np.zeros_like(x)+.52;oxide=np.zeros_like(x)+.13
wrap=lambda w:(w+.5)%1-.5
def elliptical(cx,cy,rx,ry,theta):
    dx=wrap(x-cx);dy=wrap(y-cy);co=np.cos(theta);si=np.sin(theta)
    return (co*dx+si*dy)**2/rx**2+(-si*dx+co*dy)**2/ry**2
for i in range(48):
    k=elliptical(rng.random(),rng.random(),rng.uniform(.015,.049),rng.uniform(.009,.033),rng.uniform(0,6.283))
    cap=np.maximum(0.,1-k)**2
    height+=.000012*cap;rough-=.082*cap
# Three quiet broad cooled regions govern pore placement and oxide probability;
# fine material features are not white noise scattered over the whole asset.
bias=.52+.29*np.sin(2*np.pi*(x+1.4*np.sin(2*np.pi*y)*.13))+.18*np.cos(2*np.pi*(2*y-x))
rough+=.16*(bias-.5);oxide+=.21*bias
for i in range(380):
    cx,cy=rng.random(2)
    if rng.random()>.22+.83*bias[int(cy*size)%size,int(cx*size)%size]:continue
    rx=rng.uniform(.0041,.0145)
    q=elliptical(cx,cy,rx,rx*rng.uniform(.52,.99),rng.uniform(0,6.283))
    pit=np.maximum(0.,1-q)**1.65
    lip=np.exp(-((np.sqrt(q)-1.02)/.22)**2)
    height-=rng.uniform(.000034,.000105)*pit
    height+=.000009*lip
    rough+=.22*pit-.06*lip;oxide+=.45*pit
# Real relief encoding: [0,1] maps to [-126µm,+44µm].
ch=np.stack([(height+.000126)/.000170,rough,oxide],axis=-1)
Image.fromarray(np.uint8(np.clip(ch,0,1)*255+.5)).save(root/'source/CastSkin_51mm.png',optimize=True)
