"""Non-destructive R2 native fixture: both R1 and R2 remain instantiated separately for real negative reference readings. R2 references existing current K-METAL-005 and R1 texture resources, not duplicate images."""
from pathlib import Path
import sys,argparse,shutil,hashlib,json
def cp(s,t):t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(s,t)
def materialize(r1,r2):
 src=r1/'production';dst=r2/'production'
 s=(src/'hollis_lod.gd').read_text().replace('const ZINC = preload("res://MAT_URB_Zinc_Weathered_001.tres")','const RECEIVER = preload("res://map001_merrow/MAT_URB_Merrow_SharedIron.tres")').replace('else ZINC','else RECEIVER');(dst/'hollis_r2_lod.gd').write_text(s)
 for fn0,fn1 in [('PF_URB_Hollis_Utility_Road_4m.tscn','PF_URB_Hollis_Utility_Road_4m_R2.tscn'),('PF_Map001_Hollis_Street_Proof.tscn','PF_Map001_Hollis_Street_Proof_R2.tscn')]:
  s=(src/fn0).read_text().replace('res://hollis/Hollis-','res://hollis_r2/Hollis-').replace('res://hollis/hollis_lod.gd','res://hollis_r2/hollis_r2_lod.gd').replace('res://hollis/PF_URB_Hollis_Utility_Road_4m.tscn','res://hollis_r2/PF_URB_Hollis_Utility_Road_4m_R2.tscn');(dst/fn1).write_text(s)
def stage(r2,host,iron,shader):
 q=host/'map001_merrow';q.mkdir(exist_ok=True);cp(shader,q/'MerrowOxidizedIron.gdshader')
 for name in ['MAT_URB_Merrow_SharedIron.tres','Merrow_Skin_BaseColor.png','Merrow_Skin_NormalGL.png','Merrow_Skin_AO_Rough_Metal.png']:cp(iron/name,q/name)
 for p in (r2/'production').glob('*'):
  if p.is_file() and p.suffix in ['.gd','.glb','.tscn']:cp(p,host/'hollis_r2'/p.name)
 for p in (r2/'tests').glob('*.gd'):cp(p,host/p.name)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ['r1','r2','iron','shader','host']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();materialize(a.r1,a.r2);stage(a.r2,a.host,a.iron,a.shader)
