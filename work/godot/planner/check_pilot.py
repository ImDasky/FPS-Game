#!/usr/bin/env python3
"""Reproduce the dependency/readiness contract without creating decisions or receipts."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

def read(*argv):
    return json.loads(subprocess.check_output([sys.executable,'-B',*map(str,argv)],encoding='utf-8'))

def audit(repo):
    tool=Path(__file__).with_name('godot_pilot.py')
    v7=repo/'DOT-FPS-Production-v7'/'dot.py'
    base=read(v7,'pilot','--graph'); godot=read(tool,'--repo',repo,'--graph')
    assert set(base)==set(godot)
    for k in base:
        for field in ('requires','actor','human','scope','cards'):
            assert base[k][field]==godot[k][field],(k,field)
    changed=[k for k in base if base[k]!=godot[k]]
    assert set(changed)=={'F01','F02','F03','B09'},changed
    old=read(v7,'pilot','--json'); current=read(tool,'--repo',repo,'--json')
    assert (current['planned'],current['accepted'],len(current['reference_gaps']))==(385,0,78)
    assert not current['review_complete'] and not current['published']
    ready=[r['id'] for r in current['ready']];assert ready==['F01','F02']
    assert godot['F01']['human'] and not godot['F02']['human']
    assert all(old['eligible_pins'][k]!=current['eligible_pins'][k] for k in ready)
    assert 'Godot' in godot['F02']['procedure'] and 'Godot' in godot['F03']['procedure'] and 'C++' not in godot['F03']['procedure']
    for k,ds in {'F03':['F02'],'F04':['F01','F02'],'F08':['F03','F05','F06'],'F09':['F07','F08'],'N01':['F09'],'N02':['N01'],'N03':['N02']}.items():
        assert set(godot[k]['requires'])==set(ds),k
    assert godot['M10']['human'] and set(godot['M10']['requires'])=={'M08','M09'}
    return {'planned':len(godot),'exact_actor_edges_and_human_flags_match_for_all_nodes':True,'changed_graph_rows':changed,'reference_gaps':len(current['reference_gaps']),'ready':ready,'accepted':current['accepted'],'ready_nodes_get_new_pins':True,'released':False,'engine_executed':False,'scope':'Planner replay only; not a Godot import, export, playtest or approval.'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True,type=Path);a=p.parse_args()
    print(json.dumps(audit(a.repo.resolve()),indent=2))
