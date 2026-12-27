"""Extend original source stage ONLY by the three authored new stock importer sidecars. Other project donors
are never modified; decoded level-zero colours, tangent map and packed response are tested before/after."""
from pathlib import Path
import sys,subprocess,shutil
r,h,c=map(Path,sys.argv[1:4]);subprocess.run([sys.executable,str(r/'source/stage_rowan_host.py'),str(r),str(h),str(c)],check=True)
for p in (r/'material_imports').glob('*.import'):shutil.copy2(p,h/'assets/map001/shared/materials/RowanParquet'/p.name)
shutil.copy2(r/'fixtures/inspect_stock_mip_chain.gd',h/'inspect_mips.gd')
