from pathlib import Path
import bpy
root=Path(__file__).resolve().parent/'relief'
for key in ('fired-clay.png','micro.png','roughness.png'):
    data=bytes(bpy.data.images[key].packed_file.data)
    dst=root/key
    if dst.exists():
        if dst.read_bytes()!=data:raise ValueError('Existing texture differs: '+key)
    else:
        dst.write_bytes(data)
    print('Checked',key)
