"""Original editable shape model. Dimensions in virtual millimetres, +Y up, -Z forward.
A tiny piece from a cast civic step, not an engineering or destructive process design.
Fracture clasts are physically continuous features displaced in three defined broken faces.
"""
import numpy as np,math
# Independent parametric charts, all unique inside a single 512 atlas.
charts={'top':(.014,.632,.986,.985),'front':(.014,.117,.550,.350),'right':(.787,.117,.986,.350),'left':(.568,.117,.770,.350),'back':(.014,.382,.986,.613),'bottom':(.014,.014,.986,.091)}
# Explicit inclusions: arc fraction, section fraction, rock width and height mm, slant, class,
# exposed ("+"), socket ("-") or a just-flush cut stone. Use the same features for actual relief and PBR.
clasts={
'back':[(.072,.66,7,4,-.2,'slate',1),(.15,.34,4,5,.4,'ochre',1),(.187,.59,11,6,-.4,'lime',1),(.23,.78,4,3,.2,'slate',0),(.305,.72,7,4,.28,'ochre',1),(.31,.27,6,5,-.3,'socket',-1),(.359,.49,4,6,.4,'lime',1),(.412,.62,13,8,.36,'slate',1),(.473,.35,6,4,-.3,'lime',1),(.50,.77,7,3,.1,'socket',-1),(.56,.42,10,6,-.32,'ochre',1),(.638,.75,7,4,.20,'lime',1),(.662,.49,6,6,-.35,'socket',-1),(.709,.28,5,5,.2,'slate',1),(.738,.62,11,5,-.43,'lime',1),(.794,.41,4,4,.05,'slate',0),(.85,.69,8,4,.3,'ochre',1),(.885,.29,7,4,-.20,'slate',1),(.935,.52,5,5,-.1,'lime',1)],
'right':[(.09,.72,5,5,.31,'lime',1),(.19,.44,7,5,.28,'slate',1),(.25,.69,4,3,-.3,'ochre',0),(.33,.28,6,4,.35,'socket',-1),(.36,.59,10,7,-.08,'lime',1),(.50,.78,4,3,.4,'slate',1),(.55,.39,8,4,-.42,'ochre',1),(.63,.61,5,4,.32,'lime',1),(.73,.24,5,3,.27,'slate',1),(.77,.66,9,6,-.22,'socket',-1),(.87,.40,7,5,.2,'slate',1)],
'left':[(.12,.51,6,4,-.3,'ochre',1),(.22,.73,9,5,.28,'slate',1),(.27,.32,5,4,-.14,'lime',0),(.40,.50,8,7,.22,'socket',-1),(.48,.71,6,4,-.14,'lime',1),(.58,.30,6,3,-.42,'slate',1),(.66,.58,10,5,.30,'ochre',1),(.75,.32,6,5,-.27,'lime',1),(.86,.67,7,4,.14,'slate',1),(.89,.42,4,3,.33,'ochre',0)]}
widths={'back':138.,'right':70.,'left':77.}
def sm(x):v=np.clip(x,0,1);return v*v*(3-2*v)
def lerp_curve(x,values):return np.interp(x,np.linspace(0,1,len(values)),values)
def poly(q,r,k):
 # An explicitly chipped irregular polygon from six faceted supporting planes.
 return np.maximum.reduce([q*.98+r*.21, q*.38+r*1.06, -q*.68+r*.88, -q*1.02-r*.17, -q*.27-r*1.12, q*.77-r*.73, q*.90+r*.59-.16-.05*np.sin(k)])
