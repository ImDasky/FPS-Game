from pathlib import Path
P=Path(__file__).resolve().parent
for lib in ['common','extract']:exec(compile((P/(lib+'.py')).read_text(),lib,'exec'))
parent=json.load(open(P.parent/'Refinement/records/candidate.json'))
assert hashlib.file_digest(open(bpy.data.filepath,'rb'),'sha256').hexdigest()==parent['scene']
rec=parent['records']
def retire(o):o.hide_viewport=True;o.hide_render=True
def replace(o,m):
 if o.data.users>1:o.data=o.data.copy()
 o.data.materials[0]=m
def centre(o):
 return (o.matrix_world@(sum((Vector(v) for v in o.bound_box),Vector())/8))*1000
for n in rec:
 o=s.objects[n]
 if n in ('Housing.001','Housing.003') or (n.startswith('Mill / Air handler') and o.type=='MESH'):retire(o)
 if n.startswith('Cooler'):
  # Lower the top face without changing the original footprint or lower mounting plane.
  for v in o.data.vertices:
   if v.co.z>0:v.co.z-=.357
for j,x in enumerate([1404,8764]):
 group('roof','Carrier '+str(j))
 for side in (-1,1):
  box(steel,x+side*745,3460,5078,30,1232,366,3)
  box(zinc,x,3460+side*591,5078,1470,50,366,4)
  box(iron,x,3460+side*485,5240,1550,246,42,3)
  box(steel,x+side*748,3460,5240,52,1278,44,3)
  for u in range(-640,669,91):box(zinc,x+u,3460+side*480,5265,28,148,9,2)
  for v in range(-550,600,140):rod(nickel,(x+side*748,3460+v,5260),(x+side*748,3460+v,5275),8,6)
 box(ink,x,3460,5240,8,720,42)
 box(iron,x+286,2786,5190,376,22,81,3)
 for i in range(3):
  line(zinc if i else rust,[(x-580+i*55,2849,4710),(x-580+i*55,2510,4710),(x-580+i*55,2450,4660),(x-580+i*55,2450,4639)],20)
  ring(steel,(x-580+i*55,2450,4643),(x-580+i*55,2450,4680),28,12,18)
 for k,off in enumerate([-362,362]):
  group('roof','Axial '+str(x+off))
  axial(x+off,3460,5261,j*2+k,[teal,steel,teal,ochre][j*2+k],str(j))
for idx,prefix in enumerate(['Upper pane','Dispatch pane']):
 gl=[glass(('Clerestory ' if not idx else 'Office ')+str(j),[(.78,.875,.895),(.865,.91,.917)][idx],a,.033 if not idx else .021) for j,a in enumerate([.22,.48,.69,.35])]
 for n in sorted(rec):
  if n.startswith(prefix):
   o=s.objects[n];replace(o,R.choice(gl));o['sheet_mapping']='Traced thin glass'
for fn in ('surface',):
 f=P/(fn+'.py')
 if f.exists():exec(compile(f.read_text(),str(f),'exec'))
flush();arrange()
s['review']='03.5 / Forge / HOLD';s['Study']='Freight A / Forge'
s.camera=s.objects['View / yard'];s.render.filepath='//plates/yard-user.png'
if 'draft' in sys.argv:
 sys.argv[sys.argv.index('--')+1:]=['draft','768','6']+sys.argv[sys.argv.index('draft')+1:]
 exec(compile((P/'views.py').read_text(),'views','exec'))
else:
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'Freight-A-Forge.blend'),compress=True)
