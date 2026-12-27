"""Produce an additional native shipping prefab by replacing only its two mesh endpoints with prebuilt
Godot ArrayMesh files. Original editable recipe + source resources remain separate and untouched."""
from pathlib import Path
import sys
r=Path(sys.argv[1]);s=(r/'native/PF_URB_Rowan_Parquet_Floor_2m_001.tscn').read_text();assert 'RegisteredFingers_Near' in s and 'RegisteredFingers_Far' in s
for tier in ('Near','Far'):
 s=s.replace('SM_URB_RowanRegisteredFingers_'+tier+'_001.tres','SM_URB_RowanBakedFingers_'+tier+'_001.res');assert (r/'baked'/('SM_URB_RowanBakedFingers_'+tier+'_001.res')).is_file()
(r/'baked/PF_URB_Rowan_Parquet_Baked_2m_001.tscn').write_text(s)