def features(face,s,w,full=False):
 s,w=np.broadcast_arrays(s,w);sh=s.shape;rel=np.zeros(sh);cov=np.zeros(sh);mask=[np.zeros(sh) for x in range(4)];nocoarse=np.zeros(sh)
 for i,(a,b,rx,ry,lean,mat,grave) in enumerate(clasts[face]):
  dy=(w-b)*45/(ry*.5);dx=((s-a)*widths[face]-dy*ry*.5*lean)/(rx*.5);p=poly(dx,dy,i)
  inside=sm((1.0-p)/.20);belt=np.exp(-((p-.92)/.18)**2);k={'slate':0,'lime':1,'ochre':2,'socket':3}[mat]
  if grave>0:
   relief=(.75+rx*.075)*(1+.20*np.clip(dx,-1,1)-.19*np.clip(dy,-1,1));rel+=inside*relief-belt*.25
  elif grave<0:rel-=inside*(1.0+ry*.21)*(1-.16*np.clip(dx,-1,1))
  else:rel+=inside*(.25+.15*np.clip(dx,-1,1))
  if full:mask[k]=np.maximum(mask[k],sm((1.04-p)/.20));cov=np.maximum(cov,inside);nocoarse=np.maximum(nocoarse,sm((1.2-p)/.2))
 if full:return rel,mask,cov,nocoarse
 return rel
def form(u,v,w,relief=True):
 u,v,w=np.broadcast_arrays(u,v,w);left=lerp_curve(v,[-77,-78,-74,-75,-69,-64,-68,-60,-57]);right=lerp_curve(v,[73,73,71,65,67,62,57,49,44])
 front=lerp_curve(u,[-42,-45,-45.5,-45.5,-45.5,-45,-44.8,-44,-39]);back=lerp_curve(u,[24,31,29,39,34,38,31,33,25,25,16])
 x=left*(1-u)+right*u;z=front*(1-v)+back*v
 # Uneven underlying fracture planes, distinct on all natural break faces, strongest midsection.
 window=np.sin(np.pi*w)**1.7
 x+=window*(u**4*(lerp_curve(v,[.4,1.6,-2.8,.5,-1.2,1.8,-.6])+2.3*np.tanh((w-.45-v*.11)*7))-(1-u)**4*(lerp_curve(v,[.0,1.2,2.6,-1.8,.7,1.8,-.4])+2.1*np.tanh((w-.57+v*.19)*6)))
 z+=v**4*window*(lerp_curve(u,[.1,-1.5,2.1,.1,-2.7,1.1,1.9,-1.0,.1])+2.9*np.tanh((w-.51-.17*np.sin(5*u))*8))
 # Irregular dressed top height marks a diagonal back breakout; front remains an intact machined lip.
 top=46-.8*u-.6*v-4.2*(v**4)*(.48+.52*np.maximum(0,np.sin(13*u+.4))) -3.7*u**7*v**2-1.75*(1-u)**8
 base=1.65+.80*np.sin(4.7*u+.2)*np.cos(3.7*v-.2)+.40*u-.30*v
 base+=1.4*sm((v-.70)/.30)*(.3+.7*np.cos(10*u)**2)
 y=(1-w)*base+w*top
 # Two truly recessed traction flutes survive on the original tread. Their run ends in the broken sides.
 across=(z-front);gr=1.10*np.exp(-((across-12.1)/1.42)**2)+1.36*np.exp(-((across-20.5)/1.58)**2)
 y-=w**10*gr
 # Real quarter-round bullnose into original tread; a small end chip is local, not uniform distress.
 rad=7.9;above=np.clip((w*46-(46-rad))/rad,0,1);arr=rad*(1-np.cos(np.pi*.5*above));y+=(1-v)**4*rad*(np.sin(np.pi*.5*above)-above)
 botr=1.8*(1-np.sqrt(np.clip(1-np.clip((.05-w)/.05,0,1)**2,0,1)))
 z+=(1-v)**4*(arr+botr+2.0*np.exp(-((u-.12)/.043)**2)*sm((w-.55)/.40)+1.25*np.exp(-((u-.88)/.029)**2)*sm((w-.77)/.18))
 # Relief is finite because each inclusion lives inside a broken visible boundary; there are no intersecting loose spheres.
 if relief:
  x+=u**14*features('right',v,w)-(1-u)**14*features('left',v,w)
  z+=v**14*features('back',u,w)
 return np.stack((x,y,z),axis=-1)
