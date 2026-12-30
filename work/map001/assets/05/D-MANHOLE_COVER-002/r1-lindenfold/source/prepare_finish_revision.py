from pathlib import Path
import os,shutil,sys
r=Path(sys.argv[1]).resolve()
def update(p,s):
 q=p.with_suffix(p.suffix+'.working');q.write_text(s);os.replace(q,p)
p0=r/'source/r1-finish-controls';p0.mkdir(exist_ok=True)
for role,rough,metal,n in [('CoverFace',1.,.76,.88),('OuterCasting',.89,.83,.72),('LeafRelief',.82,.87,.54)]:
 p=r/'production/finish'/('MAT_Lindenfold_'+role+'.tres');s=p.read_text()
 if 'finish-r11/' in s:continue
 shutil.copyfile(p,p0/p.name);s=s.replace('finish/Lindenfold_face_base.jpg','finish-r11/Lindenfold_cast_base.jpg').replace('finish/Lindenfold_face_rough.png','finish-r11/Lindenfold_cast_rough.jpg').replace('res://textures/TEX_URB_Zinc_Weathered_001_NormalGL.png','res://lindenfold/finish-r11/Lindenfold_cast_normal.jpg').replace('metallic = 0.86','metallic = '+str(metal)).replace('normal_scale = 0.36','normal_scale = '+str(n)).replace('roughness = 1.0','roughness = '+str(rough));update(p,s)
p=r/'tests/verify_lindenfold_native.gd';s=p.read_text()
if 'R11 exact' not in s:
 shutil.copyfile(p,p0/p.name);s=s.replace('   for im in [mat.albedo_texture', '''   if role in ["CoverFace","OuterCasting","LeafRelief"]:
    ck(mat.albedo_texture.resource_path=="res://lindenfold/finish-r11/Lindenfold_cast_base.jpg","R11 exact cast base readback")
    ck(mat.roughness_texture.resource_path=="res://lindenfold/finish-r11/Lindenfold_cast_rough.jpg","R11 exact cast roughness readback")
    ck(mat.normal_texture.resource_path=="res://lindenfold/finish-r11/Lindenfold_cast_normal.jpg","R11 exact new physical-scale surface normal source")
    ck(mat.albedo_texture.get_width()==768 and mat.normal_texture.get_width()==768 and mat.roughness_texture.get_width()==768,"R11 imported original 768px textures")
    ck(mat.normal_scale>.50 and mat.normal_scale<.90,"R11 actual role-dependent normal response")
   for im in [mat.albedo_texture''').replace('four concrete, three original zinc maps and two localized finish maps','four concrete, two original zinc and three localized cast-finish maps');update(p,s)
