"""Exact previous Brackenwell plaster-only incoming phase 0.5 companion. Original outgoing plaster, core, wood, collision unchanged. Existing authentic height sampled with the proper new UV phase, no stretching or new material."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
D=Path(__file__).resolve().parents[1];N=D/'native';N.mkdir(exist_ok=True)
H,old_method,corner_method,base_native=map(Path,sys.argv[1:5]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(corner_method)=='44175c0899eef87184f65adb634eb23ee20eac23640ea035f3bf76549cdb78aa';assert sha(old_method)=='d16306798511462c29b17f9b6e12d0b03df84c76932ba995b2919c4b05810529';assert sha(H)=='a0d14e98958dd64b0432478dc36f8c65f1f8687b68734cfc6ddcd03615ad692e'
src=corner_method.read_text().split("core=Mesh('Core')")[0];assert src.count('u=(nom+2 if stage==0 else nom+front-.5)/2')==1
# Incoming source face period unaltered. Shift actual material UV and actual height sampling together.
src=src.replace('u=(nom+2 if stage==0 else nom+front-.5)/2','u=(nom+3 if stage==0 else nom+front-.5)/2')
args=sys.argv[:];sys.argv=['form',str(H),str(old_method)];ctx={'__file__':str(Path(__file__).resolve())};exec(compile(src,str(corner_method),'exec'),ctx);sys.argv=args
Mesh=ctx['Mesh'];plaster_leg=ctx['plaster_leg'];write=ctx['write'];roles=ctx['roles'];proof={}
def read(p):
 v=[];uv=[];f=[];ft=[];s=[];g=0
 for l in p.read_text().splitlines():
  a=l.split()
  if not a:continue
  if a[0]=='v':v.append([float(x)for x in a[1:]])
  if a[0]=='vt':uv.append([float(x)for x in a[1:]])
  if a[0]=='s':g=0 if a[1]=='off' else int(a[1])
  if a[0]=='f':
   t=[list(map(int,x.split('/')))for x in a[1:]];f.append([x[0]-1 for x in t]);ft.append([x[1]-1 for x in t]);s.append(g)
 return np.asarray(v),np.asarray(uv),np.asarray(f),np.asarray(ft),np.asarray(s)
base=json.loads((base_native/'geometry.json').read_text())
for tier,step in [('Near',.036),('Far',.10)]:
 m=Mesh('PlasterIncomingPhase'+tier)
 for stage in [0,1]:
  plaster_leg(m,'actual_photogrammetry_outer_plaster_leg'+str(stage),stage,1.012,3,.150,.108,step)
  plaster_leg(m,'actual_photogrammetry_rear_plaster_leg'+str(stage),stage,0,3,0,.008,step)
 name='PlasterIncomingPhase'+tier;write(m,name);original=base['roles']['Plaster'+tier];orig=base_native/original['file'];assert sha(orig)==original['sha256'];new=N/roles[name]['file']
 a,au,af,at,asm=read(orig);b,bu,bf,bt,bsm=read(new)
 assert np.array_equal(af,bf)and np.array_equal(asm,bsm)and len(a)==len(b)
 # Components 0/1 incoming, 2/3 outgoing. Actual exported indexed triangles and per-face UVs, not approximate derived source.
 iv=sum(p['vertices']for p in original['parts'][:2]);it=sum(p['triangles']for p in original['parts'][:2]);assert (a[iv:]==b[iv:]).all() and (au[at[it:]]==bu[bt[it:]]).all()
 assert np.array_equal(a[:iv,1],b[:iv,1]);face=np.flatnonzero((asm==1)&(np.arange(len(asm))<it));diff=bu[bt[face]]-au[at[face]];assert np.max(np.abs(diff[:,:,0]-.5))<1e-7 and np.max(np.abs(diff[:,:,1]))<1e-9
 # At exact incoming socket x=0 and actual 45-degree miter x+z=.5, full physical fade ensures geometry unchanged.
 end=(np.abs(a[:iv,0])<1e-8)|(np.abs(a[:iv,0]+a[:iv,2]-.5)<1e-8)
 assert np.array_equal(a[:iv][end],b[:iv][end])
 d=np.linalg.norm(a[:iv]-b[:iv],axis=1)
 proof[tier]={'original_sha256':sha(orig),'new_sha256':sha(new),'same_source_vertex_count':len(a),'same_source_triangle_indices':True,'incoming_changed_vertices':int((d>1e-9).sum()),'incoming_physical_max_displacement_change_mm':float(d.max()*1000),'incoming_end_or_miter_vertices_exact':int(end.sum()),'outgoing_source_vertices_exact':len(a)-iv,'outgoing_face_uvs_bit_exact':len(af)-it,'authentic_incoming_front_surface_phase_shift_modulo':.5,'no_y_or_scale_change':True}
out={'asset':'A-CORNER-006 Brackenwell phase companion','scope':'Separate actual two-plaster-role inherited phase companion. Incoming true UV +0.5 tile and matching actual height data resample, original outgoing source geometry and UV exact. Original corner core, wood, collision untouched. No new baseline or complete room.','roles':roles,'proof':proof,'original_corner_method_sha256':sha(corner_method),'actual_original_source_height_sha256':sha(H)}
(N/'geometry.json').write_text(json.dumps(out,indent=2)+'\n');print('INCOMING_PHASE_COMPANION',proof)
