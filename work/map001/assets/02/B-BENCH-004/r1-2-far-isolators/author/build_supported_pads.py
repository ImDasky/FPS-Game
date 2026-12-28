"""Replace only the 36 Far compression isolator meshes with closed twelve-triangle blocks governed by originals' measured extrema. The original vertical extent, angular construction datum and all contacts remain fixed; the actual .42mm bevel remains on the near asset. This does not remove pads from visible approaches. Usage: build_supported_pads.py ROOT_BASE_R1_AUTHOR_DIR CLEAN_R11_NATIVE_DIR OUTPUT_DIR."""
from pathlib import Path
import json,hashlib,sys,numpy as np
src=Path(sys.argv[1]);sys.path.insert(0,str(src));import geometry as g
native=Path(sys.argv[2]);out=Path(sys.argv[3]);root=out.parent;old=native/'Map001/Props/B-BENCH-004/meshes/SM_Nerlow_rubber_Far.obj';raw=old.read_bytes();assert hashlib.sha256(raw).hexdigest()=='987f1870027264a90e3020277b34780a7ac7efb4318e225baed688bb5e5c7540'
g.A=out/'Map001/Props/B-BENCH-004';spec=[];ps=[];report=[]
for i in range(g.N):
 a=-g.HALF+(i+.5)*g.PITCH
 for j,rz in enumerate(g.RAILS):
  label=f'Isolation_button_{i:02d}_{j}';b=g.boxes(label,'rubber',a,g.seat_bot(rz)-.7,38.,2.3,rz,27.,.42,True);v,f,ns,r0=b.inspect();local=g.local(v*1000.,a);v0,v1=local.min(0),local.max(0);p=g.unit_part(label,'rubber',a);verts=[]
  for y in [v0[1],v1[1]]:verts.append([p.at(g.vec(a,x,y,z))for x,z in [(v0[0],v0[2]),(v1[0],v0[2]),(v1[0],v1[2]),(v0[0],v1[2])]])
  bot,top=verts;p.bridge(bot,top);p.tri(bot[0],bot[2],bot[1]);p.tri(bot[0],bot[3],bot[2]);p.tri(top[0],top[1],top[2]);p.tri(top[0],top[2],top[3]);g.orient(p);vv,ff,nn,new=p.inspect();c=g.local(vv*1000.,a);e=np.max(np.abs(np.r_[local.min(0),local.max(0)]-np.r_[c.min(0),c.max(0)]));assert len(f)==64 and len(ff)==12 and e<.000015
  ps.append(p);report.append(dict(physical_original=label,actual_control_source_triangles=len(f),actual_changed_closed_triangles=len(ff),max_local_envelope_difference_mm=e,height_mm=float(np.ptp(c[:,1])),width_mm=float(np.ptp(c[:,0])),depth_mm=float(np.ptp(c[:,2])),closed_euler=new['euler']))
outrec=g.write_tier('Far',ps);summ={'asset_id':'B-BENCH-004','affected':'Far isolator geometry only. Original R1.1 Near mesh, all materials/UV for long grain and true timber ends, seating, collision, pavement and all other mesh bytes are unchanged. No implied GPU FPS.', 'removed_subpixel_detail':'Only the 0.42mm edge rolling on very small Far isolators, retained on Near. All 36 press surfaces and body volumes retained.','old_role':2304,'new_role':outrec['triangles'],'old_full_far':7112,'new_full_far':7112-2304+outrec['triangles'],'near':41160,'parts':report,'result_files':outrec['files']};(root/'proof/closed-hardware-sources.json').write_text(json.dumps(summ,indent=2)+'\n');print('NERLOW_FAR',summ['old_full_far'],summ['new_full_far'],max(x['max_local_envelope_difference_mm']for x in report))
t=(native/'verify_nerlow.gd').read_text();assert t.count('else 7112')==1;t=t.replace('else 7112','else 5240');t=t.replace('  var top_count=0;', '''  var padcount=v.get_node(tier+"_rubber").mesh.get_faces().size()/3
  ck(padcount==(3456 if tier=="Near" else 432),tier+" true resolved separate physical isolator mesh count after far-only optimization")
  var top_count=0;''');(out/'verify_nerlow.gd').write_text(t)
