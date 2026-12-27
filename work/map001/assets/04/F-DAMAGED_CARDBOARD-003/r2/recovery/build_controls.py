"""Detached raw geometry controls; do not edit or ship them as production assets."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'author'));import form
for folder,flat,peel in [('unfolded',True,False),('healed',False,True)]:
 form.FLAT=flat;old=form.peel
 if peel:form.peel=lambda x:0.
 dst=P/'recovery'/folder;dst.mkdir(exist_ok=True);shift=None
 for tier in ['Near','Far']:
  groups=form.build(tier);shift=min(obj.stats()['bounds_m'][0][1] for obj in groups.values()) if shift is None else shift
  for nm,group in groups.items():
   if nm=='Face':group.write(dst/(tier+'_Face.obj'),shift)
 form.peel=old
