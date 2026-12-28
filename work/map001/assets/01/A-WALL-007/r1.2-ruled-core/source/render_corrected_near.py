"""Use the exact R1 verified room renderer and all shared native surfaces; select the actual optimized
R1.2 source OBJ instead of substituting a picture. Deliver an intimate physical-profile review at a declared size."""
from pathlib import Path
import sys,os,hashlib
args=sys.argv[sys.argv.index('--')+1:];f1,rd=map(Path,args[:2]);rest=args[2:]
src=f1.read_text();assert src.count('sc.render.resolution_x=900;sc.render.resolution_y=572')==1;source_sha=hashlib.sha256(f1.read_bytes()).hexdigest()
assert source_sha=='a677421123dc85d2795cfe3f51b580cd368dc30b749cb0a01a74f59b76115bd9'
src=src.replace('sc.render.resolution_x=900;sc.render.resolution_y=572','sc.render.resolution_x=600;sc.render.resolution_y=382').replace("'A-WALL-007 Ridgemere R1 original'","'A-WALL-007 Ridgemere R1.2 actual close view'")
sys.argv=['blender','--',str(rd)]+rest
exec(compile(src,str(f1),'exec'),{'__name__':'__main__','__file__':str(f1)})
