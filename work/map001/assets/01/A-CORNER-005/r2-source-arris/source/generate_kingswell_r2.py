"""Exact source-locked R1.1 to R2 targeted physical source-derived corner arris/raked-bed study.
Usage: python generate_kingswell_r2.py <original brick source dir> <original plaster source dir>
No original file edited; only changed BrickNear/Far and Mortar source bodies copied from reproducible temp run.
"""
import json,sys,hashlib,tempfile,subprocess,os,shutil
from pathlib import Path
D=Path(__file__).resolve().parents[1];R=D.parent/'r1-kingswell';P=D.parent/'r1.1-soldier-depth';N=D/'native'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=R/'source/form_kingswell.py';assert sha(src)=='e12232af080df9ad80a9b051ebe603fe624334ffd0f1b707860d71c316898ed2'
assert sha(P/'native/source-dimensions.json')=='8df413d0f9153fad811603fcec975197dc4cf7ffbd9cae8514dff042be364cbd'
s=src.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
# Preserve the exact accepted R1.1 localized depth correction, not the superseded intersecting R1.
replace('lo=[l,y0,q-d],hi=[h,y1,q]','lo=[l,y0,q-(.065 if soldier and i==len(fs)-1 else d)],hi=[h,y1,q]')
replace('lo=[xmax-d,y0,l],hi=[xmax,y1,h]','lo=[xmax-(.065 if soldier and i==len(ss)-1 else d),y0,l],hi=[xmax,y1,h]')
replace('L,_=label(binary_erosion(~m,iterations=2))','L,_=label(binary_erosion(~m,iterations=2))\nimport arris_rake_kernel as A\nA.configure(L,H)')
replace("mortar=K.Mesh('RealMortarJoints')","mortar=K.Mesh('RealMortarJoints');rake_details=[]")
replace('def box(mes,name,lo,hi,rect):\n x,y,z=lo;', '''def box(mes,name,lo,hi,rect):
 if A.mortar_target(name,beds,heads):
  rake_details.append(A.raked_joint(mes,name,lo,hi,rect,chart,lambda uv: K.sample(H,uv)))
  return
 x,y,z=lo;''')
replace("cF=crop(dim[0],isSoldier,index,0);cS=crop(dim[2],isSoldier,index,1)","cF=crop(dim[0],isSoldier,index,0);cS=crop(dim[2],isSoldier,index,1)\n chips=(A.chips_for(cF,brick,2) if brick['front'] else [])+(A.chips_for(cS,brick,0) if brick['side'] else []);extra_axes=A.axis_positions(chips,brick,tier)")
replace('for l,h in zip(lo,hi):','for ai,(l,h) in enumerate(zip(lo,hi)):')
replace('axes.append(np.unique(np.round(np.r_[extra,inner],8)))','axes.append(A.merge_axis(np.unique(np.round(np.r_[extra,inner],8)),extra_axes[ai],tier))')
replace('q=len(verts);lookup[key]=q;verts.append(v);raw.append(p);return q','v=A.deform(p,v,lo,hi,r,chips)\n  q=len(verts);lookup[key]=q;verts.append(v);raw.append(p);return q')
replace("bevel_radius_m=r,bounds_m=","bevel_radius_m=r,source_arris_events=chips,bounds_m=")
replace("layout=layout,rows=rowdata,bed_joints=beds,head_joints=heads,roles=roles,scope=","layout=layout,rows=rowdata,bed_joints=beds,head_joints=heads,roles=roles,localized_R2={'selected_rows':sorted(A.ROWS),'real_raked_joint_components':rake_details,'explicit_scope':'Photographic segmented original source-edge contour with actual source scan-height supporting samples interpreted into bounded real geometric chips, not precise metrology or random noise. Source PBR/bond/collision unchanged.'},scope=")
with tempfile.TemporaryDirectory(prefix='kingswell-r2-',dir=D) as tmp:
 t=Path(tmp);script=t/'form_corrected.py';script.write_text(s);out=t/'native'
 env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(D/'source'),str(R/'source')]))
 subprocess.run([sys.executable,str(script),sys.argv[1],sys.argv[2],str(out)],env=env,check=True)
 oldj=json.loads((P/'native/source-dimensions.json').read_text());j=json.loads((out/'source-dimensions.json').read_text())
 assert oldj['layout']==j['layout'] and oldj['rows']==j['rows'] and oldj['bed_joints']==j['bed_joints'] and oldj['head_joints']==j['head_joints']
 changed={};same={}
 for role in oldj['roles']:
  oldroot=P/'native' if role in ('BrickNear','BrickFar') else R/'native';a=oldroot/oldj['roles'][role]['file'];b=out/j['roles'][role]['file']
  if role in ('BrickNear','BrickFar','Mortar'):
   assert sha(a)!=sha(b);shutil.copy2(b,N/b.name);changed[role]={'R11_sha256':sha(a),'R2_sha256':sha(b),'near_far_delta':j['roles'][role]['triangles']-oldj['roles'][role]['triangles']}
  else:
   assert a.read_bytes()==b.read_bytes(),role;same[role]={'file':a.name,'sha256':sha(a)}
 # Bounded performance cost for representative area only (measured geometry counts, not FPS).
 assert j['roles']['BrickNear']['triangles']<oldj['roles']['BrickNear']['triangles']*1.22
 assert j['roles']['BrickFar']['triangles']<oldj['roles']['BrickFar']['triangles']*1.15
 j['revision']='R2 localized physical original-source arris/mortar study'
 j['R11_source_dimensions_sha256']=sha(P/'native/source-dimensions.json');j['R11_unchanged_nonbrick_meshes']=same;j['R11_changed_geometry_only']=changed
 (N/'source-dimensions.json').write_text(json.dumps(j,indent=2)+'\n')
 print('ACTUAL_CHANGED',changed,'rake_components',len(j['localized_R2']['real_raked_joint_components']),'original bond exact',len(j['layout']))
