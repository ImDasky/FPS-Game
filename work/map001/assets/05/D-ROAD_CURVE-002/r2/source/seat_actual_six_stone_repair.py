"""D-ROAD_CURVE-002 R2 original game environment: re-seat a single paired 1m limestone section in the central outside curb as six authentic retained Burnet granite setts (including the actual fitted dutchman, bedding and lip returns). Underlying Darrow road, other bays, startup, collision and beams of travel stay unchanged. No texture grade to fake an interrupted silhouette."""
import numpy as np, json, re, hashlib,struct,tempfile,argparse,sys,math
from pathlib import Path
from PIL import Image
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def parse_obj(p,allow,atlas):
 pos=[];uv=[];norm=[];groups={};group=None
 for s in p.open():
  l=s.strip().split()
  if not l:continue
  if l[0]=='v':pos.append(np.array(l[1:4],float))
  elif l[0]=='vt':uv.append([float(l[1]),1-float(l[2])])
  elif l[0]=='vn':norm.append(np.array(l[1:4],float))
  elif l[0]=='g':group=l[1];groups[group]=[]
  elif l[0]=='f' and allow(group):
   assert len(l)==4;fs=[]
   for k in l[1:]:
    ii=tuple(int(q)-1 for q in k.split('/'));assert ii[0]==ii[1]==ii[2];fs.append(ii[0])
   groups[group].append(fs)
 pos=np.asarray(pos);uv=np.asarray(uv);norm=np.asarray(norm);out=[];stats={}
 for name,fs in groups.items():
  if not fs:continue
  f=np.array(fs);pp=pos[f];tx=uv[f];nn=norm[f];face0=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]);assert (np.sum(face0*nn[:,0],axis=1)>0).all()
  # Original OBJ clamps a few service cut faces to one atlas row. Reopen their actual finite stock cell with a metric projection on their physically dominant face. No new painted/grained texture or changed geometry.
  def uvdet(tx):
   t=tx[:,1]-tx[:,0];s=tx[:,2]-tx[:,0];return t[:,0]*s[:,1]-t[:,1]*s[:,0]
  bad=abs(uvdet(tx))<1e-12;lim=list(np.where(bad)[0])
  if lim:
   assert name.startswith('Existing_sett_')or name.startswith('Removable_');slot=int(name[-2:])-1 if name.startswith('Existing_sett_')else 12;orig=np.array(atlas['selected'][slot]['atlas_origin_px'],float);ext=np.array(atlas['tile_px'],float);size=np.array(atlas['atlas_dimensions'],float)
   for k in lim:
    d=np.argmax(abs(face0[k]));axes=[[2,1],[0,2],[0,1]][d];offset=pp[k][:,axes]*np.array([1.,-1.]);offset-=offset.mean(axis=0);offset*=1024.;extent=np.ptp(offset,axis=0);ratio=min(1.,*( (ext-8)/np.maximum(1e-20,extent)));offset*=ratio;center=np.clip(tx[k].mean(axis=0)*size,orig+3-offset.min(axis=0),orig+ext-3-offset.max(axis=0));tx[k]=(center+offset)/size
    assert ((tx[k]*size)>=(orig+2)).all() and ((tx[k]*size)<=(orig+ext-2)).all()
  area=uvdet(tx);assert np.min(abs(area))>1e-12,(name,area.min())
  # Mean source tangent within truly shared vertices (material normal, orientation, exact texture position); never blend across inverted UV or a physical chip.
  et=pp[:,1]-pp[:,0];ef=pp[:,2]-pp[:,0];t=tx[:,1]-tx[:,0];s=tx[:,2]-tx[:,0];tn=(et*s[:,1,None]-ef*t[:,1,None])/area[:,None];bn=(ef*t[:,0,None]-et*s[:,0,None])/area[:,None];sg=np.sign(np.sum(np.cross(nn[:,0],tn)*bn,axis=1));assert np.all(sg!=0)
  data=np.concatenate([pp,nn,tx,np.broadcast_to(sg[:,None,None],(len(f),3,1))],axis=2);u,iv=np.unique(np.round(data.reshape(-1,9),8),axis=0,return_inverse=True);face=iv.reshape(-1,3);tan=np.zeros((len(u),3));ww=np.linalg.norm(face0,axis=1);tn/=np.maximum(1e-20,np.linalg.norm(tn,axis=1))[:,None];np.add.at(tan,face.ravel(),np.repeat(tn*ww[:,None],3,axis=0));normals=u[:,3:6];tan-=normals*np.sum(tan*normals,axis=1)[:,None];l=np.linalg.norm(tan,axis=1);assert l.min()>1e-15,(name,l.min());tan/=l[:,None]
  v=np.column_stack((u[:,:8],tan,u[:,8]));# map the first/last physical granite faces to the source limestone joint faces, not an estimated length.
  sc=(2.997-1.003)/(1.986-.003);off=1.003-.003*sc;v[:,2]=v[:,2]*sc-off;v[:,5]/=sc;v[:,3:6]/=np.linalg.norm(v[:,3:6],axis=1)[:,None];v[:,10]*=sc;v[:,8:11]-=v[:,3:6]*np.sum(v[:,3:6]*v[:,8:11],axis=1)[:,None];v[:,8:11]/=np.linalg.norm(v[:,8:11],axis=1)[:,None];out.append((v,face))
  stats[name]={'source_untouched_triangles':len(f),'source_bounded_UV_clips_repaired_in_same_stone_crop':len(lim),'source_y_range_of_original_clips_m':None if not lim else list(map(float,[pp[bad,:,1].min(),pp[bad,:,1].max()])),'source_original_z_range_m':[-float(pp[:,:,2].max()),-float(pp[:,:,2].min())]}
 return out,stats
