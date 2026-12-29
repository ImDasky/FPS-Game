"""Original oblique offset T; game metres native XZ, Y up. Two analytic rounded curb-return chains and exact straight stock terminal frames."""
import math
import numpy as np
ANGLE=math.radians(70);D=np.array([math.sin(ANGLE),-math.cos(ANGLE)]);N=np.array([-D[1],D[0]])
PORT=np.array([14.,-9.]);MAIN_L=16.;PORTS={'Entry':[4.,0.,0.],'Exit':[4.,0.,-16.],'Oblique':[14.,0.,-9.]}
class Chain:
 def __init__(self,side,R):
  self.side=side;self.R=R;self.start=np.array([8.,0. if side>0 else -16.]);self.a=np.array([0.,-float(side)]);self.end=PORT+side*4*N
  self.I=self.end-((self.end[0]-8)/D[0])*D;self.theta=math.acos(self.a@D);self.offset=R*math.tan(self.theta/2)
  self.S=self.I-self.a*self.offset;self.E=self.I+D*self.offset;self.l0=float((self.S-self.start)@self.a);self.la=R*self.theta;self.l2=float((self.end-self.E)@D);assert min(self.l0,self.l2)>0
  self.total=self.l0+self.la+self.l2;self.a0=math.atan2(self.a[1],self.a[0]);self.C=self.S+R*side*np.array([-self.a[1],self.a[0]])
 def frame(self,s):
  s=np.asarray(s,float);a=np.clip((s-self.l0)/self.R,0,self.theta)*self.side+self.a0
  t=np.stack((np.cos(a),np.sin(a)),axis=-1);n=np.stack((-t[...,1],t[...,0]),axis=-1)*self.side
  p=self.C-self.R*n
  p=np.where((s<self.l0)[...,None],self.start+s[...,None]*self.a,p)
  p=np.where((s>self.l0+self.la)[...,None],self.E+(s-self.l0-self.la)[...,None]*D,p)
  arc=(s>=self.l0)&(s<=self.l0+self.la)
  return p,t,n,arc
 def xz(self,q,s):
  p,t,n,arc=self.frame(s);return p+np.asarray(q)[...,None]*n
 def pose(self,q,y,s):
  p=self.xz(q,s);return np.stack([p[...,0],np.asarray(y),p[...,1]],axis=-1)
 def stats(self):
  return {'radius_m':self.R,'turn_degrees':math.degrees(self.theta)*self.side,'start':self.start.tolist(),'end':self.end.tolist(),'actual_intersection_sharp_line_point':self.I.tolist(),'tangent_start':self.S.tolist(),'tangent_end':self.E.tolist(),'actual_straight_first_m':self.l0,'actual_arc_length_m':self.la,'actual_straight_last_m':self.l2,'actual_total_m':self.total,'minimum_width_jacobian':1.-2./self.R}
NORTH=Chain(1,3.4);SOUTH=Chain(-1,3.2)
