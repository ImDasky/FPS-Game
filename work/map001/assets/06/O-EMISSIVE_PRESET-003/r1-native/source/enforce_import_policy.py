"""Pin original mask as independent packed linear channels; preserve a lossless base and complete mip chain. Run after native first import and before final clean import."""
from pathlib import Path
import os,sys
r=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'production/material'
p=r/'TX_URB_Etched_IvoryInfill_Mask.png.import';t=p.read_text()
for field,v in {'mipmaps/generate':'true','compress/mode':'0','compress/normal_map':'0','detect_3d/compress_to':'0'}.items():
 lines=t.splitlines(); n=sum(l.startswith(field+'=')for l in lines);assert n==1,(field,n);t='\n'.join((field+'='+v if l.startswith(field+'=')else l)for l in lines)+'\n'
p.write_text(t)
