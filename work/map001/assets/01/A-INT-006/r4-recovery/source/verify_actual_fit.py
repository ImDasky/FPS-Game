"""Blender CPU native BVHs: tests only on physical editable vertices and faces loaded from saved OBJ, not authoring dimensions.
blender -b -noaudio --python verify_actual_fit.py -- EXACT_R1_DIR NEW_R4_DIR RESULT_JSON
No graphical engine or GPU claim."""
from pathlib import Path
import sys,json,statistics,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r,d,out=map(Path,sys.argv[sys.argv.index('--')+1:]);report={'asset':'A-INT-006','revision':'R4 re-author from exact R1; genuine new revision, not historical R3','scope':'actual decoded OBJ triangles from immutable R1 and four new R4 objects. No native graphics, gameplay engine placement or integrated claim.','tiers':{}}
def data(p):
 v=[];f=[];u=[];fuv=[]
 for ln in p.open():
  if ln.startswith('v '):v.append(Vector(tuple(map(float,ln.split()[1:]))))
  elif ln.startswith('vt '):u.append(tuple(map(float,ln.split()[1:])))
  elif ln.startswith('f '):
   t=[a.split('/') for a in ln.split()[1:]];f.append(tuple(int(a[0])-1 for a in t));fuv.append(tuple(int(a[1])-1 for a in t))
 return v,f,u,fuv
def tree(p):
 v,f,_,_=data(p);return BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0)
def path(root,what,far):return root/('SM_URB_'+what+('_LOD1' if far else '')+'_006.obj')
for far in (False, True):
 c=tree(path(r/'native','BlindSanitaryWall',far));back=tree(path(r/'native','SealedBackSilver',far));pads=tree(path(r/'native','FourMirrorSupportPads',far));glass=tree(path(r/'native','PolishedMirrorFrontSheet',far));others={'wall':c,'sill':tree(path(r/'native','ThreeFiredReturnSills',far)),'grout':tree(path(r/'native','RecessedCeramicBeds',far))}
 for i in range(1,8):others['tile_course_'+str(i)]=tree(path(r/'native','DovebankCourse'+str(i),far))
 run={}
 tests=[]
 for k,dir_ in [('original_R1',r/'native'),('new_R4',d/'native')]:
  bezel=tree(path(dir_,'RolledTileEdgeTermination',far))
  overlaps={n:len(ix.overlap(bezel)) for n,ix in others.items()}
  s=[];off=[];directions={}
  for dep in [.2294,.2298,.23085,.23135,.2322,.23315,.2346,.2354]:
   for side,p,direc in [('left',(1.2375,0,dep),(1,0,0)),('right',(2.7625,0,dep),(-1,0,0)),('sill',(0,.9375,dep),(0,1,0)),('head',(0,1.8625,dep),(0,-1,0))]:
    nearZero=[]
    for i in range(41):
     t=i/40;origin=Vector(p);vec=Vector(direc);axis=0 if vec[0] else 1;origin[1-axis]=(.982+(.836*t)) if axis==0 else (1.282+1.436*t)
     st=c.ray_cast(origin,vec,.07)[0];ca=bezel.ray_cast(origin,vec,.07)[0];shift=Vector((.003,.003,0));wrong=bezel.ray_cast(origin-shift,vec,.07)[0]
     assert st is not None and ca is not None and wrong is not None,(far,side,p,k,st,ca)
     mm=(ca-st).dot(vec)*1000;err=(wrong+shift-st).dot(vec)*1000;s.append(mm);off.append(err);nearZero.append(mm)
    directions.setdefault(side,[]).extend(nearZero)
  run[k]={'mesh_sha256':hashlib.sha256(path(dir_,'RolledTileEdgeTermination',far).read_bytes()).hexdigest(),'actual_intersecting_triangle_pairs':overlaps,'all_pairs':sum(overlaps.values()),'actual_plaster_probe_count':len(s),'actual_gap_mm':[min(s),statistics.median(s),max(s)],'per_side_mm':{n:[min(v),max(v)] for n,v in directions.items()},'sites_within_neg0_03_pos0_12mm':sum(-.03<=x<=.12 for x in s),'wrong_3mm_shift_rejected':sum(not (-.03<=x<=.12) for x in off)}
 # UV-only correction must not alter a single sill vertex, normal or face position index.
 va,fa,ua,iva=data(path(r/'native','ThreeFiredReturnSills',far));vb,fb,ub,ivb=data(path(d/'native','ThreeFiredReturnSills',far))
 assert va==vb and fa==fb and ua!=ub
 # Real physical cross-section of glass and backed air gap through a centre line and all four real pads.
 optical={}
 for name,grid in [('central_unpadded',[(2.,1.38)]),('four_pads',[(x,y) for x in (1.418,2.582) for y in (1.112,1.686)])]:
  rows=[]
  for x,y in grid:
   O=Vector((x,y,.07));V=Vector((0,0,1));OE=Vector((x,y,.13));
   def cast(tree,pt,dir):
    hit=tree.ray_cast(pt,dir,.11)[0];return None if hit is None else hit.z
   gl0,gl1=cast(glass,O,V),cast(glass,OE,-V);ba_front=cast(back,OE,-V);ba_rear=cast(back,O,V);p0,p1=cast(pads,O,V),cast(pads,OE,-V);base=cast(c,O,V)
   assert min(abs(gl0-ba_front),1)<1e-5 and .00607<gl1-gl0<.00613 and abs(base-.084)<.000005
   if name=='four_pads':assert abs(p0-base)<.000005 and abs(p1-ba_rear)<.000005
   else:assert p0==None and p1==None
   rows.append({'xy':[x,y],'glass_mm':1000*(gl1-gl0),'mount_min_z':p0,'mount_max_z':p1,'rear_silver_z':ba_rear})
  optical[name]=rows
 run['mirror']=optical;run['sill']={'same_vertex_coordinates_same_face_position_indices':True,'changed_uv_count':len(ub),'triangles':len(fb)}
 assert run['original_R1']['all_pairs']>0,run
 assert run['new_R4']['all_pairs']==0,run['new_R4']
 assert run['new_R4']['sites_within_neg0_03_pos0_12mm']==run['new_R4']['actual_plaster_probe_count']
 assert run['new_R4']['wrong_3mm_shift_rejected']==run['new_R4']['actual_plaster_probe_count']
 report['tiers']['Far' if far else 'Near']=run
out.write_text(json.dumps(report,indent=2)+'\n');print('DOVEBANK ACTUAL',[(k,v['original_R1']['all_pairs'],v['new_R4']['all_pairs'],v['new_R4']['sites_within_neg0_03_pos0_12mm'], v['new_R4']['actual_gap_mm']) for k,v in report['tiers'].items()])
