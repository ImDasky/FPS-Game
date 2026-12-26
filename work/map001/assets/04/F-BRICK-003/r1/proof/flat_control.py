"""Detached geometric negative only. Keep assembled outer profile, deliberate plane instead of fracture relief."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'author'));import form as m
m.D=P/'proof/flat-mesh';m.D.mkdir(exist_ok=True)
orig=m.fxyz
def flat(u,y,z,extra=0):
 q=orig(u,y,z,0);q[0]=m.XL+(.068-m.XL)*u;return q
m.fxyz=flat
s=m.build(True);print(s)
