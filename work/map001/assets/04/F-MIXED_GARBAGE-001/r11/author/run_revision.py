"""Minimal exact R1.1 revision adapter: retain R1 comparisons and reuse its pinned source, physics and optics logic without copying donors or pretending this is three new assets.
Run `python3 author/run_revision.py build` or `... validate`; Blender `--python author/run_revision.py -- render` (with base donor material caches); environmental input variables documented in R1 README. Input revision 1 and this revision 1.1 must both be present.
"""
from pathlib import Path
import sys,json,hashlib
p=Path(__file__).resolve().parents[1];base=p.parent/'r1';hashes=json.loads((p/'author/base-code-pins.json').read_text())
for f,sha in hashes.items():assert hashlib.sha256((base/'author'/f).read_bytes()).hexdigest()==sha,f
mode=(sys.argv[sys.argv.index('--')+1]if '--'in sys.argv else sys.argv[1]);name={'build':'build_scene.py','validate':'verify_native.py','controls':'verify_native.py','render':'render.py'}[mode];source=(base/'author'/name).read_text()
def patch(old,new):
 global source
 assert source.count(old)==1,old
 source=source.replace(old,new)
if mode=='build':patch('R1 distinct actual three-component referencing curbside composition','R1.1 compact contact-based original arrangement, only three translations changed')
if mode in ('validate','controls'):
 patch("p/'author/dependency-pins.json'","p.parent/'r1/author/dependency-pins.json'")
 patch('/04/F-MIXED_GARBAGE-001/r1/production','/04/F-MIXED_GARBAGE-001/r11/production')
 patch("shutil.copyfile(p/'author'/f,root/f)","shutil.copyfile((p/'author'/f if f=='layout.json' else p.parent/'r1/author'/f),root/f)")
if mode=='controls':
 patch("p.parent/'r1/author'/f),root/f)","p/'author/motion_controls.gd'),root/f)")
 patch("for label,a in [('canonical','work/map001/assets'),('relocated','cold/independent/pilot/elsewhere/assets')]:","for label,a in [('canonical','work/map001/assets')]:")
 patch('for use in [False,True]:','for use in [True]:')
 patch("export=use and label=='canonical'","export=False")
 patch("(name+'.json')","'actual-moved-instances.json'")
if mode=='render':
 patch("P/'author/dependency-pins.json'","P.parent/'r1/author/dependency-pins.json'")
 # Keep the beauty camera, subject origin, geometry and neutral inspection conditions fixed vs R1. The alternate sees the compact grouping closer.
 patch(" ledger={}\n", " poses['alternate']=((.175,.266,.254),(.014,-.002,.018),35)\n poses['framed-alternate']=((.184,.294,.282),(.022,.001,.014),31)\n ledger={}\n")
 # Matched views use the exact original 84 samples. Alternate is closer to the transparent body so increase actual path samples rather than denoise out its silhouette.
 patch("gray=label in ('clay','wire');", "s.cycles.samples=176 if label in ('alternate','framed-alternate') else 84;gray=label in ('clay','wire');")
exec(compile(source,str(base/'author'/name),'exec'),{'__name__':'__main__','__file__':str(p/'author'/name)})
