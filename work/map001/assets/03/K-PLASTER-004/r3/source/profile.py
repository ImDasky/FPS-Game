"""Leda, dimensions in millimetres. Distinct physical release state, not a single-valued wall height map."""
import numpy as np
from scipy.interpolate import PchipInterpolator
W,H=192.,144.;C=np.array([103.,78.]);TWOPI=2*np.pi
# Angle and distances to a hand-traced tear boundary around a former local release site.
# jagged brittle lower rim; longer, calmer fracture along the old top coating.
kn=np.array([[0,27],[6,30],[12,29],[19,33],[23,30.6],[32,27],[39,26.6],[43,24.9],[50,24.4],[58,25.7],[66,23.6],[72,23.3],[80,20],[91,17.8],[101,19.6],[107,19.2],[113,17.7],[120,20.4],[127,20.8],[137,23.8],[143,23.2],[151,28.3],[163,30.8],[170,34.],[177,34.6],[184,37.6],[190,36.1],[196,37],[203,32.8],[212,30.1],[217,26.7],[224,27.4],[232,25.7],[240,26.5],[248,25.4],[254,21.8],[261,22.1],[271,21.8],[278,24.0],[286,21.9],[292,22.3],[299,20.3],[307,22.7],[314,24.9],[324,22.9],[332,24.4],[340,26.4],[350,24.8],[360,27.]])
f=PchipInterpolator(np.r_[kn[-5:-1,0]-360,kn[:,0],kn[1:5,0]+360],np.r_[kn[-5:-1,1],kn[:,1],kn[1:5,1]])
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def ring(t):
 # Segmented fracture path, not an equally spaced noise/noise-frequency pattern.
 s=np.rad2deg(t)%360;return f(s)+np.interp(s,[0,31,34,36,61,64,67,129,134,141,188,191,193,195,221,225,250,252,254,307,314,318,345,360],[0,0,.7,-.3,0,-.45,.1,-.1,-.7,.05,0,-.8,.22,0,.2,-.45,0,.65,0,0,-.7,.1,.05,0])
def primer_r(t):return ring(t)-(1.35+.56*np.sin(t*3+.1)+.24*np.sin(t*7-1))
def angle_diff(t,center):return np.arctan2(np.sin(t-center),np.cos(t-center))
def lift(r,t):
 d=np.maximum(r-ring(t),0)
 # Two coherent release islands. Deepest one near lower-left is a connected thin leaf; other side stays bonded.
 q=angle_diff(t,np.deg2rad(207));e=angle_diff(t,np.deg2rad(35))
 shoulder=np.exp(-(q/.48)**4);tip=np.exp(-((q+.10)/.27)**2);secondary=np.exp(-(e/.26)**4)
 w=3.5+4.8*shoulder+1.5*tip+2*secondary
 return (1.20*shoulder+.80*tip+.48*secondary)*smooth(1-d/w)**1.25
def pth(t):return .258+.039*np.sin(2*t+1.3)+.018*np.cos(7*t)
def sth(t,r):return .162+.022*np.sin(3*t-.3)+.014*np.cos(.10*r-.4*t)
def substrate(r,t):
 xx=C[0]+np.cos(t)*r;yy=C[1]+np.sin(t)*r;inside=np.maximum(0,primer_r(t)-r); fade=smooth(inside/4.7)
 # Coherent shallow lime working/shrink depressions, with isolated grains and voids only in the exposed body.
 z=-.074-.020*np.sin(.061*xx+.019*yy)-.027*np.sin(.027*xx-.087*yy+.2)
 for gx,gy,rx,ry,hh in coarse_grains:
  q=((xx-gx)/rx)**2+((yy-gy)/ry)**2;z+=hh*np.maximum(0,1-q)**2
 return z*fade
rng=np.random.default_rng(70423)
coarse_grains=[]
for i in range(173):
 a=rng.uniform(0,TWOPI);r=rng.random()**.5*(ring(a)-2);pt=C+r*np.array([np.cos(a),np.sin(a)]);rad=rng.uniform(.37,1.28);coarse_grains.append((pt[0],pt[1],rad,rad*rng.uniform(.56,1.3),rng.uniform(.07,.23)*(1 if i%5 else -.9)))
