"""Where the outer foot was locally concave, one proposed center-to-inner fan would fold. Grow the 
actual hidden support until the triangulated center boundary remains star-visible. This changes the
underside only and uses a winding gate; the unchanged lit surface is verified independently."""
from pathlib import Path
import sys,hashlib,json
r,precursor,aligned,original,old,corner,cap,opt,diag,stock=map(Path,sys.argv[1:]);p=precursor.read_text();end=p.index(";sys.argv=[str(original),str(stock),str(r)];exec",p.index("s=s[:f]+replacement+s[to:]"));sys.argv=[str(precursor),str(r),str(aligned),str(original),str(old),str(corner),str(cap),str(opt),str(diag),str(stock)];ctx={};exec(compile(p[:end],str(precursor),'exec'),ctx);s=ctx['s']
k='  for i in range(nn):\n   j=(i+1)%nn;ai=inner[i] if i in keep else outer[i];aj=inner[j] if j in keep else outer[j]';assert s.count(k)==1
add="""  def area2(a,b,c):
   return (b[0]-a[0])*(c[2]-a[2])-(b[2]-a[2])*(c[0]-a[0])
  for it in range(nn+1):
   pending=set()
   for i in range(nn):
    j=(i+1)%nn
    ai=(inner[i] if i in keep else outer[i])[0];aj=(inner[j] if j in keep else outer[j])[0]
    if area2(ai,aj,p[0])<=1e-12:
     pending.update([i,j])
    if (i in keep) != (j in keep):
     foot=ai if i in keep else aj
     if area2(outer[i][0],outer[j][0],foot)<=1e-12:pending.update([i,j])
   if not pending:break
   assert pending-keep,'Full inner cap would itself be invalid; do not auto-flip';keep.update(pending)
  else:raise ValueError('nonconverged support')
""";s=s.replace(k,add+k).replace("'revision':'r1.5b-supported-hidden-caps'","'revision':'r1.5c-winding-gated-foot'");sys.argv=[str(original),str(stock),str(r)];exec(compile(s,str(original),'exec'),{'__name__':'__main__'})
