"""Equivalent exact area-averaged-source field and native linear tint.
Source register is authoritative. The emitted native color is 8-bit linear."""
import numpy as np
def tint(points,field):
 f=np.asarray(field).reshape(20,20)
 x,z=points[:,0],points[:,2]
 u=x/1.4*20-.5;v=-z/1.4*20-.5
 i=np.floor(u).astype(int);j=np.floor(v).astype(int);a=u-i;b=v-j
 vv=(1-b)*((1-a)*f[j%20,i%20]+a*f[j%20,(i+1)%20])+b*((1-a)*f[(j+1)%20,i%20]+a*f[(j+1)%20,(i+1)%20])
 d=np.abs(z-np.round(z/2)*2)
 ed=np.clip((.24-np.abs(x-.2))/.24,0,1)
 jj=np.clip((.22-d)/.22,0,1)
 dep=np.clip(.11*ed+(.10+.085*ed)*jj+.10*vv*(ed+jj-ed*jj),0,.30)
 c=np.column_stack((1-dep*.92,1-dep,1-dep*1.08,np.ones(len(x))))
 return np.rint(c*255)/255
