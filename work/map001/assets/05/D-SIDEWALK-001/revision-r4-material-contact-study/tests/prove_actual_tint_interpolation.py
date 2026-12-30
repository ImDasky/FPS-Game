from pathlib import Path
import sys,json,hashlib,ast,math,numpy as np
root,r,a=map(lambda p:Path(p).resolve(),sys.argv[1:4]);sys.path.insert(0,str(r/'source'));from sediment_model import tint
h=root/'source/D-GRATE-003/r1-glenwick/tests/render_actual_glenwick.py';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(h)=='9c3ef2504724c3f8cda88a52aa17da4f59655f67f31ad9ea2b76a6dfb73eb4b1';m=ast.parse(h.read_text());import struct;exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef) and n.name=='read'],type_ignores=[]),str(h),'exec'))
reg=json.loads((r/'source/exact-input-register.json').read_text());p=reg['existing_exact_pins'];field=reg['source_field_20x20']
def source(key,offset,role):
 q=root/p[key]['relative_source'];assert sha(q)==p[key]['sha256'];objs=read(q)
 if role=='slab':attrs,idx=list(objs.values())[0][0]
 else:attrs,idx=next(v for n,v in objs.items()if n.startswith('ReceiverCastSlab'))[0]
 pos=attrs['POSITION'].copy();pos[:,2]+=offset
 col=tint(pos,field)[:,:3]
 v=pos[idx].astype(float);c=col[idx]
 aa=v[:,0][:,[0,2]];d1=v[:,1][:,[0,2]]-aa;d2=v[:,2][:,[0,2]]-aa
 det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0];good=np.abs(det)>1e-12
 def probe(x,z):
  ss=np.array([x,z])-aa
  u=np.zeros(len(det));v0=u.copy();u[good]=(ss[good,0]*d2[good,1]-ss[good,1]*d2[good,0])/det[good];v0[good]=(d1[good,0]*ss[good,1]-d1[good,1]*ss[good,0])/det[good]
  ok=good & (u>=-1e-6)&(v0>=-1e-6)&(u+v0<=1.000001)
  ii=np.where(ok)[0]
  if not len(ii):return None
  heights=v[ii,0,1]*(1-u[ii]-v0[ii])+v[ii,1,1]*u[ii]+v[ii,2,1]*v0[ii]
  k=ii[np.argmax(heights)]
  return c[k,0]*(1-u[k]-v0[k])+c[k,1]*u[k]+c[k,2]*v0[k]
 return probe
probe={}
for key,off,name in [('D-SIDEWALK-001',4,'before'),('D-SIDEWALK-001',0,'center'),('glenwick/Glenwick',-4,'after')]:
 for tier in ['Near','Far']:probe[name,tier]=source(key+'-'+tier+'.glb',off,'cut'if name=='after'else'slab')
rows=[];fails=[];cnt=0
# Actual interpolated color of near/far triangles at same cast coordinates. Exclude
# original mortar openings; current candidate never places a tint on joint material.
for n,offset in [('before',4),('center',0),('after',-4)]:
 arr=[];miss=0
 for x in np.linspace(.21,1.99,39):
  for zlocal in np.linspace(-3.98,-.02,45):
   if abs(zlocal+2)<.008 or n=='after' and .52<x<1.68 and -1.24<zlocal<-.76:continue
   z=zlocal+offset;aa=probe[n,'Near'](x,z);bb=probe[n,'Far'](x,z);cnt+=1
   if aa is None or bb is None:miss+=1;continue
   arr.append(float(np.max(np.abs(aa-bb))))
 rows.append({'receiver':n,'actual_tier_samples':len(arr),'missing_original_probe':miss,'linear_rgb_near_far_abs_max':max(arr),'p95':float(np.percentile(arr,95))})
 if miss or max(arr)>.08:fails.append(rows[-1])
# Direct paired material continuity across all four actual mixed tiers, each both
# 4mm from actual joint plane to avoid the separate original mortar material.
seams={}
for name,l,rname,z in [('north','before','center',0.),('south','center','after',-4.)]:
 for t1 in ['Near','Far']:
  for t2 in ['Near','Far']:
   arr=[];miss=0
   for x in np.linspace(.203,1.997,69):
    aa=probe[l,t1](x,z+.004);bb=probe[rname,t2](x,z-.004);cnt+=1
    if aa is None or bb is None:miss+=1;continue
    arr.append(float(np.max(np.abs(aa-bb))))
   d={'samples':len(arr),'missing':miss,'max_linear_color_difference':max(arr),'p95':float(np.percentile(arr,95))}
   seams[name+'_'+t1+'_'+t2]=d
   if miss or max(arr)>.05:fails.append(d)
report={'scope':'Actual already archived original stock and cut receiver source triangles, emitted native-equivalent packed 8-bit linear vertex tint interpolation. All geometry remains original. Material appearance only, no real world infrastructure design or native GPU claim.','source_samples':cnt,'mixed_near_far':rows,'paired_material_join_modes':seams,'failures':fails,'status':'PASS'if not fails else'HOLD'}
(r/'evidence/actual-tint-interpolation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));sys.exit(1 if fails else 0)
