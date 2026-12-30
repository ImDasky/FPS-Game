"""Original supplemental 1.5m Briarwell-compatible shortened straight wing. Not baseline inventory. Exact source method, actual panels and 2m plaster physical sample period; two valid sequential plaster phases."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
D=Path(__file__).resolve().parents[1];N=D/'native';N.mkdir(exist_ok=True)
height,origin=map(Path,sys.argv[1:]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(origin)=='d16306798511462c29b17f9b6e12d0b03df84c76932ba995b2919c4b05810529'
args=sys.argv[:];sys.argv=['form',str(height),str(N)];ctx={};src=origin.read_text().split('roles={}')[0];assert src.count('front,back,step):')==1 and src.count('uv=p/2')==1
# Preserve original source 2m period and geometry source sampling, apply exact tile phase to both photo UV and physical scan height.
src=src.replace('front,back,step):','front,back,step,phase=0.):').replace('uv=p/2','uv=p/2+np.array([phase,0.])')
exec(compile(src,str(origin),'exec'),ctx);sys.argv=args
Mesh=ctx['Mesh'];simplebox=ctx['simplebox'];extrude=ctx['extrude'];plaster=ctx['plaster'];panel=ctx['panel'];roles={}
def write(m,name):
 p=N/f'SM_URB_BriarwellShortWing{name}_001.obj';u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 with p.open('w')as f:
  f.write('# Original supplemental 1.5m physical dado wing, original registered stock.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  prev=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=prev:f.write('s '+(str(s)if s else'off')+'\n');prev=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 roles[name]={'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'parts':m.parts}
w=1.5
m=Mesh('Core');simplebox(m,'ClosedOriginalSectionCompatibleCore',0,w,0,3,.006,.111);simplebox(m,'LowerWoodReceiver',0,w,0,1.020,.111,.122);write(m,'Core')
cap=[(.972,.112),(1.023,.112),(1.023,.158),(1.020,.166),(1.014,.174),(1.005,.176),(.999,.171),(.994,.163),(.987,.161),(.982,.154),(.972,.148)]
base=[(0,.120),(.090,.120),(.090,.155),(.085,.163),(.077,.166),(.068,.160),(.062,.154),(.008,.154),(0,.157)]
for tier,step in [('Near',.032),('Far',.09)]:
 for phase,variant in [(0.,'A'),(.75,'B')]:
  m=Mesh('Plaster'+variant+tier);plaster(m,'UpperRealScan',0,w,1.012,3,.150,.108,step,phase);plaster(m,'RearRealScan',0,w,0,3,0,.008,step,phase);write(m,'Plaster'+variant+tier)
 m=Mesh('Wood'+tier)
 for i in range(3):panel(m,i,i*.5+.038,(i+1)*.5-.038,.145,.905,tier)
 for i in range(4):
  l=max(0,i*.5-.038);r=min(w,i*.5+.038);pr=[(l,.12),(r,.12),(r,.146),(r-.003 if i!=3 else r,.151),(l+.003 if i!=0 else l,.151),(l,.146)]
  if i==0:pr=pr[:-1]
  if i==3:pr.pop(2)
  extrude(m,f'DadoStile{i}',pr,.145,.905,'y','y',phase=(i*.173,.31))
 for name,prof in [('BottomRail',[(.09,.120),(.145,.120),(.145,.146),(.141,.151),(.095,.151),(.09,.147)]),('TopRail',[(.905,.120),(.972,.120),(.972,.147),(.968,.151),(.910,.151),(.905,.146)])]:extrude(m,name,prof,0,w,'x','x',phase=(.22,.47))
 extrude(m,'OriginalDadoCapProfile',cap,0,w,'x','x',phase=(.12,.31));extrude(m,'OriginalBaseProfile',base,0,w,'x','x',phase=(.48,.13));write(m,'Wood'+tier)
j={'scope':'Original supplemental distinct 1.5m Briarwell-compatible straight wing, three 0.5m molded panel bays. Variant A/B uses physical 2m source period and actual .75 phase offset. Shared wood/core; no new donor. No exact fitted complete room or play claim. Existing 2m wall unchanged.','width_m':1.5,'height_m':3.,'nominal_depth':.15,'cap_max':.176,'base_max':.166,'phase_by_variant':{'A':0.,'B':.75},'at_two_1p5m_skin_sequence':'A begins 0, A/B at .75 exact, B ends 1.5 modulo .5; original corner incoming phase 1 modulo0, requires separate future corner phase variant for continuous material. No artificial stretch or concealed seam.','prior_source_sha256':sha(origin),'height_sha256':sha(height),'roles':roles,'visible_triangles':{f'{variant}{tier}':roles['Core']['triangles']+roles['Wood'+tier]['triangles']+roles['Plaster'+variant+tier]['triangles']for variant in ['A','B']for tier in ['Near','Far']}}
(N/'geometry.json').write_text(json.dumps(j,indent=2)+'\n');print('SHORT WING',j['visible_triangles'])
