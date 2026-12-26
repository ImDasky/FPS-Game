"""Hydrate exactly the existing Sella/Wood092 shared surface in a clean receiving project.
Ordinary author data only; no network fetch, no cache, no copied image is counted as a new deliverable.
Usage: python hydrate_exact_existing_wood.py verified_Sella_asset_folder detached_Silvo_project_dir
"""
from pathlib import Path
import hashlib,sys,shutil
pins={'MAT_SellaWood.tres': 'bf1d2b3b3ed35486960bf56eaf16e321edaf5e76b37a265831be6b5b58879d22', 'MAT_SellaWood.gdshader': '7f8e47d58c8ef7b5107bcbddb71009e714ce885ecccd3bc8304586fd8d4e094a', 'MAT_SellaWood.gdshader.uid': '59b6dd535122995fa41c1965eb117797c757be5c08f19ca7c34af681fb077b54', 'textures/Wood092_Color.png': 'bd68ea79908d3c5d96fe6c2fb11d74aec5dd12b82051e1f33a2bfb8a07e923c2', 'textures/Wood092_Color.png.import': '0304735b01cf111300c453bf40d1549bb0e3dae9bc1b0b330872de879cbfc480', 'textures/Wood092_Roughness.png': 'eb7eda8a72254bec750a355e4d06f1605eddc7bd6806c006d29f3a2a7799d555', 'textures/Wood092_Roughness.png.import': '46a4d6c49d031a65a553e301c68cce480914c1bbffaf69a0052a4209352a3bec', 'textures/Wood092_NormalGL.png': 'd9213b2897c705dc3a9d754efe76a248721286e7663497563ea3cdcdb2e1dad9', 'textures/Wood092_NormalGL.png.import': 'fcd1b1e93cdc8dacb891a3724e362faa2c9c48a2c702d19d356940a75f3af6db', 'textures/Sella_original_endcut.png': '3f20c4adf749a5299e8a69ee6710f5a2a42240acb0a2d6594bfc12898f2c8d80', 'textures/Sella_original_endcut.png.import': 'b001af4e6efa1558acedd0772b74d0e2bee94c67906ca4eef6aa71db7e891d6a'}
src=Path(sys.argv[1]);dst=Path(sys.argv[2])/'Map001/Props/C-TABLE-003'
for k,h in pins.items():
 p=src/k;assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==h, k
 f=dst/k;f.parent.mkdir(parents=True,exist_ok=True)
 if f.exists():assert hashlib.sha256(f.read_bytes()).hexdigest()==h,'Would not overwrite unrelated dependency: '+str(f)
 else:shutil.copyfile(p,f)
print(len(pins),'exact shared files; four images counted as zero new texture sets')
