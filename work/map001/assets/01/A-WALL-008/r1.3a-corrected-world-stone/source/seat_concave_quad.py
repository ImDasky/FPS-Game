"""Keep the adjusted Far grid positive: one source quadrilateral was genuinely concave and could only be
triangulated correctly on its interior diagonal. Do not paper over the reversed triangle with a normal flip."""
from pathlib import Path
import sys,hashlib,json
base,correct,cap,lod,stock,dst=map(Path,sys.argv[1:]);source=lod.read_text();loc=source.rindex("sys.argv=[str(base),str(stock),str(dst)];exec")
sys.argv=[str(lod),str(base),str(correct),str(cap),str(stock),str(dst)];ctx={};exec(compile(source[:loc],str(lod),'exec'),ctx);s=ctx['s']
old=' def quad(self,p0,p1,p2,p3,h):self.tri(p0,p1,p2,h);self.tri(p0,p2,p3,h)';assert s.count(old)==1
new=""" def quad(self,p0,p1,p2,p3,h):
  def area(a,b,c):
   u=[j-i for i,j in zip(a[0],b[0])];v=[j-i for i,j in zip(a[0],c[0])]
   return h[0]*(u[1]*v[2]-u[2]*v[1])+h[1]*(u[2]*v[0]-u[0]*v[2])+h[2]*(u[0]*v[1]-u[1]*v[0])
  if area(p0,p1,p2)*area(p0,p2,p3)<0 and area(p0,p1,p3)*area(p1,p2,p3)>0:
   self.tri(p0,p1,p3,h);self.tri(p1,p2,p3,h)
  else:self.tri(p0,p1,p2,h);self.tri(p0,p2,p3,h)
"""
s=s.replace(old,new).replace("'revision':'r1.3-purposeful-interior'","'revision':'r1.3a-local-diagonal'")
(dst/'checks/local-diagonal-provenance.json').write_text(json.dumps({'previous_optimizer':hashlib.sha256(lod.read_bytes()).hexdigest(),'repair':'Use the internal diagonal on the single concave Far walking-surface quad. Do not modify either raised crest, standard tests or collision.'},indent=2)+'\n')
sys.argv=[str(base),str(stock),str(dst)];exec(compile(s,str(base),'exec'),{'__name__':'__main__'})
