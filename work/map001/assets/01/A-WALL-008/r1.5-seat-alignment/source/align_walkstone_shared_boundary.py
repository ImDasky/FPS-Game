"""Isolated Far-only switch-profile experiment, not replacing archived R1.3a or R1.4.
Use the SAME genuine 16-bit mineral source and identical Near; register the smaller three stones'
curved outer Z stations and their upper bevel stations to Near. Keep Far's lower X density and independent,
uncopied authored coarse bottom. Do not fill the intentional 5mm joints to suppress an image metric."""
from pathlib import Path
import sys,hashlib,json
r,original,step,corner,cap,opt,diag,stock=map(Path,sys.argv[1:]);src=diag.read_text();end=src.index("(dst/'checks/local-diagonal-provenance.json')");sys.argv=[str(diag),str(original),str(corner),str(cap),str(opt),str(stock),str(r)];ctx={};exec(compile(src[:end],str(diag),'exec'),ctx);s=ctx['s']
def patch(old,new):
 global s
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
patch('math.ceil((fr-re-2*rad)/step)+1);seg=3 if far else 5','math.ceil((fr-re-2*rad)/.054)+1);seg=5')
patch("profiles=[('top',k*math.pi/2/(2 if far else 4)) for k in range((2 if far else 4)+1)]","profiles=[('top',k*math.pi/2/4.) for k in range(5)]")
patch("'revision':'r1.3a-local-diagonal'","'revision':'r1.5-aligned-inner-sight-joint'");sys.argv=[str(original),str(stock),str(r)];exec(compile(s,str(original),'exec'),{'__name__':'__main__'})
for name in ['SM_URB_WicklowThreeWeatherstones_008.obj']:
 assert (r/'native'/name).read_bytes()==(step/'native'/name).read_bytes(),'Near changed; stop'
d=json.loads((r/'checks/original-weather-stones.json').read_text());(r/'checks/unchanged-near-and-scope.json').write_text(json.dumps({'asset':'A-WALL-008','archived_threshold_revision':'r1.3a','candidate':'r1.5','scope':'Only Far roll/station evaluation. Physically open joints, existing collision and all original texture/height sources untouched. True unchanged Near validated by full byte equality.','source_r13a_sha256':hashlib.sha256(src.encode()).hexdigest(),'near_and_far':{k:v['triangles'] for k,v in d['actual_source_sections'].items()}},indent=2)+'\n')
