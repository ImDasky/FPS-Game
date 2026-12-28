"""Use the original source rig, CPU renderer, lights, resolution and sampling. Change only the camera registration to the actually modified south joint 1 (the prior close-up centered on the unmodified joint 2)."""
from pathlib import Path
import hashlib,sys
key='--reference-program';ix=sys.argv.index(key);ref=Path(sys.argv[ix+1]);del sys.argv[ix:ix+2];source=ref.read_text();marker="for v in k.views.split(','):"
assert source.count(marker)==1
scopes="""views.update({'jointone':((7.578,3.051,.27),(8.207,2.45,.064),58,760,460),'jointoneclay':((7.578,3.051,.27),(8.207,2.45,.064),58,760,460),'jointone-eye':((7.0,2.90,1.62),(8.25,2.51,.055),40,760,520)})
"""
source=source.replace(marker,scopes+marker).replace("if v=='clay'else wire","if v in ['clay','jointoneclay'] else wire").replace("v not in ['clay','topology']","v not in ['clay','jointoneclay','topology']");exec(compile(source,str(ref),'exec'),{'__name__':'__main__','__file__':str(ref)})
