from pathlib import Path
import sys,bpy,json,runpy
P=Path(__file__).resolve().parent
parent=P.parent/'Forecourt'
# Execute the parent's unmodified water tests, redirect only the two records.
sys.path.insert(0,str(parent))
script=(parent/'verify.py').read_text().replace("P/'records/contact.json'","Path(__file__).resolve().parent.parent/'Forecourt/records/contact.json'")
exec(compile(script,'Forecourt/verify.py','exec'),{'__file__':__file__})
assert all(o.hide_viewport for o in bpy.context.scene.objects if o.name.startswith(('Fan guard','Across street','Bore shadow')))
print('Added fragments',bpy.context.scene['Mill fragments'])
runpy.run_path(str(P.parent/'DOT-FPS-Production-v7/remediation/measured.py'),run_name='__main__')