def join(parts):
 vs=[];fs=[];n=0
 for v,f in parts:vs.append(v);fs.append(f+n);n+=len(v)
 return np.vstack(vs),np.vstack(fs)
def pack(p,out,foundation,stock):
 raw=p.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);chunk=raw[20+n:];g['scenes']=[{'nodes':[0]}];g['asset']['generator']='Darrow Crescent R2 // real Burnet six stone inset and physical pocket, original scenery';g['nodes'][0]['name']='OuterCurb';g['meshes'][0]['name']='DarrowResetOuterCurb';assert len(g['nodes'])==1
 ft={'Limestone':('MAT_URB_Curb_Limestone.tres',1),'CurbJoint':('MAT_URB_Curb_Joint.tres',0)};g['images']=[];g['textures']=[];g['samplers']=[{'minFilter':9987,'magFilter':9729,'wrapS':n,'wrapT':n}for n in [10497,33071]];pins={};ts={}
 for m in g['materials']:
  name=m['name'];fine=name=='ResetGranite'
  if fine:
   uri=['../burnet-stock/maps/'+k for k in ['Color.png','NormalGL.png','ORM.png','ORM.png']];sam=1;normal=.66;clamp=True;col=[1.]*4;files=[stock/'maps'/Path(i).name for i in uri]
  else:
   source=(foundation/ft[name][0]).read_text();ar=sorted(re.findall(r'path="res://textures/([^"]+)" id="([0-9]+)"',source),key=lambda pair:pair[1]);assert len(ar)==4;uri=['../textures/'+o[0]for o in ar];files=[foundation/'textures'/o[0]for o in ar];sam=ft[name][1];normal=float(re.search(r'normal_scale = ([.0-9]+)',source).group(1));mt=re.search(r'albedo_color = Color\(([^)]+)',source);col=list(map(float,mt.group(1).split(',')))if mt else [1.]*4
  t=[]
  for u,f in zip(uri,files):
   key=u,sam
   if key not in ts:
    idx=len(g['images']);g['images'].append({'uri':u});ts[key]=len(g['textures']);g['textures'].append({'source':idx,'sampler':sam})
   t.append(ts[key]);pins[u]={'sha256':sha(f),'pixels':list(Image.open(f).size)}
  m.update(pbrMetallicRoughness={'baseColorFactor':col,'baseColorTexture':{'index':t[0]},'metallicFactor':0.,'roughnessFactor':1.,'metallicRoughnessTexture':{'index':t[2]}},normalTexture={'index':t[1],'scale':normal},occlusionTexture={'index':t[3]})
 j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4);out.write_bytes(struct.pack('<III',0x46546c67,2,20+len(j)+len(chunk))+struct.pack('<II',len(j),0x4e4f534a)+j+chunk);return pins
