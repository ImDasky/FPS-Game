#!/usr/bin/env python3
"""Run the original v7 planner against the Godot engine profile; never write receipts."""
from __future__ import annotations
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

# The v7 source snapshot is a control, not an engine choice. Fail closed if it changes.
PILOT_SHA256 = 'aa0128290b927e132b02fba9ab676567cc48e5c2cc6fe4c6ed348f634649db46'

def profile(source: Path) -> dict:
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PILOT_SHA256:
        raise ValueError('v7 pilot.json differs from the reviewed source; rebase the Godot profile first')
    current = deepcopy(json.loads(raw))
    current['assumptions'][1] = 'Godot 4 pilot with a dedicated, authoritative headless server; exact version is pinned by F03'
    tasks = {r['id']:r for r in current['tasks']}
    tasks['F01']['acceptance'] += ' The Godot pilot brief supersedes the prior proposed engine; its human signoff is still required.'
    tasks['F02']['acceptance'] += ' Import an original control asset in Godot, reopen it and retrieve measured output and the deliberately wrong-scale result. Distinguish editor, headless, renderer and export-template access; do not count Blender as engine proof.'
    tasks['F03']['acceptance'] = ('A fresh checkout with no .godot cache exports and independently launches an empty Godot client and dedicated headless server. '
        'Record exact engine build, language/runtime if applicable, plugins/extensions, matching export templates, preset/command lines and artifact hashes. '
        'Test the stated failure case and inspect the result in the receiving context. A source project started with the editor executable alone is not a packaged-client or packaged-server pass.')
    tasks['F03']['challenge'] = "Clean export without the creator's .godot cache, private add-ons, or machine-specific paths."
    current['policy']['response'] = current['policy']['response'].replace('a cooked readback','a Godot exported-runtime readback')
    tasks['B09']['challenge'] = tasks['B09']['challenge'].replace('the cooked asset','the asset in an exported Godot build')
    return current

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', required=True, type=Path, help='root containing DOT-FPS-Production-v7')
    p.add_argument('--state', type=Path, help='optional real, versioned evidence state; default is unaccepted empty state')
    g=p.add_mutually_exclusive_group()
    for flag in ('next','json','graph','profile'): g.add_argument('--'+flag,action='store_true')
    g.add_argument('--inspect',metavar='TASK')
    a=p.parse_args()
    v7 = a.repo.resolve()/'DOT-FPS-Production-v7'
    data=profile(v7/'pilot.json')
    if a.profile:
        print(json.dumps(data,ensure_ascii=False,indent=2)); return 0
    mode = ['--inspect',a.inspect] if a.inspect else ['--graph' if a.graph else '--json' if a.json else '--next']
    options=['--state',str(a.state.resolve())] if a.state else []
    with TemporaryDirectory(prefix='godot-pilot-') as temp:
        override=Path(temp)/'project.json';override.write_text(json.dumps(data),encoding='utf-8')
        return subprocess.run([sys.executable,'-B',str(v7/'dot.py'),'pilot','--project',str(override),*options,*mode],check=False).returncode
if __name__=='__main__':
    raise SystemExit(main())
