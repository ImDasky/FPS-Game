"""Reapply the exact original six carved jambs with a separate developed chart per block shell and
one planar chart for each cap. UV2 only; all real primary topology remains in the source native arrays."""
from pathlib import Path
import sys,json,hashlib
from transfer_source_guide import from_guide
author,helpers,prior,guide,raw,reader,out=map(Path,sys.argv[1:]);s=author.read_text()
expected="    Q(m,pts,uv,(nx,0,nz))";assert s.count(expected)==1;s=s.replace(expected,"""    gridx=7+166*no;gridy=8+(0 if side=='Left' else 192)
    uv=[((gridx+130.*ds)/512.,(gridy+130.*(pt[1]-lo))/384.) for ds,pt in zip([U[k],U[k+1],U[k+1],U[k]],pts)]
    Q(m,pts,uv,(nx,0,nz))""")
old="T(m,pts,[(p[0]/2+.08*no,p[2]/2+.1*no) for p in pts],(0,sg,0))";assert s.count(old)==1;s=s.replace(old,"T(m,pts,[((7+166*no+(0 if sg<0 else 64)+130.*((q[0] if side=='Left' else 3.995-q[0])-.799))/512.,(144+(0 if side=='Left' else 192)+130.*(q[2]-.009))/384.) for q in pts],(0,sg,0))")
s=s.replace("for k,v in [('Near',False),('Far',True)]","for k,v in [('Near',False)]");sys.argv=[str(author),str(helpers),str(prior),str(guide)];exec(compile(s,str(author),'exec'),{'__name__':'__main__'})
role='SegmentedStoneDoorReveals';f=guide/('native/SM_URB_Wicklow'+role+'_008.obj');r=from_guide(f,raw,reader,out,role,[512,384],18);r['source_authoring_sha256']=hashlib.sha256(author.read_bytes()).hexdigest();r['packing']='Three profiles per side, each given independent 166×192 cell. 130 area-lightmap pixels per physical metre, 7–8px outer inset; low/high ends have separate positions; count is 6 outer + 12 cap flats, never 18 copies of the asset.';(out/(role+'-plan-report.json')).write_text(json.dumps(r,indent=2)+'\n');print(r)