def main():
 p=argparse.ArgumentParser()
 for k in ['foundation','r3','r4','darrow-source','curve-source','out']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();sys.path[:0]=[str(x.resolve())for x in [a.darrow_source,a.curve_source]];import physical_darrow as D,build_curve as P
 atlas=json.loads((a.r3/'evidence/registered-original-granite-atlas.json').read_bytes());rep={'ID':'D-ROAD_CURVE-002 R2','scope':'Only two middle limestone stones in the central 4m bay on outside replaced by six existing actual scanned granite setts, 1 original repair plug and 3 original recessed pointing returns. One physical source repair one bank, not six new deliverables. No alterations to natives of any other bay, road surface, approach or collision.','metres_exact_source_faces_t':[1.003,2.997],'metres_original_granite_cut_face_limits':[.003,1.986],'original_source_coordinate_metric':'Only longitudinal affine fit 1.994/1.983; change under 0.56%. Sett relief, transverse and vertical geometry preserved. All seven true stone bodies have finite actual material registers.','tiers':{}}
 for tier,n in [('Near',16),('Far',8)]:
  orig=P.read(a.foundation/('D-CURB-001-'+tier+'.glb'));vs,fs=orig[0];t=-vs[fs,2].mean(axis=1);ends=(t<1)|(t>3);limestone=(vs,fs[ends]);v,f=orig[1];station=np.round(-v[f,2].mean(axis=1)).astype(int);mortar=[(v,f[station!=2])];roles={};gran=[];pins={}
  for fn,ok,target,base in [('OldWorkedGranite',lambda g:g in ['Existing_sett_%02d'%i for i in range(1,7)],gran,a.r3),('CroppedDutchman',lambda g:True,gran,a.r3),('SeatedJoints',lambda g:g=='Dutchman_actual_bed'or g in ['Mortar_bedding_%02d'%i for i in range(1,6)],mortar,a.r3),('PointedRepairReturns',lambda g:True,mortar,a.r4)]:
   source=base/'production'/(fn+'-'+tier+'.obj');parts,meta=parse_obj(source,ok,atlas);target.extend(parts);roles.update(meta);pins[source.name]=sha(source)
  assert len(roles)==16;pieces=[limestone,join(gran),join(mortar)];parts=[];diag={}
  for nm,(v,f)in zip(['Limestone','ResetGranite','CurbJoint'],pieces):
   pre,ff,_=P.subd(P.prep(v,'outer',n),f,n);parts.append([pre,D.local_warp(pre,8),ff]);diag[nm]=len(ff)
  parts,charts=P.add_charts(parts);P.MATERIALS={'OuterCurb':['Limestone','ResetGranite','CurbJoint']}
  with tempfile.TemporaryDirectory()as td:
   tmp=Path(td);P.write(tier,[('OuterCurb',parts)],tmp);out=a.out/('DarrowResetOuter-'+tier+'.glb');ims=pack(tmp/('PalmerTurn-'+tier+'.glb'),out,a.foundation,a.r3/'production')
  rep['tiers'][tier]={'sha256':sha(out),'bytes':out.stat().st_size,'source_obj_pins':pins,'source_2k_scan_atlas_as_actually_packed':ims,'ended_limestone_bodies':2,'six_original_setts_one_dutchman':roles,'after_optimized_actual_triangles_by_role':diag,'uv2':charts};print(tier,diag,charts,flush=True)
 (a.out/'Darrow-R2-source-register.json').write_text(json.dumps(rep,indent=2)+'\n')
if __name__=='__main__':main()
