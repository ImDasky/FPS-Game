"""Control rig only. Start from original Cresset CPU optical renderer; common cameras and sky, plus a
raking near-wall worklight physically within the already shaded alcove. Do not confuse with game lighting.
"""
from pathlib import Path
import sys
base,out=map(Path,sys.argv[1:3]);rr=base.read_text().replace("'CressetResealedInfill' in g['resource']","any(q in g['resource'] for q in ('CressetResealedInfill','CressetSourcePointedInfill'))")
old="d=dest/(camname+'-'+mode+'.png')"
rig="""if camname=='MortarEye':
 ld=bpy.data.lights.new('Inspection-only raking softbox','AREA');ld.shape='DISK';ld.size=.145;ld.energy=67.;ld.color=(1.,.955,.895)
 lo=bpy.data.objects.new('Restorer raking inspection at actual rear wall',ld);scene.collection.objects.link(lo);aimed(lo,(2.64,1.98,-.57),(1.68,1.49,-.83))
 # Directional grazing control reveals morphology under common light. No textures or normals on gray renders.
 scene.cycles.use_adaptive_sampling=False;scene.cycles.max_bounces=4
"""
assert old in rr;rr=rr.replace(old,rig+old).replace('Map001 / A-WALL-009 Cresset Yard','Map001 / A-WALL-009 Cresset Yard pointing comparison').replace("no extra point light; deliberately calibrated","same camera; an additional 0.145m, 67W area source inside the alcove for MortarEye only, identical across compared images; deliberately calibrated")
out.write_text(rr)
