"""Closer geometry-only proof of exact G78 contact, never a player-eyeline frame."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cabinet
from mathutils import Vector

base_camera=cabinet.camera

def close_camera(scene,name,at):
    rig=base_camera(scene,name,at)
    rig.data.lens=34
    rig.rotation_euler=(Vector((.392,8.302,.185))-rig.location).to_track_quat('-Z','Y').to_euler()
    return rig

cabinet.CAMERAS={'low-contact':(.722,7.310,.435)}
cabinet.camera=close_camera
cabinet.RES=(544,336)
cabinet.SAMPLES=36
cabinet.MATRIX=[('low-contact',v,'clay') for v in ('stock','built','floating')]
cabinet.main()
