"""Actual cold native recheck only with bytes independently retrieved/readback and matched to exact post-publication Git snapshot. Missing author-only source heights excluded deliberately. No Git writes."""
from pathlib import Path
import json
p=Path(__file__).resolve().parents[1];j=json.load(open(p/'proof/post-publication-runtime-body-readback.json'));assert all(r['status']=='EXACT_REMOTE_BODY'for r in j['files']if r['runtime_required'])
s=(p/'author/verify_native.py').read_text();a=s.index('# Deliberate actual old pinned');b=s.index('for lab,a in [(\'canonical\'',a);s=s[:a]+s[b:]
s=s.replace("if only_remote and r['status']!='EXACT_REMOTE_BODY':continue","if r['path'] not in {q['path'] for q in json.load(open(P/'proof/post-publication-runtime-body-readback.json'))['files'] if q['status']=='EXACT_REMOTE_BODY'}:continue")
s=s.replace('for use in [False,True]:','for use in [True]:').replace("name=lab+('-receiver'if use else'-flat')","name='post-publication-'+lab+('-receiver'if use else'-flat')").replace("if r['runtime_required']};(P/'proof'", "if r['runtime_required']};j['post_publication_snapshot']='900092202ec0fa20e7a3eb1abed85dad6cb6ef4d';j['source_scope']='Actual published matching 26 original bodies only; authoring HeightSource16 PNGs deliberately absent; this proves runtime closure, not private-source/editor reconstruction availability.';(P/'proof'")
exec(compile(s,str(p/'author/verify_native.py'),'exec'),{'__name__':'__main__','__file__':str(p/'author/verify_native.py')})
