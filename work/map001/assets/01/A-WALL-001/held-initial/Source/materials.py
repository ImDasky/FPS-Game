"""Original 2k shared texture package. No external photography; all features authored."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
P=Path(__file__).resolve().parent/"Maps";P.mkdir(exist_ok=False)
N=2048
PI=16
SK=512
def raw(n,u,v,seed):
 gen=np.random.default_rng(seed)
 data=gen.normal(0.,1.,(v,u)).astype(np.float32)
 yr,xr=np.mgrid[0:n,0:n].astype(np.float32);xr*=u/n;yr*=v/n
 x=xr.astype(np.int32);y=yr.astype(np.int32);fx=xr-x;fy=yr-y
 xy=(1-fy)*((1-fx)*data[y,x]+fx*data[y,(x+1)%u])+fy*((1-fx)*data[(y+1)%v,x]+fx*data[(y+1)%v,(x+1)%u])
 return xy.astype(np.float32)
def pack(file,arr):
 f=P/file
 Image.fromarray(np.clip(np.rint(arr*255.),0,255).astype(np.uint8)).save(f)
 return {"name":file,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()}
def surface(n,kind,seed,pigment,damp):
 f=lambda a,b,i:raw(n,a,b,seed+i)
 d= n/512.
 w=f(round(9*d),round(6*d),8);ox=f(round(15*d),round(21*d),17);g0=f(round(33*d),round(40*d),30)
 g1=f(round(75*d),round(91*d),20);small=f(round(191*d),round(205*d),14)
 pores=(np.maximum(g1*.25+small*.31-.25,0.))**1.43
 grit=(np.maximum(0.,small*.64+ g1*.17-.36))**1.5
 z=(.047*g0+.066*g1+.064*small-.233*pores+.103*grit)
 d0=(np.roll(z,-1,axis=1)-np.roll(z,1,axis=1))*.58
 d1=(np.roll(z,-1,axis=0)-np.roll(z,1,axis=0))*.58
 inv=(1.+d0*d0+d1*d1)**-.5
 normal=np.stack((.5-.5*d0*inv,.5+.5*d1*inv,.5+.5*inv),axis=2)
 if kind=="clay":
  v=1.+.049*w+.026*ox+.029*g0+.017*g1+.018*small-.075*pores+.069*grit
  salt=np.maximum(0.,.37*w+.31*ox-.44)*(.062 if damp else .032)
  br=(.022*ox if not damp else .014*ox)
  rgb=np.array(pigment,dtype=np.float32)[None,None,:]*v[:,:,None]+salt[:,:,None]*np.array([.86,.82,.73],dtype=np.float32)
  rgb[:,:,0]+=br;rgb[:,:,2]-=br*.46
  rough=(.832 if not damp else .873)+.045*w+.023*ox+.040*grit-.05*pores
 else:
  v=1.+.034*w+.026*ox+.025*g0+.017*g1+.024*small-.099*pores+.094*grit
  rgb=np.array(pigment,dtype=np.float32)[None,None,:]*v[:,:,None]
  rough=(.922 if kind=="lime"else .863)+.035*w+.026*g0+.04*grit-.04*pores
 return rgb,np.stack((np.ones_like(rough),np.clip(rough,.62,.99),np.ones_like(rough)),axis=2),normal
pal=[(.569,.326,.236),(.615,.377,.275),(.548,.350,.280),(.628,.428,.318),
 (.599,.392,.290),(.581,.387,.312),(.559,.344,.255),(.586,.421,.330),
 (.615,.412,.305),(.546,.336,.261),(.591,.379,.276),(.594,.413,.322),
 (.528,.342,.270),(.501,.309,.241),(.553,.356,.288),(.520,.329,.253)]
C=np.zeros((3,N,N,3),dtype=np.float32)
for i,q in enumerate(pal):
 x=SK*(i%4); y=SK*(i//4)
 C[:,y:y+SK,x:x+SK,:]=surface(SK,"clay",61233+947*i,q,i>=12)
M={}
for key,Q,strength in [("clay",C,.58),("lime",surface(N,"lime",18731,(.528,.482,.411),False),.55),
                    ("backup",surface(N,"backup",7561,(.562,.531,.477),False),.48)]:
 d={}
 for k,u in zip(("Base","Rough","Normal"),Q):
  d[k]=pack("MAP001-A-"+key+"-"+k+".png",u)
 M[key]={"map_sources":d,"normal_author_strength":strength,"metallic":0.0,
         "texel_resolution":[2048,2048],"stable_material_ID":"map001_arch_"+key+"_m01"}
with (P/"A-WALL-001-Shared-Maps.json").open("x")as f:json.dump({
 "surface_sources_exclusively_original":True,"no_real_photogrammetry":True,"residual_texture_not_replacing_joints":True,
 "neutral_no_material_maps_true":True,"all_materials":M,"clay_atlas":"4x4 512px cells. Interior padded sampling. Last row for moisture-tinted grade-near courses.",
 "shared_by_compatible_Map001_A_bays_pending_independent_review":True},f,indent=2,sort_keys=True);f.write("\n")
